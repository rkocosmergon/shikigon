"""Guard for the account's lock (found again at 13ad9fc, after the review of a3b54d3, finding 3).

Whoever works for the agent that lives here (the game loop, a command) holds the account's lock
shared (``with_agent``); ``register`` (with or without ``--new``) and ``forget`` take it exclusive
and refuse, sending nothing, while another process holds it. Red on 13ad9fc.
"""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Self

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "brain"))

import files
import shikigon_brain as brain

CFG = {"world": {"base_url": "https://cosmergon.com"}}
OLD = {"agent_id": "old", "api_key": "AGENT-old:k", "world": "https://cosmergon.com:443"}

HOLDER = """
import fcntl, os, sys, time
fd = os.open(sys.argv[1] + "/account.lock", os.O_RDWR | os.O_CREAT, 0o600)
fcntl.flock(fd, fcntl.LOCK_SH if sys.argv[2] == "shared" else fcntl.LOCK_EX)
print("held", flush=True)
time.sleep(30)
"""


class _Born:
    status_code = 200

    def json(self) -> dict[str, str]:
        return {"agent_id": "new", "api_key": "AGENT-new:k"}


def _lives() -> Path:
    home = brain.state_dir()
    home.mkdir(parents=True, exist_ok=True)
    brain.write_private(brain.credentials_path(), OLD)
    return home


@pytest.fixture
def holder() -> Iterator[Any]:
    started: list[subprocess.Popen[str]] = []

    def hold(how: str = "shared") -> None:
        child = subprocess.Popen([sys.executable, "-I", "-c", HOLDER, str(brain.state_dir()), how],
                                 stdout=subprocess.PIPE, text=True)
        started.append(child)
        assert child.stdout is not None and child.stdout.readline().startswith("held")

    yield hold
    for child in started:
        child.kill()
        child.wait()


def test_register_new_is_refused_while_the_account_is_at_work(holder: Any) -> None:
    _lives()
    before = brain.credentials_path().read_bytes()
    holder("shared")
    sent: list[str] = []
    with pytest.raises(SystemExit) as refused:
        brain.register(CFG, lambda url, **k: sent.append(url) or _Born(), replace=True)
    assert "at work" in str(refused.value) and sent == []
    assert brain.credentials_path().read_bytes() == before


def test_register_without_a_key_file_is_refused_while_the_account_is_at_work(holder: Any) -> None:
    brain.state_dir().mkdir(parents=True, exist_ok=True)
    holder("shared")
    sent: list[str] = []
    with pytest.raises(SystemExit) as refused:
        brain.register(CFG, lambda url, **k: sent.append(url) or _Born())
    assert "at work" in str(refused.value) and sent == []
    assert not brain.credentials_path().exists()


def test_forget_is_refused_while_the_account_is_at_work(holder: Any) -> None:
    home = _lives()
    before = brain.credentials_path().read_bytes()
    holder("shared")
    sent: list[str] = []
    said = brain.forget(CFG, lambda url, **k: sent.append(url) or SimpleNamespace(status_code=204))
    assert said["ok"] is False and "at work" in said["why"] and sent == []
    assert brain.credentials_path().read_bytes() == before and home.exists()


def test_without_a_holder_both_go_as_before() -> None:
    _lives()
    assert brain.register(CFG, lambda *a, **k: _Born(), replace=True)["agent_id"] == "new"
    assert brain.forget(CFG, lambda *a, **k: SimpleNamespace(status_code=204))["ok"] is True


def test_two_shared_holders_go_together_and_one_exclusive_keeps_them_out() -> None:
    home = brain.state_dir()
    home.mkdir(parents=True, exist_ok=True)
    with files.account(home, exclusive=False) as one, files.account(home, exclusive=False) as two:
        assert one and two
        with files.account(home, exclusive=True) as third:
            assert third is False
    with files.account(home, exclusive=True) as alone:
        assert alone
        with files.account(home, exclusive=False) as shared:
            assert shared is False


def test_account_without_a_folder_is_state_gone() -> None:
    with pytest.raises(files.StateGone), files.account(brain.state_dir() / "none", exclusive=True):
        pass


async def test_with_agent_gives_a_sentence_and_builds_no_agent_while_exclusive(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    home = _lives()
    built: list[int] = []
    monkeypatch.setattr(brain, "make_agent", lambda cfg: built.append(1))
    ran: list[int] = []

    async def work(agent: Any) -> Any:
        ran.append(1)

    with files.account(home, exclusive=True) as mine:
        assert mine
        # the same process: a second descriptor on the same file conflicts, as another process would
        said = await brain.with_agent(CFG, work)
    assert said["ok"] is False and said["why"] and built == [] and ran == []


async def test_with_agent_holds_the_lock_shared_while_it_works(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    home = _lives()

    class Agent:
        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *exc: object) -> None:
            return None

    monkeypatch.setattr(brain, "make_agent", lambda cfg: Agent())
    seen: list[bool] = []

    async def work(agent: Any) -> str:
        with files.account(home, exclusive=True) as mine:
            seen.append(mine)
        with files.account(home, exclusive=False) as other:  # a second command at the same time
            seen.append(other)
        return "done"

    assert await brain.with_agent(CFG, work) == "done"
    assert seen == [False, True]


def test_the_game_loop_ends_with_the_config_code_while_the_account_is_held(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exit 0 would tell the bar not to start it again (cos20 #621, K17); this code wakes it."""
    import argparse

    home = _lives()
    built: list[int] = []
    monkeypatch.setattr(brain, "make_agent", lambda cfg: built.append(1))
    with files.account(home, exclusive=True) as mine:
        assert mine
        code = brain._moves(argparse.Namespace(command="run"), {**CFG, "brain": {}})
    assert code == brain.CONFIG_EXIT and built == []
