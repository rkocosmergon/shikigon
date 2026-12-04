"""Guard for the marketplace review of 8d5f4c1: the key goes to the route that is sent.

``base`` ignored a query or a fragment, but the request was built from the raw text: for
``https://h/v1?x=`` the key of ``https://h/v1`` went to ``https://h/v1?x=/models``, a request to
``/v1`` itself. A base address with a ``?`` or a ``#`` (even an empty one) is now none, and every
request address is built by ``connections.endpoint``. Red on 8d5f4c1.
"""

from __future__ import annotations

import asyncio
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "brain"))

import advisor
import connections
import shikigon_brain as brain

A = "https://host.example/a/v1"
BAD = ["https://host.example/a/v1?x=", "https://host.example/a/v1?", "https://host.example/a/v1#f",
       "https://host.example/a/v1#", "https://host.example/a/v1?x=1#f"]


@pytest.fixture(autouse=True)
def _private_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))


def _stdin(monkeypatch: pytest.MonkeyPatch, **given: str) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(given) + "\n"))


@pytest.mark.parametrize("bad", BAD)
def test_a_query_or_a_fragment_is_no_base(bad: str) -> None:
    assert connections.base(bad) == ""
    assert connections.endpoint(bad, "/models") == ""
    assert connections.has_query(bad)


def test_endpoint_is_the_base_and_the_suffix() -> None:
    assert connections.endpoint(A + "/", "/models") == A + "/models"
    assert connections.endpoint(A, "/chat/completions") == A + "/chat/completions"
    assert connections.endpoint("http://[::1]:8080/v1", "/models") == "http://[::1]:8080/v1/models"
    assert connections.endpoint("https://me:pw@h.example/v1", "/m") == "https://me:pw@h.example/v1/m"
    assert connections.endpoint("not an address", "/models") == ""


@pytest.mark.parametrize("bad", BAD)
def test_no_key_for_such_an_address(bad: str) -> None:
    home = brain.state_dir()
    connections.keep_key(home, "sk-a", A)
    connections.keep_key(home, "sk-q", bad)  # writes a file bound to no base
    assert connections.kept_key(home, bad) == ""
    assert connections.secret_for(home, {"api_key_env": "K", "api_key_env_for": ""}, bad) == ""


@pytest.mark.parametrize("bad", BAD)
def test_models_at_sends_nothing(bad: str) -> None:
    seen: list[str] = []
    got = connections.models_at(bad, lambda url, **kw: seen.append(url), key="sk-a")
    assert seen == [] and got["ok"] is False and got["why"] == connections.ADDRESS_REFUSED


def test_the_panel_lists_nothing_there_and_gives_no_key(monkeypatch: pytest.MonkeyPatch) -> None:
    home = brain.state_dir()
    connections.keep_key(home, "sk-a", A)
    seen: list[str] = []
    monkeypatch.setattr(connections, "bounded_get", lambda url, **kw: seen.append(url))
    for bad in BAD:
        _stdin(monkeypatch, where=bad)
        got = brain.advisor_command({}, "models", [])
        assert got["ok"] is False and got["why"] == connections.ADDRESS_REFUSED
    assert seen == []


def test_the_panel_keeps_no_key_for_it(monkeypatch: pytest.MonkeyPatch) -> None:
    _stdin(monkeypatch, where=BAD[0], key="sk-q")
    got = brain.advisor_command({}, "key", [])
    assert got == {"ok": False, "why": connections.ADDRESS_REFUSED}
    assert not (brain.state_dir() / connections.KEY_FILE).exists()


def test_the_panel_tries_nothing_there(monkeypatch: pytest.MonkeyPatch) -> None:
    async def never(*_a: Any, **_k: Any) -> Any:
        raise AssertionError("a request went out")

    monkeypatch.setattr(connections, "exchange", never)
    _stdin(monkeypatch, connection="http:" + BAD[0], model="m")
    got = brain.advisor_command({}, "try", [])
    assert got == {"ok": False, "why": connections.ADDRESS_REFUSED}


@pytest.mark.parametrize("bad", BAD)
def test_the_sender_sends_nothing(monkeypatch: pytest.MonkeyPatch, bad: str) -> None:
    async def never(*_a: Any, **_k: Any) -> Any:
        raise AssertionError("a request went out")

    monkeypatch.setattr(connections, "exchange", never)
    conf = {"via": "http", "base_url": bad, "model": "m"}
    with pytest.raises(connections.AgentError):
        asyncio.run(advisor.http_send(conf, home=brain.state_dir())(
            [{"role": "user", "content": "?"}], 10))


def test_the_sender_goes_to_the_base_it_bound_the_key_to(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[tuple[str, dict[str, str]]] = []

    async def exchange(method: str, url: str, *, headers: dict[str, str], **_: Any) -> Any:
        sent.append((url, headers))
        body = {"choices": [{"message": {"content": "OK"}}]}
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: body)

    monkeypatch.setattr(connections, "exchange", exchange)
    home = brain.state_dir()
    connections.keep_key(home, "sk-a", A)
    conf = {"via": "http", "base_url": A + "/", "model": "m"}
    asyncio.run(advisor.http_send(conf, home=home)([{"role": "user", "content": "?"}], 10))
    assert sent == [(A + "/chat/completions", {"Authorization": "Bearer sk-a"})]


@pytest.mark.parametrize("bad", BAD)
def test_a_config_section_with_a_query_is_not_usable(
    monkeypatch: pytest.MonkeyPatch, bad: str
) -> None:
    monkeypatch.setenv("PROVIDER_KEY", "sk-env")
    own = {"base_url": bad, "model": "m", "api_key_env": "PROVIDER_KEY"}
    conf = advisor.settings({"brain": {"advisor": own}}, brain.state_dir())
    assert conf["base_url"] == "" and not advisor.configured(conf)
    assert connections.secret_for(None, conf, bad) == ""


@pytest.mark.parametrize("bad", ["https://w.example?x=", "https://w.example/#", "https://w.example/?"])
def test_the_world_with_a_query_gets_no_key(monkeypatch: pytest.MonkeyPatch, bad: str) -> None:
    cfg = {"world": {"base_url": bad}}
    assert brain.world_refusal(cfg) == connections.ADDRESS_REFUSED
    assert brain.world_send_check(bad) == connections.ADDRESS_REFUSED
    creds = {"agent_id": "a", "api_key": "sk-w", "world": connections.origin(bad)}

    def delete(*_a: Any, **_k: Any) -> Any:
        raise AssertionError("a request went out")

    assert brain._forget(cfg, creds, delete) == {
        "ok": False, "why": connections.ADDRESS_REFUSED}
    with pytest.raises(SystemExit):
        monkeypatch.setattr(brain, "load_credentials", lambda: creds)
        brain.make_agent(cfg)
