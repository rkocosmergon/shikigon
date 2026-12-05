"""Guard for the marketplace review of 4151dca (one finding, 0.1.37). Red on 4151dca.

A key kept before 0.1.10 names no world. It was bound without a question to the world set when it
was first used (``key_refusal``) and the terminal client took it for the configured one
(``terminal_refusal``): a player who had moved the world before the update sent the old key to
another server. It goes nowhere now: a sentence, nothing written, nothing sent.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "brain"))

import shikigon_brain as brain
from test_betreuer_a3b54d3 import HOME_CFG, _lives, _terminal

CFG = {"world": {"base_url": "https://w.example/a"}}
NO_WORLD = {"agent_id": "old", "api_key": "AGENT-old:k"}


def test_a_key_without_a_world_is_refused_and_the_file_stays_as_it_was() -> None:
    _lives(NO_WORLD)
    before = brain.credentials_path().read_bytes()
    assert brain.key_refusal(CFG, brain.load_credentials() or {}) == brain.KEY_NO_WORLD
    assert brain.key_refusal(HOME_CFG, brain.load_credentials() or {}) == brain.KEY_NO_WORLD
    assert brain.credentials_path().read_bytes() == before, "nothing is bound, nothing written"
    assert "register --new" in brain.KEY_NO_WORLD


def test_make_agent_ends_and_sends_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    import cosmergon_agent

    built: list[Any] = []
    monkeypatch.setattr(cosmergon_agent, "CosmergonAgent", lambda **kw: built.append(kw))
    _lives(NO_WORLD)
    with pytest.raises(SystemExit) as refused:
        brain.make_agent(HOME_CFG)
    assert brain.KEY_NO_WORLD in str(refused.value)
    assert built == [], "no client, so no request"


def test_the_terminal_refuses_and_gives_no_key() -> None:
    _lives(NO_WORLD)
    assert brain.terminal_refusal(HOME_CFG, brain.load_credentials() or {}) == brain.KEY_NO_WORLD
    code, said = _terminal()
    assert code == 1 and "old" not in said.split() and "register --new" in said
    code, said = _terminal("--key", "old")
    assert code != 0 and "AGENT-" not in said


def test_control_a_key_with_the_world_of_the_base_goes_as_before() -> None:
    _lives({**NO_WORLD, "world": "https://cosmergon.com:443"})
    creds = brain.load_credentials() or {}
    assert brain.key_refusal(HOME_CFG, creds) == ""
    assert brain.terminal_refusal(HOME_CFG, creds) == ""
    assert _terminal("--key", "old") == (0, "AGENT-old:k\n")
