"""Guard for the Betreuer-Durchgang f9a3224 (cos20 #492, omacom#14438): the key and its address.

Saving a model key read the address again after the helper started (``onStarted`` read
``root.models.where``), so switching the address in between could keep the key for another
server, and the list that came back was fetched for the address of that moment. Now ``keepKey``
holds key and address together at confirmation, ``onStarted`` writes only the helper's own
properties, and ``onSettled`` drops a completion whose address is no longer the current one.

Red on f9a3224.
"""

from __future__ import annotations

import re
from pathlib import Path

from test_qml import _blocks

QML = Path(__file__).resolve().parent.parent / "qml"
SERVICE = (QML / "Service.qml").read_text(encoding="utf-8")


def _keep_key() -> str:
    found = re.search(r"function keepKey\(key\) \{(.*?)\n  \}", SERVICE, re.DOTALL)
    assert found, "Service.qml has keepKey"
    return found.group(1)


def _keeper() -> str:
    for block in _blocks(SERVICE, "Helper"):
        if "id: keyKeeper" in block:
            return block
    raise AssertionError("Service.qml has the keyKeeper helper")


def _handler(block: str, name: str) -> str:
    start = re.search(rf"{name}:", block)
    assert start, f"{name} exists"
    rest = block[start.end():]
    nxt = re.search(r"\n    on[A-Z]\w*:", rest)
    return rest[:nxt.start()] if nxt else rest


def test_key_and_address_are_held_together_at_confirmation() -> None:
    body = _keep_key()
    assert re.search(r"=\s*root\.models\.where", body), "the address is read in keepKey itself"
    secret = body.index("keyKeeper.secret =")
    where = body.index("keyKeeper.where =")
    running = body.index("keyKeeper.running = true")
    assert secret < running and where < running
    assert 'if (keyKeeper.running || settingUp) return "busy"' in body
    assert 'return "ok"' in body.split("keyKeeper.running = true")[1]
    # no address: nothing starts, and the answer is not "ok" (the field keeps the key)
    guard = re.search(r'if \(!where\) return "([^"]+)"', body)
    assert guard and guard.group(1) != "ok"
    assert body.index(guard.group(0)) < secret


def test_no_helper_reads_the_bar_state_after_it_started() -> None:
    for block in _blocks(SERVICE, "Helper"):
        started = _handler(block, "onStarted") if "onStarted:" in block else ""
        name = re.search(r"id: (\w+)", block)
        assert not re.search(r"root\.(models|advisors|tried)\b", started), (
            f"{name.group(1) if name else '?'}: onStarted reads the bar state"
        )


def test_a_stale_key_completion_is_dropped() -> None:
    settled = _handler(_keeper(), "onSettled")
    assert "root.listModels(root.models.where)" not in settled
    compare = re.search(r"root\.models\.where\s*===\s*where", settled)
    assert compare, "the held address is compared with the current one"
    call = re.search(r"listModels\(", settled)
    assert call and compare.start() < call.start()
    assert re.search(r"listModels\(where\)", settled)
