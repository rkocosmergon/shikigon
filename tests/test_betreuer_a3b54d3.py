"""Guard for the marketplace review of a3b54d3 (three findings, 0.1.36). Red on a3b54d3.

1. The world's key was bound to the origin only: the key of a world at one path went to another
   path on the same server. It is bound to the base now, like the key of a model server (4ba5826).
2. The terminal script read the key file twice, once for the release and once for the key: a
   ``register --new`` in between gave the dashboard another agent's key. The key now comes from
   the reading that names the agent released.
3. ``register --new`` took no lock of the move, ``forget`` read the key file before it, and a move
   built for the old agent went on after the key file named another one.
"""

from __future__ import annotations

import asyncio
import contextlib
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "brain"))

import connections
import files
import shikigon_brain as brain

CFG_A = {"world": {"base_url": "https://w.example/a"}}
CFG_B = {"world": {"base_url": "https://w.example/b"}}
HOME_CFG = {"world": {"base_url": "https://cosmergon.com"}}
OLD = {"agent_id": "old", "api_key": "AGENT-old:k", "world": "https://cosmergon.com:443"}
NEW = {"agent_id": "new", "api_key": "AGENT-new:k", "world": "https://cosmergon.com:443"}


HOLDER = """
import sys, time
sys.path.insert(0, sys.argv[1])
import files
from pathlib import Path
with files.one_move(Path(sys.argv[2])) as mine:
    print("held", mine, flush=True)
    time.sleep(30)
"""


class _Born:
    status_code = 200

    def json(self) -> dict[str, str]:
        return {"agent_id": "new", "api_key": "AGENT-new:k"}


def _lives(creds: dict[str, str]) -> Path:
    home = brain.state_dir()
    home.mkdir(parents=True, exist_ok=True)
    brain.write_private(brain.credentials_path(), creds)
    return home


# ---------- 1: the world's key is bound to the base ---------------------------------------------


def test_a1_the_key_of_a_world_at_one_path_does_not_go_to_another_path() -> None:
    brain.register(CFG_A, lambda *a, **k: _Born())
    assert brain.credentials_path().exists()
    creds = brain.load_credentials() or {}
    assert creds["world"] == connections.base("https://w.example/a")
    assert brain.key_refusal(CFG_A, creds) == ""
    assert brain.key_refusal(CFG_B, creds) != "", "another path on the same server"


def test_a1_the_terminal_opens_only_for_a_key_given_at_the_same_base() -> None:
    other = {**OLD, "world": "https://cosmergon.com:443/other"}
    assert brain.terminal_refusal(HOME_CFG, OLD) == ""
    assert brain.terminal_refusal(HOME_CFG, other) != ""


def test_a1_a_key_kept_before_0_1_10_binds_to_the_base() -> None:
    _lives({"agent_id": "a", "api_key": "AGENT-a:k"})
    assert brain.key_refusal(CFG_A, brain.load_credentials() or {}) == ""
    assert (brain.load_credentials() or {})["world"] == connections.base("https://w.example/a")
    assert brain.key_refusal(CFG_B, brain.load_credentials() or {}) != ""


# ---------- 2: one reading for the release and the key ------------------------------------------


def _terminal(*extra: str) -> tuple[int, str]:
    """The real command line of the brain, in a state home of its own."""
    home = str(brain.state_dir().parent)
    out = subprocess.run(
        [sys.executable, "-I", str(ROOT / "brain" / "shikigon_brain.py"), "terminal", *extra],
        capture_output=True, text=True, check=False,
        env={"XDG_STATE_HOME": home, "XDG_CONFIG_HOME": home + "/c", "HOME": home})
    return out.returncode, out.stdout


def test_a2_the_release_names_the_agent_and_the_key_follows_for_that_agent_only() -> None:
    _lives(OLD)
    code, said = _terminal()
    assert (code, said.strip()) == (0, "old")
    assert _terminal("--key", "old") == (0, "AGENT-old:k\n")
    brain.write_private(brain.credentials_path(), NEW)  # register --new, between the two
    code, said = _terminal("--key", "old")
    assert code != 0 and "AGENT-" not in said, "the key of another agent is not given"


