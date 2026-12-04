"""A new pi release no longer waits for a new Shikigon (cos20 #1012): the world names further
releases it has read in ``game/info`` (``agent_versions_read``). Shikigon's own list stays; the
world only adds to it, and nothing it says reaches a call of the agent.

Each test that needs the world's list is red against the code before 0.1.34.
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "brain"))

import connections
import shikigon_brain as brain
from conftest import version_answer

OWN = tuple(connections.AGENTS["pi"]["versions"])


def _says(version: str) -> Any:
    def run(argv: list[str], **kw: Any) -> Any:
        return SimpleNamespace(returncode=0, stdout=version + "\n", stderr="")

    return run


def _world(*versions: Any) -> dict[str, Any]:
    return {"agent_versions_read": {"pi": list(versions)}}


@pytest.fixture(autouse=True)
def _forget_world() -> Any:
    connections.remember_world(None)
    yield
    connections.remember_world(None)


def test_a_release_only_the_world_names_is_asked() -> None:
    assert connections.untried("pi", _says("1.9.0"), info=_world("1.9.0")) == ""
    assert connections.untried("pi", _says("1.9.0")).startswith("pi is not asked")


def test_the_world_names_a_release_and_the_message_lists_the_union() -> None:
    why = connections.untried("pi", _says("2.0.0"), info=_world("1.9.0", "1.8.0", "1.9.0"))
    assert why.startswith("pi is not asked: it says 2.0.0"), why
    assert why.endswith("Shikigon was tried with " + ", ".join((*OWN, "1.9.0"))), why


@pytest.mark.parametrize("info", [None, {}, {"agent_versions_read": None}, 7, [], "x",
                                  {"agent_versions_read": 3}, {"agent_versions_read": {"pi": 5}},
                                  {"agent_versions_read": {"pi": "1.9.0"}},
                                  {"agent_versions_read": {"other": ["1.9.0"]}}])
def test_without_a_usable_field_only_its_own_list_counts(info: Any) -> None:
    assert connections.read_versions("pi", info) == ()
    assert connections.untried("pi", _says("1.9.0"), info=info).startswith("pi is not asked")
    assert connections.untried("pi", _says("1.8.0"), info=info) == ""


@pytest.mark.parametrize("bad", ["1.9.0; rm -rf", "v1.9.0", " 1.9.0", "1.9.0 ", "1.9", "01.9.0",
                                 "1.9.0\n", "١.٩.٠", 190, None, {"a": 1}, ["1.9.0"], "1.9.0.1"])
def test_an_entry_that_is_not_a_clean_version_falls_away(bad: Any) -> None:
    assert connections.read_versions("pi", _world(bad, "1.9.1")) == ("1.9.1",)
    assert connections.untried("pi", _says("1.9.0"), info=_world(bad)) != ""


def test_only_the_first_fifty_entries_are_looked_at() -> None:
    many = [f"3.{n}.0" for n in range(10_000)]
    got = connections.read_versions("pi", _world(*many))
    assert got == tuple(many[:50])
    assert connections.read_versions("pi", _world(*["x"] * 50, "1.9.0")) == ()


def test_the_world_cannot_take_a_release_of_its_own_list() -> None:
    assert connections.untried("pi", _says("1.8.0"), info=_world("1.9.0")) == ""
    assert connections.untried("pi", _says("1.8.0"), info={"agent_versions_read": {"pi": []}}) == ""


def test_an_agent_without_a_list_of_its_own_gets_nothing() -> None:
    other = [name for name, spec in connections.AGENTS.items() if "versions" not in spec]
    assert connections.read_versions("nobody", {"agent_versions_read": {"nobody": ["1.9.0"]}}) == ()
    for name in other:
        assert connections.read_versions(name, {"agent_versions_read": {name: ["1.9.0"]}}) == ()


def test_the_reader_never_raises() -> None:
    class Odd(dict):  # type: ignore[type-arg]
        def get(self, *a: Any) -> Any:
            raise TypeError("odd")

    assert connections.read_versions("pi", Odd()) == ()


def test_the_one_reader_of_game_info_hands_its_answer_to_the_question() -> None:
    cfg = {"world_url": "https://example.invalid"}
    answer = SimpleNamespace(raise_for_status=lambda: None, json=lambda: _world("1.9.0"))
    calls: list[str] = []

    def get(url: str, **kw: Any) -> Any:
        calls.append(url)
        return answer

    if brain.world_refusal(cfg):
        pytest.skip("the test world is refused by the plain-address rule")
    brain.world_info(cfg, get)
    assert len(calls) == 1
    assert connections.last_world_info() == _world("1.9.0")
    assert connections.checked_program("pi", _says("1.9.0"), connections.last_world_info())[1] == ""


def test_an_unreadable_world_leaves_only_its_own_list() -> None:
    connections.remember_world(_world("1.9.0"))
    def down(*args: Any, **kw: Any) -> Any:
        raise OSError("down")

    brain.world_info({"world_url": "https://example.invalid"}, down)
    assert connections.last_world_info() == {}


def _counted(info: Any) -> tuple[Any, list[int]]:
    calls: list[int] = []

    def read() -> Any:
        calls.append(1)
        if isinstance(info, Exception):
            raise info
        return info

    return read, calls


def test_a_version_of_its_own_list_never_asks_the_world() -> None:
    read, calls = _counted(_world("1.9.0"))
    assert connections.untried("pi", _says("1.8.0"), info=read) == ""
    assert calls == []


def test_a_version_not_its_own_asks_the_world_exactly_once() -> None:
    read, calls = _counted(_world("1.9.0"))
    assert connections.untried("pi", _says("1.9.0"), info=read) == ""
    assert len(calls) == 1
    read, calls = _counted(_world("1.9.0"))
    assert connections.untried("pi", _says("2.0.0"), info=read).startswith("pi is not asked")
    assert len(calls) == 1


def test_a_version_not_read_at_all_does_not_ask_the_world() -> None:
    read, calls = _counted(_world("1.9.0"))
    assert "names no version" in connections.untried("pi", _says("nonsense"), info=read)
    assert calls == []


def test_a_failing_reader_leaves_the_message_with_its_own_list() -> None:
    read, calls = _counted(OSError("down"))
    why = connections.untried("pi", _says("1.9.0"), info=read)
    assert len(calls) == 1
    assert why.endswith("Shikigon was tried with " + ", ".join(OWN)), why


def test_a_reader_kept_for_the_question_is_called_only_on_refusal() -> None:
    read, calls = _counted(_world("1.9.0"))
    connections.remember_world(read)
    assert connections.checked_program("pi", _says("1.8.0"), connections.last_world_info)[1] == ""
    assert calls == []
    assert connections.checked_program("pi", _says("1.9.0"), connections.last_world_info)[1] == ""
    assert len(calls) == 1


def _listing_run(seen: list[float]) -> Any:
    def run(argv: list[str], **kw: Any) -> Any:
        if (said := version_answer(argv)) is not None:
            return said
        seen.append(kw.get("timeout"))  # type: ignore[arg-type]
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    return run


def _patched_program(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(connections, "checked_program", lambda *a, **k: ("/bin/pi", ""))


def test_the_listing_call_keeps_its_30_seconds_in_the_normal_case(
        monkeypatch: pytest.MonkeyPatch) -> None:
    _patched_program(monkeypatch)
    seen: list[float] = []
    connections.agent_listing("pi", _listing_run(seen))
    assert seen == [30.0]


def test_a_slow_check_shortens_the_listing_call(monkeypatch: pytest.MonkeyPatch) -> None:
    ticks = iter([100.0, 118.0])
    monkeypatch.setattr(connections.time, "monotonic", lambda: next(ticks))
    _patched_program(monkeypatch)
    seen: list[float] = []
    connections.agent_listing("pi", _listing_run(seen))
    assert seen and seen[0] <= 22


def test_nothing_is_left_for_the_listing_call(monkeypatch: pytest.MonkeyPatch) -> None:
    ticks = iter([100.0, 141.0])
    monkeypatch.setattr(connections.time, "monotonic", lambda: next(ticks))
    _patched_program(monkeypatch)
    seen: list[float] = []
    assert connections.agent_listing("pi", _listing_run(seen)) == {"ok": True, "models": []}
    assert seen == []
