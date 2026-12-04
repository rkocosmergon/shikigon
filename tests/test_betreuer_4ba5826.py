"""Guard for the marketplace review of 4ba5826: a key is bound to the base address, path included.

Until 0.1.33 a key was kept for scheme, host and port. Another path on the same server (a second
provider behind one reverse proxy) got it too: ``advisor models`` listed there with it, and the
advisor's sender asked there with it. ``connections.base`` is now what a key is bound to, for the
key typed in the panel and for the one named by ``api_key_env``. Red on 4ba5826.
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
B = "https://host.example/b/v1"


@pytest.fixture(autouse=True)
def _private_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))


def _listing() -> Any:
    body = {"data": [{"id": "m"}]}
    return SimpleNamespace(status_code=200, json=lambda: body, raise_for_status=lambda: None)


def test_base_is_origin_and_path() -> None:
    assert connections.base("https://Host.Example/a/v1/") == "https://host.example:443/a/v1"
    assert connections.base("https://host.example:443/a/v1?x=1#f") == connections.base(A)
    assert connections.base("https://host.example") == "https://host.example:443"
    assert connections.base("https://host.example/") == "https://host.example:443"
    assert connections.base("/a/v1") == "" and connections.base("") == ""
    assert connections.base("https://host.example/A/v1") != connections.base(A)
    assert connections.base("https://host.example/a/./v1") != connections.base(A)
    assert connections.base("https://host.example//a/v1") != connections.base(A)
    assert connections.origin(A) == connections.origin(B), "the world and the door stay at origin"


def test_a_typed_key_does_not_go_to_another_path_on_the_same_server() -> None:
    home = brain.state_dir()
    connections.keep_key(home, "sk-a", A)
    assert connections.kept_key(home, A) == "sk-a"
    assert connections.kept_key(home, B) == ""
    assert connections.secret_for(home, {}, B) == ""
    assert connections.secret_for(home, {}, A) == "sk-a"


def test_the_same_base_written_otherwise_gets_the_key() -> None:
    home = brain.state_dir()
    connections.keep_key(home, "sk-a", A)
    for same in (A + "/", "https://HOST.example/a/v1", "https://host.example:443/a/v1",
                 "https://host.example/a/v1?x=1"):
        assert connections.kept_key(home, same) == "sk-a", same
    for other in ("https://host.example/A/v1", "https://host.example/a", "https://host.example",
                  "https://host.example/a/v1/x", "http://host.example/a/v1"):
        assert connections.kept_key(home, other) == "", other


def test_a_file_of_the_old_form_gives_nothing() -> None:
    home = brain.private_state()
    (home / "advisor_key").write_text(json.dumps({"origin": connections.origin(A), "key": "sk-a"}))
    assert connections.kept_key(home, A) == ""
    assert connections.kept_key(home, B) == ""
    assert connections.secret_for(home, {}, A) == ""


def test_a_file_without_an_address_gives_nothing() -> None:
    home = brain.private_state()
    (home / "advisor_key").write_text(json.dumps({"base": "", "key": "sk-a"}))
    assert connections.kept_key(home, "") == ""
    assert connections.kept_key(home, "not an address") == ""


def test_the_named_key_stays_with_the_base_of_its_section(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PROVIDER_KEY", "sk-env")
    own = {"base_url": A + "/", "model": "m", "api_key_env": "PROVIDER_KEY"}
    conf = advisor.settings({"brain": {"advisor": own}}, brain.state_dir())
    assert conf["api_key_env_for"] == connections.base(A)
    assert connections.secret_for(None, conf, A) == "sk-env"
    assert connections.secret_for(None, conf, B) == ""
    assert connections.secret_for(None, conf, "https://host.example:443/a/v1/") == "sk-env"


def test_models_at_another_path_carries_no_key(monkeypatch: pytest.MonkeyPatch) -> None:
    home = brain.state_dir()
    connections.keep_key(home, "sk-a", A)
    seen: list[dict[str, str]] = []

    def get(url: str, **kw: Any) -> Any:
        seen.append(kw["headers"])
        return _listing()

    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"where": B}) + "\n"))
    monkeypatch.setattr(connections, "bounded_get", get)
    assert brain.advisor_command({}, "models", [])["ok"] is True
    assert seen == [{}], "the key typed for /a/v1 does not go to /b/v1"
    seen.clear()
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"where": A}) + "\n"))
    assert brain.advisor_command({}, "models", [])["ok"] is True
    assert seen == [{"Authorization": "Bearer sk-a"}]


@pytest.mark.parametrize("named", [False, True])
def test_the_sender_asks_another_path_without_the_key(
    monkeypatch: pytest.MonkeyPatch, named: bool
) -> None:
    home = brain.state_dir()
    sent: list[tuple[str, dict[str, str]]] = []

    async def exchange(method: str, url: str, *, headers: dict[str, str], **_: Any) -> Any:
        sent.append((url, headers))
        body = {"choices": [{"message": {"content": "OK"}}]}
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: body)

    monkeypatch.setattr(connections, "exchange", exchange)
    ask = [{"role": "user", "content": "?"}]
    if named:
        monkeypatch.setenv("PROVIDER_KEY", "sk-env")
        own = {"base_url": A, "model": "m", "api_key_env": "PROVIDER_KEY"}
    else:
        own = {}
        connections.keep_key(home, "sk-a", A)
    conf = advisor.settings({"brain": {"advisor": own}}, home)
    if not named:
        conf = {**conf, "via": "http", "base_url": A, "model": "m"}
    assert asyncio.run(advisor.http_send(conf, home=home)(ask, 10)) == "OK"
    secret = "sk-env" if named else "sk-a"
    assert sent[-1] == (A + "/chat/completions", {"Authorization": f"Bearer {secret}"})
    other = {**conf, "base_url": B}
    assert asyncio.run(advisor.http_send(other, home=home)(ask, 10)) == "OK"
    assert sent[-1] == (B + "/chat/completions", {})