def test_a2_the_script_asks_the_brain_for_the_key_by_the_agents_id() -> None:
    script = (ROOT / "brain" / "shikigon-terminal").read_text()
    assert 'terminal --key "$agent_id"' in script
    assert "credentials.json\"" not in script.split("exec ")[-1], "no second reader of the file"


# ---------- 3: replace, forget and a move agree on the lock and the agent ------------------------


def test_a3_register_new_is_refused_while_a_move_is_under_way() -> None:
    home = _lives(OLD)
    (home / "journal.jsonl").write_text('{"at": 1}\n')
    sent: list[str] = []
    holder = subprocess.Popen(
        [sys.executable, "-I", "-c", HOLDER, str(ROOT / "brain"), str(home)],
        stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout is not None and holder.stdout.readline().startswith("held")
        with pytest.raises(SystemExit) as refused:
            brain.register(HOME_CFG, lambda url, **k: sent.append(url) or _Born(), replace=True)
    finally:
        holder.kill()
        holder.wait()
    assert brain.ANOTHER_MOVE in str(refused.value)
    assert sent == [], "nothing was sent"
    assert (brain.load_credentials() or {})["agent_id"] == "old"
    assert (home / "journal.jsonl").exists()


def test_a3_register_new_without_an_agent_still_registers() -> None:
    brain.state_dir().mkdir(parents=True, exist_ok=True)
    born = brain.register(HOME_CFG, lambda *a, **k: _Born(), replace=True)
    assert born["agent_id"] == "new"


def test_a3_without_a_state_folder_replace_ends_as_a_first_registration_does() -> None:
    """No folder, no lock: ``StateGone`` is not the answer; the write fails as it always did."""
    shutil.rmtree(brain.state_dir(), ignore_errors=True)
    with pytest.raises(FileNotFoundError):
        brain.register(HOME_CFG, lambda *a, **k: _Born(), replace=True)


def test_a3_forget_reads_the_key_file_in_the_lock(monkeypatch: pytest.MonkeyPatch) -> None:
    _lives(OLD)
    real = files.one_move

    @contextlib.contextmanager
    def changing(folder: Path) -> Iterator[bool]:
        brain.write_private(brain.credentials_path(), NEW)  # the account changes before the lock
        with real(folder) as mine:
            yield mine

    monkeypatch.setattr(files, "one_move", changing)
    sent: list[dict[str, Any]] = []

    def delete(url: str, **kwargs: Any) -> Any:
        sent.append(kwargs["headers"])
        return SimpleNamespace(status_code=204)

    assert brain.forget(HOME_CFG, delete)["ok"] is True
    assert sent == [{"Authorization": "api-key AGENT-new:k"}], "the key of the agent that lived"


class _Agent:
    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id
        self.looked = 0

    async def refresh_state(self) -> None:
        self.looked += 1
        raise RuntimeError("a move was played for the replaced agent")


@pytest.mark.parametrize("until_gone", [True, False])
async def test_a3_a_move_of_a_replaced_agent_plays_and_writes_nothing(until_gone: bool) -> None:
    home = _lives(NEW)
    agent = _Agent("old")
    last = await brain.tick(agent, object(), None, None, until_gone)
    assert last.get("gone") is True and agent.looked == 0
    assert not (home / "journal.jsonl").exists() and not (home / "status.json").exists()


async def test_a3_the_game_loop_ends_when_the_key_file_names_another_agent() -> None:
    _lives(NEW)
    agent = _Agent("old")
    cfg = {"world": {"base_url": "https://cosmergon.com"}, "brain": {}}
    await asyncio.wait_for(brain.run(cfg, agent, object()), timeout=10)  # not for ever
    assert agent.looked == 0
