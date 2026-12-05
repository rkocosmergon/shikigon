"""Shikigon's brain: one Cosmergon agent with a will of its own.

The brain is thin on purpose. The game rules live on the server, the move
choice lives in the rule tree (``cosmergon-decider-tree``), and the HTTP side
lives in the SDK (``cosmergon-agent``). What stays here is what makes it yours:
its own identity, its character, your words, and what the bar shows.

Commands (called by the Omarchy plugin, or by you)::

    shikigon_brain.py register      # once: a new agent of its own
    shikigon_brain.py tick          # one move
    shikigon_brain.py run           # a move every ``interval_s``
    shikigon_brain.py instruct TEXT # a word from you sets its compass
    shikigon_brain.py status        # the snapshot the bar reads
    shikigon_brain.py advise        # dry run: what the advisor would pick, nothing is played
    shikigon_brain.py ask TEXT      # a question to the advisor
    shikigon_brain.py learn         # a lesson from its last moves now (else every 100 moves)
    shikigon_brain.py advisor list  # who could answer; also: try ID [MODEL] | advise off|N | forget
    shikigon_brain.py forget --yes  # delete it: its agent on the server, its files here

Nothing here ever prints or logs the API key. No text from outside (the world, other agents, a
model) goes to a program that has tools: the ``coach`` command did that until 0.1.13 and is
gone (cos20 #492, sixth review, finding 9).
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import functools
import json
import math
import os
import re
import shutil
import signal
import sys
import time
import tomllib
import urllib.parse
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

# The brain never writes into the plugin's folder. Omarchy reloads a plugin whenever a file
# in its folder changes, and a `__pycache__` written on the first `ask` closed the open
# panel (seen on the device, 11.10.2026). Its own files live in the state folder.
sys.dont_write_bytecode = True

# Its own folder first on sys.path, whoever starts it how: with PYTHONSAFEPATH set (``-P``), or
# under ``-I``, Python leaves the script's folder out, and every start of the brain ended at the
# next line (cos20 #492, betreuer pass c01ec84, F3).
sys.path.insert(0, str(Path(__file__).resolve().parent))

# The brain's own modules only after the switch above: imported before it, they are cached.
import files

SOURCE = "shikigon"  # registration source the server counts (api/v1/auth.py:_QUELLEN)
REPO_DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "shikigon.toml"
HOME_WORLD = "https://cosmergon.com"

# The face vocabulary of the Cosmergon pet, kept so a Shikigon is recognisable.
THRIVING, CONTENT, STRUGGLING, ASLEEP = "thriving", "content", "struggling", "asleep"


def config_path() -> Path:
    """``$XDG_CONFIG_HOME/shikigon/shikigon.toml``. An empty or relative ``XDG_CONFIG_HOME`` counts
    as unset (XDG Base Directory spec): until 0.1.14 an empty one made the path relative, and the
    config of whatever folder the brain was started from named the advisor, its key and the world
    (cos20 #613). The rule is ``files.xdg_home``, also for the state folder."""
    return files.xdg_home("XDG_CONFIG_HOME", Path.home() / ".config") / "shikigon" / "shikigon.toml"


def state_dir() -> Path:
    return files.state_dir()


def private_state() -> Path:
    """The state folder, the player's alone (0700), also when a command by hand comes before
    the first wake (cos20 #492 F8: it was made with the default mode then), and every file in
    it 0600, as a new file where an old one was readable for others (``files.keep_private``).

    The coach's task of 0.1.12 and earlier (``coach.md``: its snapshot with the world's words)
    is removed, so no coding agent finds it there any more (cos20 #492, sixth review)."""
    home = files.private_folder(state_dir())
    files.keep_private(home)
    (home / "coach.md").unlink(missing_ok=True)
    return home


def said_on_stdin(asked: str = "") -> str:
    """One line from stdin: the bar and the terminal send their words this way. At a terminal
    it is asked for (``asked``), so the words never stand in the command line, which every
    local user can read (#11550, cos20 #492 F7)."""
    if sys.stdin is None:
        return ""
    if sys.stdin.isatty():
        if not asked:
            return ""
        # on stderr: stdout is the JSON answer a caller reads
        print(f"{asked}: ", end="", file=sys.stderr, flush=True)
    return sys.stdin.readline().strip()


def json_on_stdin() -> dict[str, Any]:
    """One JSON object on stdin: how the bar sends an address or a model (never as arguments)."""
    try:
        data = files.loads(said_on_stdin())
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def load_config() -> dict[str, Any]:
    """Read the user's config; on first start copy the default next to them."""
    path = config_path()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO_DEFAULT_CONFIG, path)
    with path.open("rb") as handle:
        return tomllib.load(handle)


def write_private(path: Path, data: dict[str, Any]) -> None:
    """Write JSON readable by the owner only (0600), created that way, never widened: through
    ``files.write_json``, whose temporary file is new and the brain's alone (cos20 #492 S12)."""
    files.write_json(path, data)


def credentials_path() -> Path:
    return state_dir() / "credentials.json"


CREDENTIAL_TEXTS = ("agent_id", "api_key", "expires_at", "world")


def load_credentials() -> dict[str, str] | None:
    """Its key file as texts; ``None`` while no Shikigon lives here. A file that is there but
    cannot be read gives what it can, perhaps nothing (``key_lost``): it is not "no Shikigon",
    which would let ``register`` replace it without ``--new``."""
    path = credentials_path()
    if not path.exists():
        return None
    data = files.read_object(path)
    return {key: data[key] for key in CREDENTIAL_TEXTS if isinstance(data.get(key), str)}


KEY_LOST_WHY = "its key file cannot be read: wake a new one"
KEY_NO_WORLD = ("this Shikigon's key was kept by a version before 0.1.10 and names no world: "
                "register a new Shikigon (register --new)")


def key_lost(creds: dict[str, str] | None) -> bool:
    """True if a key file is there but names no agent or no key. Until 0.1.14 an empty one (a
    crash between writing and the disk) ended the brain on every start, and the bar started it
    again every 30 seconds (cos20 #492, Betreuer-Durchgang b40f78b, finding 5)."""
    return creds is not None and not (creds.get("agent_id") and creds.get("api_key"))


INVITE_FORM = re.compile(r"[A-Z0-9]{4,12}")  # the world's codes: eight of A-Z0-9 (31.10.2026)
INVITE_CHANNEL = "shikigon"  # the way the inviter reached this one (cos20 #543, #603)


def invite_code(cfg: dict[str, Any]) -> str:
    """``[character] invited_by``, in capitals; empty without one. A code of another form ends
    ``register`` with a sentence before anything is sent: passed over in silence, the inviter
    would never learn that the invitation did not count (cos20 #492, 0.1.14 W3)."""
    code = str(cfg.get("character", {}).get("invited_by") or "").strip().upper()
    if code and not INVITE_FORM.fullmatch(code):
        raise SystemExit("invited_by is not an invitation code: letters and digits, as the "
                         "inviting agent was given it (for example K7Q2M9XA).")
    return code


def registration_body(cfg: dict[str, Any]) -> dict[str, Any]:
    """What the server is told when a new Shikigon is born; empty choices stay unset."""
    character = cfg.get("character", {})
    body: dict[str, Any] = {"source": SOURCE}
    if character.get("persona"):
        body["persona"] = character["persona"]
    if character.get("name"):
        body["agent_name"] = character["name"]
    if code := invite_code(cfg):
        body["referral_code"] = code
        body["referral_channel"] = INVITE_CHANNEL
    return body


def server_says(resp: Any) -> str:
    """The server's own sentence in an error answer (``error.message``), or nothing."""
    try:
        body = resp.json()
    except (ValueError, AttributeError):
        return ""
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict):
        return str(error.get("message") or "")
    return str(error or "")


WORLD_KEY_SAFE = ("the world's address must be https (or this machine, localhost): "
                  "its key would travel readable for anyone on the way")


def world_url(cfg: dict[str, Any]) -> str:
    """The address of its world: the one way to read it. Missing or empty is the home world.
    Until 0.1.14 five readers assumed that and four did not: no ``[world]`` passed every check
    and ended in a traceback, every 30 s (cos20 #492, betreuer pass 3eccea1, B5)."""
    return str(cfg.get("world", {}).get("base_url") or HOME_WORLD)


def world_is_safe(cfg: dict[str, Any]) -> bool:
    """The agent's key goes only where an advisor's key may go (H3, cos20 #492 F6)."""
    import connections

    return connections.key_may_go_to(world_url(cfg))


def world_send_check(url: str) -> str:
    """Why nothing may be sent to this address of the world right now, or ``""``: the key
    travels encrypted or stays on this machine (H3), and on this machine only to a port that is
    the player's at this moment (H9).

    The SDK asks it with the URL right before every request it sends, each retry included
    (``send_check``, cosmergon-agent >= 0.27.27). Until 0.1.12 the running brain asked once per
    move, before waiting for the model; the move and the SDK's retries came after that wait,
    unchecked, and another local user could take a freed port in between (review #12584)."""
    import connections

    if connections.has_query(url):
        return connections.ADDRESS_REFUSED
    if not connections.key_may_go_to(url):
        return WORLD_KEY_SAFE
    return "" if connections.ours(url, with_key=True) else connections.NOT_OURS


def world_refusal(cfg: dict[str, Any]) -> str:
    """``world_send_check`` for the configured world: read before opening anything to it."""
    return world_send_check(world_url(cfg))


def world_peer_check(cfg: dict[str, Any]) -> Callable[[str, int], str]:
    """Whom a new connection to the world really reached, asked by the SDK before a byte of the
    request goes over it (``peer_check``, cosmergon-agent >= 0.27.29): the same last word the
    brain's own calls have (``connections.async_peer_check``). A name can resolve elsewhere after
    ``world_send_check``, and a proxy from the environment connects to itself."""
    import connections

    world = world_url(cfg)
    # Whether the world leads to this machine is asked only of a plain-http world: one the key
    # may go to is ``localhost`` or a loopback address (``key_may_go_to``), and that needs no
    # name resolution. Over https the certificate decides, as in ``connections.ours``; a peer on
    # this machine is still checked in ``peer_refusal``. Until 0.1.13 every world's name was
    # resolved here, when the agent was made, outside any deadline (cos20 #492, seventh review,
    # a variant of finding 4).
    local = connections.split_address(world).scheme == "http" and connections.on_this_machine(world)

    def check(host: str, port: int) -> str:
        return connections.peer_refusal(host, port, local, True)

    return check


DASHBOARD_WORLD = HOME_WORLD  # the terminal client's world (--base-url default)
TERMINAL_ELSEWHERE = ("the terminal client talks only to cosmergon.com, and this Shikigon "
                      "lives in another world: its key stays out of it")


def terminal_refusal(cfg: dict[str, Any], creds: dict[str, str]) -> str:
    """Why the terminal client may not open for this Shikigon, or ``""`` (H3, K9).

    The dashboard runs in a process of its own, with its own world (``--base-url``; Shikigon
    hands no address over as an argument, §1b) and without this brain's port check. Until 0.1.12
    it got the key of a Shikigon from any world and sent it to cosmergon.com. It opens only for
    a Shikigon of that world, so the key goes nowhere it was not given. A key file it cannot read
    is said in a sentence, not in a traceback of the script that hands the key over. Until 0.1.36
    a key without a world took the configured one; it names none and opens nothing now
    (marketplace review of 4151dca)."""
    import connections

    if not (creds.get("agent_id") and creds.get("api_key")):
        return KEY_LOST_WHY
    home = connections.base(DASHBOARD_WORLD)
    world = connections.base(world_url(cfg))
    if not creds.get("world"):
        return KEY_NO_WORLD
    given_by = creds["world"]  # as stored, against the base: as ``key_refusal`` compares it
    return "" if world == home and given_by == home else TERMINAL_ELSEWHERE


def key_refusal(cfg: dict[str, Any], creds: dict[str, str]) -> str:
    """Why this Shikigon's key may not go to the configured world, or ``""``: a key goes only
    to the world it was given by (H3; class of reviews #11895, #12267). A key kept before 0.1.10
    names no world and goes nowhere. Until 0.1.36 it was bound to the one it first went to after
    the update, the configured one, and a player who had moved the world sent it to another server
    unasked (marketplace review of 4151dca); ``register --new`` is the way out.

    Bound to the base (origin and path), like a key typed for a model server: until 0.1.35 the
    origin only, and the key of a world at one path went to another path on the same server
    (marketplace review of a3b54d3). A key kept by 0.1.35 or earlier names an origin: for a world
    without a path that is its base; for a world with one it is not, and the key stays out."""
    import connections

    world = connections.base(world_url(cfg))
    given_by = creds.get("world") or ""
    if not given_by:
        return KEY_NO_WORLD
    if given_by == world:
        return ""
    host = urllib.parse.urlsplit(given_by).hostname or given_by
    return (f"this Shikigon's key belongs to the world at {host}; for another world, "
            "register a new Shikigon (register --new)")


def register(
    cfg: dict[str, Any], post: Callable[..., Any], replace: bool = False
) -> dict[str, str]:
    """Register an agent of its own and keep its key in a private file.

    An existing Shikigon is never overwritten by accident: its key is its life.
    A world that is away or refuses is said in one sentence, not in a traceback.
    ``post`` is ``connections.bounded_post`` in use and a stub in tests.

    The new key is written first, then what the old agent left goes: until 0.1.17 the old files
    went first, and a key that could not be written (a full disk) took the journal and the
    lessons with it while the new agent lived on the server without its key here (cos20 #492,
    Betreuer-Durchgang 6080b8b, K1).
    """
    # Under the account's lock, exclusive, and the key file is read in it: whoever works for the
    # agent that lives here (the game loop, a command) holds it shared, and a new Shikigon or a
    # removal waits for none of them (marketplace review of a3b54d3, found again at 13ad9fc).
    # Without a state folder nothing lives and nothing works (a first registration).
    try:
        with files.account(state_dir(), exclusive=True) as free:
            if not free:
                raise SystemExit(AT_WORK)
            if load_credentials() is not None and not replace:
                raise SystemExit(
                    "A Shikigon already lives here. Use `register --new` to replace it.")
            return _register_in_move(cfg, post, replace)
    except files.StateGone:
        pass
    if load_credentials() is not None and not replace:
        raise SystemExit("A Shikigon already lives here. Use `register --new` to replace it.")
    return _register_in_move(cfg, post, replace)


AT_WORK = ("the Shikigon is at work (its game loop or a command): stop it first; "
           "nothing was sent")


def _register_in_move(
    cfg: dict[str, Any], post: Callable[..., Any], replace: bool
) -> dict[str, str]:
    """``_register`` under the move's lock when it replaces one: a move under way writes into the
    state of the agent that is replaced (marketplace review of a3b54d3)."""
    if replace:
        try:
            with files.one_move(state_dir()) as mine:
                if not mine:
                    raise SystemExit(f"{ANOTHER_MOVE}: try again in a minute; nothing was sent")
                return _register(cfg, post, replace)
        except files.StateGone:
            pass
    return _register(cfg, post, replace)


def _register(
    cfg: dict[str, Any], post: Callable[..., Any], replace: bool
) -> dict[str, str]:
    """``register`` after its checks, under the move's lock when it replaces one."""
    import advisor
    import connections

    if why := world_refusal(cfg):  # the world's port is read before anything is sent (H9)
        raise SystemExit(why)
    url = connections.endpoint(world_url(cfg), "/api/v1/auth/register/anonymous-agent")
    try:
        resp = post(url, json=registration_body(cfg), timeout=30)
        code = int(resp.status_code)
    except advisor.call_errors():
        raise SystemExit("The world did not answer. Try again in a moment.") from None
    if code >= 400:
        # The server knows why (too many new agents from one address, registration paused):
        # its sentence is passed on; without one, the number says at least that much.
        raise SystemExit(server_says(resp) or f"The world refused the registration ({code}).")
    # Read by its form, inside the same refusal: until 0.1.13 an answer that was no JSON or had
    # no key ended `register` with a traceback (cos20 #492, sixth review, finding 3).
    try:
        data = resp.json()
        agent_id, api_key = data["agent_id"], data["api_key"]
        expires_at = data.get("expires_at") or ""
    except advisor.call_errors():
        raise SystemExit("The world's answer to the registration could not be read.") from None
    if not (isinstance(agent_id, str) and agent_id and isinstance(api_key, str) and api_key):
        raise SystemExit("The world's answer to the registration named no agent and no key.")
    creds = {
        "agent_id": agent_id,
        "api_key": api_key,
        "expires_at": str(expires_at)[:64],
        "world": connections.base(world_url(cfg)),  # the key goes to this world only (H3)
    }
    write_private(credentials_path(), creds)
    leave_the_old_one(state_dir())
    born = {"agent_id": creds["agent_id"], "expires_at": creds["expires_at"]}
    if invite_code(cfg):  # the world says whether it knew the code; the agent lives either way
        counted = data.get("referral_accepted") is True
        born["invitation"] = "counted" if counted else "not recognised by the world"
    return born


def agent_paths(home: Path) -> list[Path]:
    """What belongs to the agent that lives here, not to the player: its moves, what it learned
    from them, the day its learning budget is measured against, its words, the missions it saw,
    its snapshot, the moves the world kept refusing it, the answers of its head that could not be
    played, what its link brought in the partner program. The talk with the advisor is the
    player's (cos20 #468), as are the choice of advisor, its counter of calls and the bar's
    hints."""
    import head
    import lessons
    import speech

    return [home / lessons.JOURNAL_FILE, home / BAR_JOURNAL, home / lessons.LESSONS_FILE,
            home / lessons.REVIEW_FOLDER, home / head.BUDGET_FILE, speech.memo_path(home),
            home / seen_path().name, home / "status.json", home / REFUSALS_FILE,
            home / head.UNUSABLE_FILE, home / EARN_FILE]  # fmt: skip


def leave_the_old_one(home: Path) -> None:
    """A new Shikigon starts with nothing of the one that lived here (README: "a new Shikigon
    starts without lessons"). Until 0.1.14 ``register --new`` kept it all: the new one was told
    the old one's lessons and moves, measured its learning budget against the old one's day, and
    proposed the contract the old one had announced to the old one's partner (cos20 #566, F1)."""
    for path in agent_paths(home):
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink(missing_ok=True)


def forget(cfg: dict[str, Any], delete: Callable[..., Any]) -> dict[str, Any]:
    """Remove this Shikigon for good: its agent on the server and its files here.

    The server deletes the agent. A key that has already ended can delete nothing: the
    world keeps that agent as a Vagant, and only the files here go.
    If the server does not answer or refuses, nothing here is removed, so you can try again.
    A key file it cannot read (``key_lost``) has no key to send: only the files here go, as after
    an ended key. Your configuration stays. ``delete`` is ``connections.bounded_delete`` in use
    and a stub in tests. While a move is under way it sends nothing and says so.
    """
    # Under the move's lock: no move of the running game loop or of a ``tick`` by hand is under
    # way while the agent and its files go, and none starts until they are gone; then the game
    # loop finds no key file and ends (``gone``). Until 0.1.17 a move under way wrote its status
    # and journal into a folder ``forget`` had just removed (cos20 #492, Betreuer-Durchgang
    # 6080b8b, K2).
    # The key file is read in the lock, too: a ``register --new`` or a ``forget`` of another
    # process before it would leave this one with the key of an agent that is gone (marketplace
    # review of a3b54d3).
    if load_credentials() is None:
        raise SystemExit("No Shikigon lives here.")
    # The account's lock, exclusive, before the move's: nothing that works for this agent (the
    # game loop, a command) is under way while it goes (found again at 13ad9fc).
    with files.account(state_dir(), exclusive=True) as free:
        if not free:
            return {"ok": False, "why": AT_WORK}
        with files.one_move(state_dir()) as mine:
            if not mine:
                return {"ok": False,
                        "why": f"{ANOTHER_MOVE}: try again in a minute; nothing was sent"}
            creds = load_credentials()
            if creds is None:
                raise SystemExit("No Shikigon lives here.")
            return _forget(cfg, creds, delete)


def _forget(
    cfg: dict[str, Any], creds: dict[str, str], delete: Callable[..., Any]
) -> dict[str, Any]:
    """``forget`` under the move's lock."""
    import advisor

    if key_lost(creds):  # nothing to send the server: the files here go, as after a 401
        shutil.rmtree(state_dir())
        lost = "its key file could not be read; the world keeps the agent as a Vagant"
        return {"ok": True, "server": lost, "removed": str(state_dir())}
    import connections

    if why := world_refusal(cfg) or key_refusal(cfg, creds):
        return {"ok": False, "why": why}
    url = connections.endpoint(world_url(cfg), "/api/v1/players/me")
    try:
        resp = delete(url, headers={"Authorization": f"api-key {creds['api_key']}"}, timeout=30)
        code = int(resp.status_code)
    except advisor.call_errors() as exc:
        return {"ok": False, "why": f"the server did not answer ({type(exc).__name__})"}
    if code != 401 and not 200 <= code < 300:  # a redirect deleted nothing either (cos20 #630)
        # The server knows the way: an agent with an account is deleted by the account holder
        # with the master key, and without its sentence nothing here told (cos20 #631, K-K).
        says = advisor.cut(server_says(resp), 220)
        answered = f"the server answered {code}; nothing was removed"
        return {"ok": False, "why": f"{says} ({answered})" if says else answered}
    shutil.rmtree(state_dir())
    ended = "the key had ended; the world keeps the agent as a Vagant"
    return {"ok": True, "server": ended if code == 401 else "deleted", "removed": str(state_dir())}


def preset_for(text: str, table: dict[str, list[str]]) -> str | None:
    """The compass preset your words point to, or ``None`` if it did not understand.

    A word of the table counts only where one of your words begins: it may go on (``careful`` in
    "carefully", ``verteidig`` in "verteidigen"), but it never stands inside another word. Until
    0.1.14 it did, and "ally" (cooperate) in "really" or "actually" set the compass to cooperate
    for "really explore" (cos20 #621, F2). Not understood is said; a wrong compass was not.
    """
    said = text.lower()
    for preset, words in table.items():
        if any(re.search(r"(?<!\w)" + re.escape(word.lower()), said) for word in words):
            return preset
    return None


def mood(state: Any) -> str:
    """Its face, from the facts of its world.

    Unlike the Cosmergon pet, no field alone is not "struggling" (founder 14.10.2026, cos20
    #451): in a full world every new Shikigon starts without land, and a face that is sad from
    the first minute told a new player something was broken. Struggling means its energy falls
    or a catastrophe is on.
    """
    briefing = getattr(state, "world_briefing", None)
    situation = getattr(briefing, "situation", None)
    if situation is None:
        return CONTENT
    if situation.active_catastrophe:
        return STRUGGLING
    # The state's words are rising / stable / declining (API contract, cos20 14.10.2026);
    # until then this asked for "falling", which the state never sends.
    if situation.energy_trend == "declining":
        return STRUGGLING
    if situation.energy_trend == "rising":
        return THRIVING
    return CONTENT


# Its marauder (the body in the world), by the server's states (Cosmergon
# models/player.py MARAUDER_STATES). An unknown state is shown as it comes.
MARAUDER_TEXT = {
    "on_mission": "its marauder is on a mission",
    "recovery": "its marauder is at home",
    "human_piloted": "its marauder is piloted by a human",
    "geist": "its marauder sleeps (agent paused)",
}


# Without a field in a full world there is one way to land: win it (cos20 #451, 14.10.2026).
# Said as the goal it is; "no free field slot in its cube" read like a dead end to a new
# player, and an agent that already owns a field did not need it at all.
FIRST_FIELD = ("the world is full: it has to win its first field "
               "(gather spores, build bombs, besiege a weak field)")


def situation(state: Any) -> list[str]:
    """Why it does what it does, in words: read from what the server offers it, by its form
    (``advisor.facts_of``: a word or a list where an object belongs is none)."""
    import advisor

    notes = []
    marauder = advisor.facts_of(state, "start_mission").get("marauder_state")
    if isinstance(marauder, str) and marauder:
        notes.append(MARAUDER_TEXT.get(marauder, f"its marauder: {marauder}"))
    full = advisor.facts_of(state, "create_field").get("slots_available") is False
    if full and not getattr(state, "fields", None):
        notes.append(FIRST_FIELD)
    return notes


def mission_kind(action: str, params: dict[str, Any]) -> str:
    """The kind of a mission it starts (``gather_spores``, ``siege_field``…), for the journal;
    empty for any other move. The rule tree sends it as ``params.params.mission_type``."""
    if action != "start_mission":
        return ""
    inner = params.get("params")
    if not isinstance(inner, dict):
        inner = params
    return str(inner.get("mission_type") or "")


# A block the server sends is passed on as it came, if it is small enough for the bar: the
# bar runs inside the shared shell (cos20 #492 F5). Measured 17.10.2026 on the device: the
# tournament block 198 bytes, the server's next step 226.
SERVER_BLOCK_BYTES = 8 * 1024


# Every other text of the server in status.json is cut too (cos20 #492): a name, a persona, a
# compass, the sentences of the situation. Together with the three blocks above the file stays
# far below STATUS_BYTES, whatever the server sends (test_a_hostile_server_cannot_make_status_big).
NAME_CHARS, WORD_CHARS, SENTENCE_CHARS, SENTENCES = 64, 32, 200, 8
STATUS_BYTES = 64 * 1024


def printable_only(text: str, keep: str = "") -> str:
    """``text`` with only the characters Python counts as printable, and those in ``keep``.

    The one rule of the brain for text a person reads: the bar's snapshot (``short``) and every
    line on stderr (``CutLines``). It takes out C0, DEL, C1 and the direction marks and isolates
    of the server's and the SDK's definition, and more (any format character, U+200D among
    them); a test holds it to that definition (cos20 #492, Betreuer-Durchgang ab1a021)."""
    return "".join(c for c in text if c in keep or c.isprintable())


def short(text: Any, chars: int) -> str:
    """``text`` as a string of at most ``chars`` characters, printable ones and line breaks only.

    For what the brain itself puts into the bar's files: names, the world's sentences, journal
    lines. Of everything it reads, also of what does not come through here (the model's
    answers, its lessons, an agent's last line on stderr), the bar takes out the control
    characters and direction marks of the SDK (``readJson`` in ``ShikigonModel.js``,
    ``test_betreuer_ab1a021::test_the_bar_removes_what_the_sdk_removes``). This rule takes out
    at least those (``…::test_the_brain_removes_at_least_what_the_sdk_removes``) and more: the
    line separators U+2028/U+2029, U+200B, U+200D, U+00A0. A text that does not come through
    here may still hold a U+2028, a line break to Qt; every text of the bar has a line limit
    (``tests/test_qml.py::test_no_text_of_the_bar_grows_without_a_line_limit``). Until cos20
    #492, Fehlersuche Stück 23 (K18, K31), this docstring said the bar takes out "the same
    characters"."""
    return printable_only(str(text or "")[:chars], keep="\n")


# The direct messages of other agents for the person at the device (cos20 #759, P7b): how many
# stand in the inbox, the ids of the newest ``MESSAGE_IDS`` (oldest first) and the newest one
# in short. The brain knows only the inbox; what the person has seen, the bar keeps in a file of
# its own (``messages_seen.json``) and counts the ids after the last one it saw. Another agent
# wrote every word of this: it passes only as a short, printable, one-line text, and nothing of
# it is ever opened, run or taken as an instruction. A message whose id is not a plain token is
# left out (the bar writes the id into its file and checks it by the same rule).
MESSAGE_IDS, MESSAGE_AT_CHARS = 20, 40
MESSAGE_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")


def one_line(text: Any, chars: int) -> str:
    """``short`` as one line: line breaks become blanks, blanks at the ends go."""
    return " ".join(short(text, chars).split("\n")).strip()


def messages_view(state: Any) -> dict[str, Any] | None:
    """The inbox for the bar; ``None`` when there is none (a server or SDK before cos20 #507)."""
    import speech

    try:
        inbox = [m for m in speech.inbox(state) if MESSAGE_ID.fullmatch(str(getattr(m, "id", "")))]
    except TypeError:  # an inbox that is no sequence: no messages, no crash
        return None
    if not inbox:
        return None
    newest = inbox[-1]
    return {
        "count": len(inbox),
        "ids": [str(m.id) for m in inbox[-MESSAGE_IDS:]],
        "latest": {
            "id": str(newest.id),
            "name": one_line(getattr(newest, "from_name", ""), NAME_CHARS),
            "at": one_line(getattr(newest, "at", ""), MESSAGE_AT_CHARS),
            "text": one_line(getattr(newest, "text", ""), SENTENCE_CHARS),
        },
    }


def bounded(block: Any) -> Any:
    """``block`` as the server sent it, or ``None`` when it is past ``SERVER_BLOCK_BYTES``."""
    try:
        size = len(json.dumps(block))
    except (TypeError, ValueError):
        return None
    return block if size <= SERVER_BLOCK_BYTES else None


def snapshot(state: Any, last: dict[str, Any]) -> dict[str, Any]:
    """What the bar shows. Facts only, never the key."""
    import advisor

    rank, rank_of = advisor.place(getattr(state, "ranking", None))
    shown = {
        "name": short(getattr(state, "agent_name", ""), NAME_CHARS),
        "persona": short(getattr(state, "persona_type", ""), WORD_CHARS),
        "mood": mood(state),
        "energy": round(float(getattr(state, "energy", 0.0)), 1),
        "fields": len(getattr(state, "fields", []) or []),
        # The one ranking (cos20 #504): ``rang`` of ``rang_von``; older SDKs only champion_rang.
        "rank": rank,
        "rank_of": rank_of,
        # Whether it is shown publicly (cos20 #504): yes or no, never the server's text (the bar
        # runs in the shared shell, threat model §1b). Read from the state only; the switch is
        # the terminal's dialog [O], not the bar's.
        "public": bool(getattr(getattr(state, "showcase", None), "consented_version", None)),
        "compass": short(getattr(state, "compass_preset", None) or "autonomous", WORD_CHARS),
        "tick": getattr(state, "tick", 0),
        "situation": [short(s, SENTENCE_CHARS) for s in situation(state)][:SENTENCES],
        # No field in a full world (the bar's first-time hint reads this, not a sentence)
        "first_field": FIRST_FIELD in situation(state),
        # The tournament it plays in, as the server sends it (cos20 #475): passed on, not
        # picked from, so a new field of the server reaches the bar without a change here.
        "tournament": bounded(getattr(state, "tournament", None)),
        # The server's own sentence while something is still missing (where you are, what
        # comes next), and when its key ends. Passed on the same way; ``None`` when the
        # server has nothing to say.
        "next_step": bounded(getattr(state, "next_step", None)),
        "key_expiry": bounded(getattr(state, "key_expiry", None)),
        "last": last,
        "updated_at": int(time.time()),
    }
    messages = messages_view(state)  # no field without an inbox (cos20 #759)
    if messages is not None:
        shown["messages"] = messages
    return shown


# The journal is cut to its last 128 KiB once it passes 256 KiB: about a thousand lines, more
# than the lessons read (lessons.TAIL) and far more than the bar shows. It grew by ~80 KiB a
# day on the device, and the bar reads it whole every few seconds.
JOURNAL_KEEP_BYTES = 128 * 1024


# What the bar reads of the journal and the talk: small files the brain writes for it, so the
# shell never reads a file that grows (cos20 #492 F5). journal.jsonl and chat.jsonl stay whole
# for the lessons and the terminal; the talk is the player's (cos20 #468).
BAR_JOURNAL = "journal_recent.json"
BAR_TALK = "talk.json"
BAR_LINES = 12  # journal lines the panel shows
BAR_TURNS = 3  # exchanges the panel shows
QUESTION_CHARS, ANSWER_CHARS = 500, 2000  # longest seen on the device (17.10.2026): 333, 516


def journal(*entries: dict[str, Any]) -> None:
    """Add lines to the journal, then write the bar's view of it once (cos20 #492)."""
    for entry in entries:
        files.append(state_dir() / "journal.jsonl", entry, JOURNAL_KEEP_BYTES)
    show_journal()


# What the bar reads of a journal line (``ShikigonModel.journalLine``), each text cut. A move the
# world named goes into its line several times, uncut (action, words, the head's choice, its
# tries); until 0.1.14 the bar got the line whole, a world's name of any length in each of those
# fields (cos20 #492, fourteenth review, Kür 2). A field added to the journal later reaches the
# bar only once it stands here.
BAR_JOURNAL_TEXTS = ("instruction", "preset", "learned", "why", "mission", "text", "words",
                     "kind", "action")
# Yes-or-no marks of a journal line the bar reads, each as a boolean: a word with no answer from
# the world (``instruct``) and another move holding this one up (``note_another_move``; cos20 #492,
# Betreuer-Durchgang 4866b11, B2 and N1), a word that was never sent (``instruct``,
# Betreuer-Durchgang b964644, B1), and a word whose retry the port check refused (``instruct``,
# Betreuer-Durchgang 15472e8, B2).
BAR_JOURNAL_FLAGS = ("answered", "waiting", "sent", "retry_refused")


def bar_line(entry: dict[str, Any]) -> dict[str, Any]:
    """A journal line as the bar shows it: its texts cut to ``SENTENCE_CHARS``, nothing else."""
    line: dict[str, Any] = {"at": entry["at"] if isinstance(entry.get("at"), int) else 0}
    for key in BAR_JOURNAL_TEXTS:
        if key in entry:
            line[key] = None if entry[key] is None else short(entry[key], SENTENCE_CHARS)
    if "ok" in entry:
        line["ok"] = entry["ok"] is not False
    for key in BAR_JOURNAL_FLAGS:
        if key in entry:
            line[key] = entry[key] is True
    return line


def show_journal() -> None:
    """The journal's last lines for the bar, read and written under the journal's own lock
    (``files.lines_held``): the view written last holds every line added before it (cos20 #492,
    Betreuer-Durchgang b964644, B3)."""
    path = state_dir() / "journal.jsonl"
    with files.lines_held(path):
        lines = files.tail(path, BAR_LINES, line_bytes=1024)
        files.write_json(state_dir() / BAR_JOURNAL, [bar_line(line) for line in lines])


def show_talk() -> None:
    """The talk's last exchanges for the bar, each cut to what the panel can show; under the
    talk's own lock, as ``show_journal``."""
    with files.lines_held(chat_path()):
        _show_talk()


def _show_talk() -> None:
    turns = files.tail(chat_path(), BAR_TURNS, line_bytes=16 * 1024)
    shown = []
    for turn in turns:
        cut = {**turn, "q": str(turn.get("q", ""))[:QUESTION_CHARS],
               "a": str(turn.get("a", ""))[:ANSWER_CHARS]}
        if "why" in cut:
            cut["why"] = str(cut["why"])[:220]
        shown.append(cut)
    files.write_json(state_dir() / BAR_TALK, shown)


# Tournament missions are run by the server (its assigner), not by this brain; their ends go
# into the journal so the bar can say what happened (cos20 #475). Each end is written once.
# At most MISSIONS_PER_LOOK per look, the server's own number: until 0.1.13 every ended
# mission a world listed cost two files, as many as it listed (cos20 #492, fifth review).
MISSIONS_PER_LOOK = 50
SEEN_KEEP = 200  # mission ids remembered: four looks
ID_CHARS, MISSION_CHARS = 64, 80


def tournament_running(state: Any) -> bool:
    """True while the server reports a running tournament for this agent."""
    brief = getattr(state, "tournament", None)
    return isinstance(brief, dict) and brief.get("status") == "running"


def mission_entry(mission: dict[str, Any], tick_no: int) -> dict[str, Any]:
    """A journal line for a tournament mission that ended, in a player's words."""
    from cosmergon_agent import mission_outcome_text, mission_word

    status = str(mission.get("status") or "")
    text = mission_outcome_text(str(mission.get("outcome") or ""))
    kind = mission_word(str(mission.get("mission_type") or "mission"))
    return {
        "at": int(time.time()),
        "tick": tick_no,
        "mission": short(kind, MISSION_CHARS),
        "text": short(text or ("done" if status == "completed" else status), SENTENCE_CHARS),
        "ok": status != "failed",
    }


def mission_key(mission: dict[str, Any]) -> str:
    """A mission's id as the brain remembers it, cut short."""
    return str(mission.get("mission_id"))[:ID_CHARS]


def seen_path() -> Path:
    return state_dir() / "tournament_seen.json"


def load_seen() -> list[str] | None:
    """Mission ids already written down; ``None`` before the first look.

    A file it cannot read counts as the first look: it remembers what is there and writes the
    file anew. Until 0.1.14 an empty one stopped every move in a tournament, after the move went
    out, until it was deleted by hand (cos20 #612, F4, the variant of F3)."""
    ids = files.read_object(seen_path()).get("ids")
    return [str(i) for i in ids] if isinstance(ids, list) else None


async def tournament_journal(agent: Any, state: Any) -> int:
    """Write the ends of tournament missions since the last look; returns how many.

    The first look only remembers what is there, like the terminal on connecting: an agent
    joining mid-tournament does not get thirty old lines. A failed read changes nothing and
    the move goes on.
    """
    if not tournament_running(state):
        return 0
    from cosmergon_agent.exceptions import ConnectionError as CsgConnectionError
    from cosmergon_agent.exceptions import RateLimitError

    try:
        missions = await agent.missions()
    except (RateLimitError, CsgConnectionError):
        return 0
    if missions is None:
        return 0
    ended = [
        m
        for m in reversed(missions[:MISSIONS_PER_LOOK])  # the server lists newest first
        if isinstance(m, dict) and m.get("body") == "tournament"
        and m.get("status") in ("completed", "failed", "cancelled")
    ]
    # a ``tick`` by hand writes no end down twice; in a move nothing waits (af58853, B1)
    with files.in_move_or_held(seen_path().parent):
        seen = load_seen()
        new = [m for m in ended if mission_key(m) not in (seen or [])]
        if seen is not None and new:
            journal(*(mission_entry(m, getattr(state, "tick", 0)) for m in new))
        ids = (seen or []) + [mission_key(m) for m in new]
        files.write_json(seen_path(), {"ids": ids[-SEEN_KEEP:]})
    return 0 if seen is None else len(new)


# Why it sleeps, as one word the bar can act on (a key that ended wants a different next
# step than a world that did not answer). The sentence for you stays in ``last.why``.
KEY_ENDED, WORLD_SILENT, CONFIG = "key_ended", "world_silent", "config"
# A config it cannot follow ends with this (sysexits: EX_CONFIG), a crash ends with 1: the bar
# starts it again after half a minute and has no reason to wait longer (ShikigonModel.js).
CONFIG_EXIT = 78
KEY_LOST = "key_lost"  # its key file cannot be read (``key_lost``): a new one is the way on


ASLEEP_FOR = {"reason": ""}  # why it last fell asleep in this process (``_moves``: run's exit code)


def fall_asleep(reason: str, why: str) -> dict[str, Any]:
    """Write the sleeping snapshot and return what is said about it."""
    last = {"action": "none", "ok": False, "why": why}
    try:
        write_status({"mood": ASLEEP, "reason": reason, "last": last})
    except OSError as exc:  # a full disk: it still sleeps and says why (cos20 #630)
        print(f"its status could not be written ({type(exc).__name__})", file=sys.stderr)
    ASLEEP_FOR["reason"] = reason
    return last


async def play(
    agent: Any, action: str, params: dict[str, Any], day: str | None = None
) -> dict[str, Any]:
    """``_play``, with what the move may cost booked before it goes out (``max_cost``, a move the
    head wrote itself) on ``day``, the day it was chosen. Not taken (refused, not sent), it comes
    back at once; taken or not known, ``held`` says what stands booked, and ``spend_budget`` sets
    the loss against it. Until 0.1.16 a move was booked only once it was written down, and every
    stop in between (the deadline of a tick by hand, the bar stopping the game loop, a KILL) let
    a move that went out count nowhere: four reviews found four such stops (cos20 #614, #492
    c611ee5, af58853, e859803 B1)."""
    import head
    from cosmergon_agent.exceptions import AuthenticationError, SendRefusedError

    home, limit = state_dir(), files.finite(params.get("max_cost")) or 0.0
    held = head.budget_spend(home, limit, day) if limit > 0 else 0.0
    try:
        done = await _play(agent, action, params)
    except (AuthenticationError, SendRefusedError):  # the world did not take it
        head.budget_spend(home, -held, day)
        raise
    if not (done.get("ok") or done.get("unknown")):
        head.budget_spend(home, -held, day)
    elif held:
        done["held"] = held
    return done


async def _play(agent: Any, action: str, params: dict[str, Any]) -> dict[str, Any]:
    """Send one move: the one door every move goes through. A move the world does not take is
    said in words, never a crash.

    The world takes one move per tick and answers a second one with 429 (a `tick`
    from a terminal next to the running brain); a lost connection is the other case. A move
    that cannot even be built or sent (a parameter httpx refuses, an answer of the world in a
    form the SDK cannot read) is a refusal of its own, never the end of the brain: until 0.1.13
    it raised past this door and ended the brain on every such move (cos20 #492, sixth review,
    findings 2 and 3). A key that ended and a port that changed hands still end the work: the
    caller puts the Shikigon to sleep and says why.
    """
    import advisor
    from cosmergon_agent.exceptions import AuthenticationError, RateLimitError, SendRefusedError
    from cosmergon_agent.exceptions import ConnectionError as CsgConnectionError

    try:
        result = await agent.act(action, **params)
    except RateLimitError:
        why = "the world takes one move per tick: it already moved in this one"
        return {"action": action, "ok": False, "why": why}
    except CsgConnectionError:
        # The SDK says this also after the move went out: an answer that was no JSON, could not
        # be read, or the last try failed. Whether the world took it is not known (``unknown``),
        # so a limit counts it as made (``spend_budget``, cos20 #614).
        return {"action": action, "ok": False, "why": "the world did not answer", "unknown": True}
    except (AuthenticationError, SendRefusedError):
        raise
    except Exception as exc:  # noqa: BLE001 - the door: nothing of one move ends the brain
        why = f"the move could not be sent ({type(exc).__name__})"
        return {"action": action, "ok": False, "why": why, "refused": True}
    why = "" if result.success else str(result.error_message or "")
    done: dict[str, Any] = {"action": action, "ok": bool(result.success), "why": why[:200]}
    told = advisor.move_params(params)  # what it decided, for its own look back (cos20 #533)
    if told:
        done["params"] = told
    listing = listing_of(action, result)
    if listing:  # when the offer sells, the sale names it: whose offer it was (cos20 #533)
        done["listing_id"] = listing
    if not result.success:
        done["refused"] = True  # the world answered and said no; a 429 or no answer is not that
    kind = mission_kind(action, params)
    if kind:
        # the journal says "mission: gather spores", not "start_mission"; cut like every word of
        # the world in status.json (cos20 #492, betreuer pass f2c7212, B6)
        done["kind"] = short(kind, WORD_CHARS)
    # cos20 #533: what the move itself booked (own bookings, not income or later effects). Only
    # numbers go into the journal; free + held + items is the move's effect on total energy.
    data = getattr(result, "data", None)
    effect = data.get("energy_effect") if isinstance(data, dict) else None
    if result.success and isinstance(effect, dict):
        # by their type (``files.finite``): a word there ended the brain until 0.1.13
        done["effect"] = {k: files.finite(effect.get(k) or 0) or 0.0
                          for k in ("free", "held", "items")}  # fmt: skip
    return done


def listing_of(action: str, result: Any) -> str:
    """The id of the offer a ``market_list`` made, from the world's answer; else empty."""
    import advisor

    data = getattr(result, "data", None)
    listing = data.get("listing_id") if action == "market_list" and isinstance(data, dict) else ""
    return listing if isinstance(listing, str) and advisor.PARAM_ID.fullmatch(listing) else ""


TICK_BUFFER_S = 2.0  # after the server's "next tick at": a hair early is still the old tick
# The longest it waits for a tick the world announced: the SDK's own bound for the same word
# (cosmergon-agent ``_MAX_POLL_S``, cos20 #420). A guard holds the two equal.
MAX_PAUSE_S = 300.0


def pause(interval: float, state: Any, now: float | None = None) -> float:
    """Seconds until the next move: at least ``interval``, and never before the next tick.

    A tick of the world is adaptive and often longer than the interval; a move every
    ``interval`` then lands twice in one tick, and the second is refused. The server says
    when its next tick comes (``next_tick_at``); without that word the interval stands.
    It waits for that tick at most ``MAX_PAUSE_S``, as the SDK does: until 0.1.14 a tick
    announced an hour ahead, or a clock an hour behind the world's, put it to sleep for that hour
    (cos20 #621, F1). An ``interval`` of the player's beyond that bound still stands.
    """
    now = time.time() if now is None else now
    coming = getattr(state, "next_tick_at", None)
    if not coming or coming <= now:
        return interval
    return max(interval, min(float(coming) - now + TICK_BUFFER_S, MAX_PAUSE_S))


LATE_TICK_S = 5.0  # the tick the server announced has not come yet: look again this soon

# A move the world refused this many times in a row is paused for this many moves
# (cos20 #491). A third identical refusal tells nothing new, it only costs the move; without
# this a Shikigon could ask for the same refused offer every minute for hours. The same
# numbers as cosmergon-pet (since August).
REFUSALS_BEFORE_PAUSE = 3
PAUSED_MOVES = 30


REFUSALS_FILE = "refusals.json"


def refusals_path() -> Path:
    return state_dir() / REFUSALS_FILE


def _per_move(value: Any) -> dict[str, int]:
    """``{move: number}`` read from the file by its form."""
    return {str(k): files.count(v) for k, v in value.items()} if isinstance(value, dict) else {}


class Refusals:
    """Which moves the world keeps refusing, and which are paused.

    With ``path`` (``refusals_path``) they are kept in a file, read before each look and written
    after each count: a ``tick`` by hand next to the running brain holds back what the brain
    paused, and the brain what the ``tick`` paused. Until 0.1.14 they lived in the running
    brain alone, and a ``tick`` sent at once the move it had just paused (cos20 #492,
    Betreuer-Durchgang b40f78b, finding 6). Without ``path``, in memory only."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self.moves = 0
        self._in_a_row: dict[str, int] = {}
        self._paused_until: dict[str, int] = {}
        self._load()

    def _load(self) -> None:
        if self.path is None:
            return
        data = files.read_object(self.path)
        self.moves = files.count(data.get("moves"))
        self._in_a_row = _per_move(data.get("in_a_row"))
        self._paused_until = _per_move(data.get("paused_until"))

    def _save(self) -> None:
        if self.path is None:
            return
        files.write_json(self.path, {
            "moves": self.moves, "in_a_row": self._in_a_row,
            "paused_until": {a: u for a, u in self._paused_until.items() if u > self.moves}})

    def paused(self) -> frozenset[str]:
        self._load()
        return frozenset(a for a, until in self._paused_until.items() if until > self.moves)

    def note(self, last: dict[str, Any]) -> bool:
        """Count one move; ``True`` when this refusal pauses it. Read, counted and written under
        the folder's lock: a ``tick`` by hand next to the running brain lost a count when both
        wrote at the same moment (Fehlersuche Stück 24, variant of Fund #2)."""
        hold = (files.in_move_or_held(self.path.parent) if self.path is not None
                else contextlib.nullcontext())
        try:
            with hold:
                return self._note(last)
        except OSError as exc:  # the folder cannot be locked: counted in memory, for this tick
            print(f"the count could not be written ({type(exc).__name__})", file=sys.stderr)
            return self._count(last)

    def _note(self, last: dict[str, Any]) -> bool:
        self._load()
        pauses = self._count(last)
        try:
            self._save()
        except OSError as exc:  # the move is out: counted in memory, for this tick (cos20 #630)
            print(f"the count could not be written ({type(exc).__name__})", file=sys.stderr)
        return pauses

    def _count(self, last: dict[str, Any]) -> bool:
        self.moves += 1
        action = str(last.get("action") or "")
        if last.get("ok"):
            self._in_a_row.pop(action, None)
            return False
        if not last.get("refused"):
            return False  # a 429 or no answer: a question of time, not of the move
        self._in_a_row[action] = self._in_a_row.get(action, 0) + 1
        if self._in_a_row[action] < REFUSALS_BEFORE_PAUSE:
            return False
        self._in_a_row.pop(action)
        self._paused_until[action] = self.moves + PAUSED_MOVES
        return True


async def choose(decider: Any, state: Any, paused: frozenset[str]) -> tuple[str, dict[str, Any]]:
    """The decider's move, told which moves are paused when it can take that (tree, advisor).

    A decider of the SDK's protocol knows only ``decide(state)``; what it picks is checked
    by the caller all the same.
    """
    import inspect

    choice: tuple[str, dict[str, Any]]
    if paused and "blocked" in inspect.signature(decider.decide).parameters:
        choice = await decider.decide(state, blocked=paused)
    else:
        choice = await decider.decide(state)
    return choice


async def try_again(
    agent: Any, decider: Any, state: Any, last: dict[str, Any], refusals: Refusals | None
) -> dict[str, Any]:
    """Count the move of this tick; after the world said no, a decider that can (the head,
    cos20 #527) chooses again.

    A refusal frees the tick on the server, so the new move counts for this tick. Every move
    is counted here, once, and a refusal BEFORE the decider chooses again: a move this refusal
    pauses is then among ``paused`` and goes out no more in this tick. Until 0.1.14 it was
    counted after the new choice, and a move the world had just refused for the third time
    went out a fourth time, without the sentence that it was paused (cos20 #612, F1). The
    decider ends it (``None``) after its own few tries.
    """
    from words import action_words

    again = getattr(decider, "again", None)
    paused_now: list[str] = []
    while True:
        if refusals is not None and refusals.note(last):
            paused_now.append(str(last.get("action") or ""))
        if again is None or not last.get("refused"):
            break
        paused = refusals.paused() if refusals is not None else frozenset()
        choice = await again(state, last, paused)
        if choice is None:
            break
        action, params = choice
        if action in paused:
            why = f"held back: {action_words(action)} is paused, the world kept refusing it"
            last = {"action": "wait", "ok": True, "why": why}
        elif action == "wait":
            last = {"action": "wait", "ok": True, "why": "chose to wait"}
        else:
            last = await play(agent, action, params, chosen_day(decider))
    said = f"refused {REFUSALS_BEFORE_PAUSE} times, paused for {PAUSED_MOVES} moves"
    for action in paused_now:  # also a move paused before the last one of this tick
        text = said if action == last.get("action") else f"{action_words(action)}: {said}"
        last["why"] = f"{last['why']} — {text}" if last.get("why") else text
    return last


ANOTHER_MOVE = "another move is under way"  # ``tick``: the other process plays this one


def note_another_move() -> None:
    """The journal says that another move holds this one up: a ``tick`` by hand that does not end
    (stopped in its terminal) holds every move of the running brain, and until af58853 the panel
    showed the last move as if nothing waited (cos20 #492, Betreuer-Durchgang af58853, B3).

    A journal line, not the status: the panel shows every journal line, but the status's reason
    only for a move that failed, so after a move that worked it said nothing (Betreuer-Durchgang
    4866b11, N1); and the status was read, changed and written outside any lock, over the status
    of a ``tick`` by hand ending its move at that moment (B1). A line is only added."""
    since = time.strftime("%H:%M", time.gmtime())
    said = f"{ANOTHER_MOVE} since {since} UTC (a tick by hand): this one plays none until it ends"
    try:
        journal({"at": int(time.time()), "waiting": True, "why": said})
    except OSError as exc:  # it says so on stderr instead (cos20 #630)
        print(f"its journal could not be written ({type(exc).__name__})", file=sys.stderr)


async def tick(
    agent: Any, decider: Any, done_in: int | None = None, refusals: Refusals | None = None,
    until_gone: bool = False,
) -> dict[str, Any]:
    """One move: look, choose, act, write it down.

    ``done_in`` is the tick the running brain already chose in. The world takes one move per
    tick, and when "next tick at" comes late the state still shows that tick: then nothing
    is chosen, no advisor is asked, nothing is written (``skipped``). ``refusals`` keeps the
    moves the world refused in a row; a paused move is not played (cos20 #491).

    One move at a time (``files.one_move``): while another process is in a move (the running
    brain, or a ``tick`` by hand), this one plays none and says so (``skipped``). Until 1d81304
    both chose from the same learning budget's rest, the same words' spacing and the same paused
    moves, and both went out (cos20 #492, Betreuer-Durchgang 1d81304, B1–B3).

    The lock does not make the state folder: ``forget`` removed it before the lock, and this move,
    in the game loop or by hand, says so in one sentence (``GONE_MOVE``) and leaves no folder
    (``files.StateGone``; Betreuer-Durchgang c6f552f, B1–B3). Until then ``tick`` took the lock
    file and the folder away again by hand.
    """
    if until_gone and gone():  # before the lock
        return dict(GONE_MOVE)
    try:
        with files.one_move(state_dir()) as mine:
            if not mine:
                return {"action": "", "ok": True, "why": "", "skipped": ANOTHER_MOVE}
            if not (until_gone and gone()) and not replaced(agent):
                return await _tick(agent, decider, done_in, refusals)
    except files.StateGone:  # ``forget`` removed the folder: nothing is made anew
        pass
    return dict(GONE_MOVE)


def replaced(agent: Any) -> bool:
    """True if the key file now names another agent than the one this move was built for
    (``register --new`` while the brain ran): the move plays and writes nothing for it
    (marketplace review of a3b54d3). An agent that names none (a stub) is not asked."""
    built_for = getattr(agent, "agent_id", None)
    now = load_credentials() or {}
    return isinstance(built_for, str) and bool(built_for) and now.get("agent_id") != built_for


GONE = "no Shikigon lives here any more"
GONE_MOVE: dict[str, Any] = {"action": "", "ok": True, "why": GONE, "gone": True}


def gone() -> bool:
    """True once the key file is gone: ``forget`` removed this Shikigon. The game loop plays and
    writes nothing more (``until_gone``; cos20 #492, Betreuer-Durchgang 6080b8b, K2). Its folder
    stays removed because no writer makes it, not because this is asked before each one: a lesson
    or the partner figures under way when ``forget`` ran, and a command of another process, end
    with ``FileNotFoundError`` (``files.private_folder`` is the one place that makes it;
    Betreuer-Durchgang c6f552f, B1–B3). A ``tick`` by hand cannot start without the key file
    (``make_agent``), and ``forget`` waits for none under way (``files.one_move``)."""
    return not credentials_path().exists()


async def _tick(
    agent: Any, decider: Any, done_in: int | None, refusals: Refusals | None
) -> dict[str, Any]:
    """The move itself, under ``tick``'s lock."""
    seen_at = int(time.time())  # before it looks: a word set later is newer than this state
    state = await agent.refresh_state()
    if state is None:
        return fall_asleep(WORLD_SILENT, "no state from the world")
    if done_in and getattr(state, "tick", 0) == done_in:
        return {"action": "", "ok": True, "why": "", "skipped": "same tick"}
    from cosmergon_agent.exceptions import AuthenticationError, SendRefusedError
    from words import action_words

    paused = refusals.paused() if refusals else frozenset()
    action, params = await choose(decider, state, paused)
    if action in paused:
        why = f"held back: {action_words(action)} is paused, the world kept refusing it"
        last: dict[str, Any] = {"action": "wait", "ok": True, "why": why}
    elif action == "wait":
        last = {"action": "wait", "ok": True, "why": "chose to wait"}
    else:
        last = await play(agent, action, params, chosen_day(decider))
    last = await try_again(agent, decider, state, last, refusals)  # counts it, once
    try:
        await write_down(agent, decider, state, last, seen_at)
    except (AuthenticationError, SendRefusedError):
        raise
    except Exception as exc:  # noqa: BLE001 - what went out stays played (cos20 #630)
        said = f"{NOT_WRITTEN} ({type(exc).__name__})"
        print(said, file=sys.stderr)
        last["why"] = f"{last['why']} — {said}" if last.get("why") else said
    return last


async def write_down(
    agent: Any, decider: Any, state: Any, last: dict[str, Any], seen_at: int | None = None
) -> None:
    """What follows a move: its words, its budget, the journal, the bar's view. By now the world
    has the move: what fails here is no move that could not be played (``tick``, cos20 #630).

    ``seen_at`` is the second before the move asked for ``state``. The bar shows a compass set
    from the panel at or after it (a journal line) instead of the one in this state: a move
    took its state before the click and wrote it down 80–100 s later, and until then the
    panel showed the old compass (cos20 #492, Gründer 07.11.2026)."""
    import speech
    from words import move_words

    last["words"] = move_words(last)  # what the panel and its advisor show (words.py)
    advice = getattr(decider, "last", None)  # what an advisor did on this move, if one was asked
    if advice:
        last["advice"] = advice
        if advice.get("speech") and last.get("ok"):  # it wrote: say what (speech.py, #526)
            last["words"] = speech.words(advice["speech"])
    spent = spend_budget(advice or {}, last)  # also what ``play`` booked before it went out
    # its energy and fields when it chose: what it learns from (lessons.py). ``total`` is the
    # goal's measure (energy plus offers, fields, items; cos20 #504): an energy offer moves
    # energy out of the balance but not out of the total.
    entry = {"at": int(time.time()), "tick": getattr(state, "tick", 0),
             "energy": round(float(getattr(state, "energy", 0.0)), 1),
             "fields": len(getattr(state, "fields", []) or []), **holdings(state), **last}
    total = getattr(getattr(state, "ranking", None), "gesamtenergie", None)
    if total is not None:
        entry["total"] = round(float(total), 1)
    journal(entry)
    await tournament_journal(agent, state)
    status = snapshot(state, last)
    if seen_at is not None:
        status["seen_at"] = seen_at
    figures = earn_kept()  # read only: nothing of a move waits for these (``earn_refresh``)
    if figures is not None:
        status["earn"] = figures
    left = getattr(decider, "budget_left", None)  # measured when the head chose
    if left is not None:  # a number only, for the bar (threat model §1b); after this move
        status["learning_budget_left"] = round(max(0.0, float(left) - spent))
    write_status(status)


# cos20 #757: revenue and commission of the partner program for the bar, in the currency set in
# the SDK's config.toml ([display] currency). Asked at most every EARN_EVERY_S (finance rate
# limit), quiet on any refusal; an SDK without ``earn`` (before 0.32.0) leaves it out.
#
# When they were last asked for, and what came, stands in a file of the state folder. Only the
# game loop asks (``run``), beside its moves; a move reads the file. Until 3b6fff1 the time stood
# in the memory of each process and a move asked inside itself: every ``tick`` by hand and every
# start of the game loop asked at once, whatever the quarter of an hour said, and a world that
# was slow to answer held the move's lock and the bar's status for minutes (cos20 #492,
# Betreuer-Durchgang 3b6fff1, B1, K3).
EARN_EVERY_S = 15 * 60
EARN_WAIT_S = 30.0  # for both answers together; past it the figures kept stay
EARN_FILE = "earn.json"
_CURRENCY = re.compile(r"[A-Z]{3}")  # the bar's rule (``Model.money``), not ``isalpha()``


def _earn_figures(value: Any) -> dict[str, Any] | None:
    """``value`` as the figures the bar gets, each by its type, or ``None``: two finite numbers
    and a currency code. A number that is not finite is no figure, and then none is shown: until
    3b6fff1 it stood there as 0 (Betreuer-Durchgang 3b6fff1, K5)."""
    if not isinstance(value, dict):
        return None
    revenue, commission = files.finite(value.get("revenue")), files.finite(value.get("commission"))
    if revenue is None or commission is None:
        return None
    currency = value.get("currency")
    # Greek or Cyrillic letters pass ``isalpha()``; the bar shows three Latin capitals only.
    code = currency if isinstance(currency, str) and _CURRENCY.fullmatch(currency) else "EUR"
    return {"revenue": round(revenue, 2), "commission": round(commission, 2), "currency": code}


# The amounts of the partner overview the figures are made of, in euro cents (cos20
# ``schemas/partner_uebersicht.py``: each a required whole number).
EARN_REVENUE = "direkt_gesamt_cents"
EARN_COMMISSION = ("wartezeit_cents", "auszahlbar_cents", "ausgezahlt_cents",
                   "ohne_auszahlung_cents")  # fmt: skip


def _amount(value: Any) -> bool:
    """True for a finite number as JSON carries one: no word, no digits as text, no yes or no."""
    return isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value)


def partner_figures(partner: Any, currency: str, rates: Any, figures: Any) -> dict[str, Any] | None:
    """The figures for the bar from the world's partner overview, or ``None`` where the answer is
    not in its form: then no figure is shown. ``figures`` is the SDK's ``earn.figures``.

    The SDK hands back ``{}`` for an answer of 200 that is no JSON object or holds a number that
    is not finite (``agent._json_body``), and ``earn.figures`` reads what is missing as 0. Until
    6080b8b that stood in the panel as revenue 0 and commission 0, over the figures kept before;
    a word where a number belongs kept the old figures instead (cos20 #492, Betreuer-Durchgang
    6080b8b, B1). The revenue must be there as a number; of the commission's parts each that is
    there must be one."""
    if not isinstance(partner, dict):
        return None
    revenue, commission = partner.get("umsatz"), partner.get("provision")
    if not isinstance(revenue, dict) or not isinstance(commission, dict):
        return None
    if not _amount(revenue.get(EARN_REVENUE)):
        return None
    if not all(commission.get(part) is None or _amount(commission[part])
               for part in EARN_COMMISSION):  # fmt: skip
        return None
    try:
        return _earn_figures(figures(partner, currency, rates))
    except (ValueError, TypeError, AttributeError, LookupError, OverflowError):
        return None  # a value of another form elsewhere in the answer (a channel's energy)


def earn_kept() -> dict[str, Any] | None:
    """The figures last kept (``earn_refresh``), or ``None``: numbers only for the bar,
    ``revenue``, ``commission`` and the currency code (from the player's own config, never the
    server's text — threat model §1b). Reads a file, asks nobody."""
    return _earn_figures(files.read_object(state_dir() / EARN_FILE).get("figures"))


def _earn_due(now: float) -> bool:
    """True once in ``EARN_EVERY_S``, for whichever process asks first: looked up and noted in one
    hold of the state folder, before anything is sent. A time that lies ahead (the clock was set
    back) counts from now: the next question comes a quarter of an hour later, not at once."""
    path = state_dir() / EARN_FILE
    with files.held(path.parent):
        kept = files.read_object(path)
        at = files.finite(kept.get("at"))
        ahead = at is not None and at > now
        if at is not None and not ahead and now - at < EARN_EVERY_S:
            return False
        files.write_json(path, {"at": now, "figures": _earn_figures(kept.get("figures"))})
    return not ahead


def display_currency() -> str:
    """``[display] currency`` of the SDK's ``config.toml`` (``cosmergon_agent.config.CONFIG_PATH``),
    read only and by its form; ``EUR`` without one in that form.

    The SDK's own reader (``config.display_currency``) set the file to mode 0600 on every read,
    and a ``display`` that was no table ended it with ``AttributeError``: the game loop changed a
    file outside Shikigon's folders every quarter of an hour, and such a config kept the figures
    from ever being renewed (cos20 #492, Betreuer-Durchgang 6080b8b, K5). The rule for the code is
    the form of ``_CURRENCY`` (three Latin capitals after ``upper()``, so ``ßßß`` and Greek letters
    are no code; cos20 #492, Betreuer-Durchgang c6f552f, B7)."""
    from cosmergon_agent.config import CONFIG_PATH

    try:
        data = tomllib.loads(Path(CONFIG_PATH).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return "EUR"
    display = data.get("display")
    value = display.get("currency") if isinstance(display, dict) else None
    if isinstance(value, str) and _CURRENCY.fullmatch(value.upper()):  # ``ßßß`` is six letters
        return value.upper()
    return "EUR"


async def earn_refresh(agent: Any) -> None:
    """Ask the world for the partner figures if a quarter of an hour has passed, and keep them
    for the bar (``earn_kept``). Beside the moves, never inside one, within ``EARN_WAIT_S``.
    Quiet on any refusal: what was kept stays. With the server's program off, or an answer
    that is not in its form (``partner_figures``), nothing is kept."""
    try:
        now = time.time()
        if not _earn_due(now):
            return
        import importlib

        # Read at run time: the SDK pinned before 0.32.0 has neither (then nothing is shown).
        earn = importlib.import_module("cosmergon_agent.earn")
        currency = display_currency()
        async with asyncio.timeout(EARN_WAIT_S):
            partner = await agent.partner()
            rates = None if partner is None else await agent.exchange_rates()
        # ``None``: the server's program is off, or its answer is not in its form
        figures = partner_figures(partner, currency, rates, earn.figures)
        path = state_dir() / EARN_FILE
        with files.held(path.parent):
            files.write_json(path, {"at": now, "figures": figures})
    except Exception as exc:  # noqa: BLE001 - figures for the bar; no move depends on them
        print(f"earn figures not available ({type(exc).__name__})", file=sys.stderr)


def write_status(status: dict[str, Any]) -> None:
    """``status.json`` for the bar, never past ``STATUS_BYTES``: the fields above are cut one by
    one, and this is the one place that holds the bound for all of them, also for a field added
    later (cos20 #492 S13). Past it, the bar gets the mood and the last move only."""
    if len(json.dumps(status)) > STATUS_BYTES:
        last = status.get("last")
        if not isinstance(last, dict):
            last = {}
        kept = {"action": str(last.get("action") or "")[:64], "ok": bool(last.get("ok"))}
        status = {"mood": str(status.get("mood") or "")[:32], "cut": True, "last": kept}
    files.write_json(state_dir() / "status.json", status)


def holdings(state: Any) -> dict[str, Any]:
    """Living cells on its fields and what its items are worth, for the journal: what its look
    back sets beside the moves (cos20 #533). Numbers only."""
    counts = [files.finite(getattr(field, "active_cell_count", None))
              for field in getattr(state, "fields", None) or ()]  # fmt: skip
    known = [count for count in counts if count is not None]
    held: dict[str, Any] = {"cells": int(sum(known))} if known else {}
    parts = getattr(getattr(state, "ranking", None), "gesamtenergie_teile", None)
    items = files.finite(parts.get("inventar")) if isinstance(parts, dict) else None
    if items is not None:
        held["items"] = round(items, 1)
    return held


def spend_budget(advice: dict[str, Any], last: dict[str, Any]) -> float:
    """Count what a move the head chose itself lost against its learning budget (cos20 #533);
    returns what it counted, 0 for a move that does not count.

    What the world booked for it (``energy_effect``). A move that went out with ``max_cost``
    (``limit``, cos20 #527 C-a) counts the limit where its answer names no effect: the most the
    world let it cost. Until 0.1.13 only the world's booking counted, and a world that sends none
    left the rest whole all day (cos20 #492, eleventh review, K45).

    Only the move that went out counts, and only if it is the one the head chose: after a
    refusal the rules can play (``fallback``), and a word can stand in its place (``speech``).
    Until 0.1.14 ``own`` of the refused move stayed, and the rules' move was booked as the head's
    loss: a field the rules built after a refused transfer used up the day's budget (cos20 #566,
    F2).

    A move whose answer was lost (``unknown``, ``play``) counts as made: for a limit, not known is
    given. Until 0.1.14 it counted as refused, and the next move had the whole rest again, as
    often as the answers got lost (cos20 #614).

    It counts on the UTC day the head chose it (``advice["day"]``). Until c611ee5 a move chosen
    before midnight and written down after it was counted on neither day (cos20 #492,
    Betreuer-Durchgang c611ee5, B1).

    What ``play`` booked before the move went out (``held``) is set against it in the same step:
    the move's loss stands booked, nothing more (B1 of e859803)."""
    import head

    loss = head_loss(advice, last)
    held = files.finite(last.get("held")) or 0.0
    # On the day the head chose it, also where it went out after midnight or one move later, as
    # the proposal it announced (``speech``, its ``last`` from the memo file; cos20 #492,
    # Betreuer-Durchgang c611ee5, B1).
    day = advice.get("day")
    head.budget_spend(state_dir(), loss - held, day if isinstance(day, str) else None)
    return loss


def head_loss(advice: dict[str, Any], last: dict[str, Any]) -> float:
    """What a move counts against the learning budget (``spend_budget``); 0 for a move that does
    not count."""
    import lessons

    if not (advice.get("head") and (last.get("ok") or last.get("unknown"))):
        return 0.0
    if advice.get("fallback") or last.get("action") != advice.get("choice"):
        return 0.0  # what went out is not the move the head chose
    effect = lessons.own_effect(last) if advice.get("own") else None
    if effect is None:
        return files.finite(advice.get("limit")) or 0.0
    return max(-effect, 0.0)


def chosen_day(decider: Any) -> str | None:
    """The UTC day the decider chose this move on (``decide``, cos20 #492 c611ee5); ``None`` for
    one that names none (the rule tree): today."""
    last = getattr(decider, "last", None)
    day = last.get("day") if isinstance(last, dict) else None
    return day if isinstance(day, str) else None


async def instruct(agent: Any, text: str, table: dict[str, list[str]]) -> dict[str, Any]:
    """A word from you. It tilts the compass; the character stays."""
    preset = preset_for(text, table)
    if preset is None:
        return {"heard": text, "preset": None, "ok": False, "why": "did not understand"}
    from cosmergon_agent.exceptions import RateLimitError, SendRefusedError

    try:
        answer = await agent.set_compass(preset)
    except RateLimitError:  # the world limits how often the compass may change
        # Not a time: the world allows a few changes an hour and says when, but the SDK caps what
        # it says at 30 s (``_MAX_BACKOFF``); "in a minute" was not true (cos20 #621, K27).
        why = ("the compass was changed too often: the world allows a few changes an hour, "
               "try again later")
        note_word({"at": int(time.time()), "instruction": text, "preset": preset, "ok": False})
        return {"heard": text, "preset": preset, "ok": False, "why": why}
    except SendRefusedError:
        # Refused before its first try left (the world's port is not the player's, or its key
        # may not go there): not taken, and no next move shows the compass, since ``with_agent``
        # puts it to sleep with the reason. ``sent: False``; until b964644 it stood as "no
        # answer" (cos20 #492, Betreuer-Durchgang b964644, B1). A retry refused after a try that
        # left is a ``ConnectionError`` (cosmergon-agent >= 0.31.8): "no answer" below, since the
        # world may have taken it (Betreuer-Durchgang 5d315a0, B1).
        note_word({"at": int(time.time()), "instruction": text, "preset": preset, "ok": False,
                 "sent": False})
        raise
    except Exception as exc:
        # Not reached, or no answer: the panel reads the journal, not this process's output, so
        # the word stands there, not taken as far as this process knows; ``with_agent`` answers
        # as before (cos20 #492, Gründer 07.11.2026). ``answered: False``: the world may have
        # taken it before its answer was lost, so the bar says "no answer", not "not taken"
        # (Betreuer-Durchgang 4866b11, B2).
        entry = {"at": int(time.time()), "instruction": text, "preset": preset, "ok": False,
                 "answered": False}
        # A retry refused by the port check (cosmergon-agent >= 0.31.8: a ``ConnectionError``
        # caused by ``SendRefusedError``): while the port is not the player's, the next move is
        # refused too and the Shikigon sleeps, so the bar does not promise a next move that shows
        # the compass (``retry_refused``, a key; Betreuer-Durchgang 15472e8, B2).
        if isinstance(exc.__cause__, SendRefusedError):
            entry["retry_refused"] = True
        note_word(entry)
        raise
    ok = not (isinstance(answer, dict) and answer.get("error"))
    note_word({"at": int(time.time()), "instruction": text, "preset": preset, "ok": ok})
    return {"heard": text, "preset": preset, "ok": ok}


def note_word(entry: dict[str, Any]) -> None:
    """A line of the journal about a word from the player; a journal that cannot be written (the
    state folder is gone after ``forget``) says so on stderr and changes neither the answer nor
    the error of the word (cos20 #492, Betreuer-Durchgang c6f552f, B3)."""
    try:
        journal(entry)
    except OSError as exc:
        print(f"its journal could not be written ({type(exc).__name__})", file=sys.stderr)


def make_agent(cfg: dict[str, Any]) -> Any:
    """The SDK client, bound to this Shikigon's own key (never the shared SDK config)."""
    from cosmergon_agent import CosmergonAgent

    creds = load_credentials()
    if creds is None:
        raise SystemExit("No Shikigon yet. Run: shikigon_brain.py register")
    if key_lost(creds):
        raise SystemExit(KEY_LOST_WHY)
    if why := world_refusal(cfg) or key_refusal(cfg, creds):
        raise SystemExit(why)
    return CosmergonAgent(
        api_key=creds["api_key"],
        agent_id=creds["agent_id"],
        base_url=world_url(cfg),
        send_check=world_send_check,  # asked right before every request, retries included
        peer_check=world_peer_check(cfg),  # and at the socket of every new connection
    )


async def advise(agent: Any, decider: Any) -> dict[str, Any]:
    """Dry run of the advisor: what the rules propose and what the model picks. Plays nothing."""
    state = await agent.refresh_state()
    if state is None:
        return {"ok": False, "why": "no state from the world", "played": False}
    action, params = await decider.decide(state)
    return {"ok": True, "chosen": action, "params": params, "advice": decider.last, "played": False}


CHAT_KEPT = 2  # earlier exchanges the model is given, so a follow-up question makes sense
MOVES_TOLD = 3  # of its last moves, how many the model is told
NOTES = Path(__file__).resolve().parent / "advisor_notes.md"  # what only the plugin knows
# The parts of the server's game info a player asks about (not: products, affiliate, links).
RULE_PARTS = ("actions", "conway_rules", "economy", "tournaments", "player_tiers")
# Per action, what a program needs and a player does not. Left out to keep the text small
# enough for a model with a 4,000-token window. ``forms`` (cos20 #530, on every action) more
# than doubled it; the head reads them on their own (``world_forms``). ``your_effect`` (cos20 #533,
# a sentence on every action) would grow it again and leave no action "other"; the head learns
# what its moves did from each answer's ``energy_effect`` instead.
PROGRAM_ONLY = ("use_case", "requires", "effects", "forms", "your_effect")
# The rules in a prompt, at most: cosmergon.com's came to 6,191 characters (23.10.2026), and a
# configured world could send up to 8 MiB into every question (cos20 #492, fourth review, K35).
# Twice today's, so the 4,000-token window above still holds them; a cut ends in "…".
RULES_CHARS = 12_000


def chat_path() -> Path:
    return state_dir() / "chat.jsonl"


def chat_tail(count: int) -> list[dict[str, Any]]:
    """The last answered exchanges of the talk with the advisor."""
    # An exchange is under 1 KiB on the device; read generously, the talk is short.
    turns = files.tail(chat_path(), 4 * count, line_bytes=2048)
    return [turn for turn in turns if turn.get("ok")][-count:]


def world_info(cfg: dict[str, Any], get: Callable[..., Any]) -> dict[str, Any]:
    """The world's ``GET /api/v1/game/info`` (public, no key) as an object; ``{}`` if it is
    unreachable, refused, or answers in another form. The one reader of it: ``world_rules`` and
    ``world_forms`` read it by its form from here (cos20 #492, seventh review, finding 2)."""
    import advisor
    import connections

    connections.remember_world(None)  # what was read before is not what the world says now
    if world_refusal(cfg):
        return {}
    url = connections.endpoint(world_url(cfg), "/api/v1/game/info")
    try:
        resp = get(url, timeout=15)
        resp.raise_for_status()
        info = resp.json()
    except advisor.call_errors():  # the talk goes on with what the plugin knows itself
        return {}
    info = info if isinstance(info, dict) else {}
    # the versions it names count for the agent's version check too (``read_versions``, #1012)
    connections.remember_world(info)
    return info


def world_rules(cfg: dict[str, Any], get: Callable[..., Any]) -> str:
    """The rules as the server itself states them; empty if unreachable. Each action is taken
    only as an object: until 0.1.13 an ``actions`` that was a list or a word ended ``ask`` with a
    traceback. The quote marks are taken out (``advisor.unmarked``) for both readers, ``ask``
    and the head's look back (``review/world.txt``): until 0.1.14 they stood there as the world
    wrote them (cos20 #492, betreuer pass 0f44aeb, B2)."""
    import advisor

    info = world_info(cfg, get)
    if not info:
        return ""
    rules = {part: info[part] for part in RULE_PARTS if part in info}
    given = rules.get("actions")
    actions = {
        str(name): {key: value for key, value in body.items() if key not in PROGRAM_ONLY}
        for name, body in (given.items() if isinstance(given, dict) else ())
        if isinstance(body, dict)
    }
    rules["actions"] = {name: body for name, body in actions.items() if body}
    rules["other_actions"] = sorted(name for name, body in actions.items() if not body)
    return advisor.unmarked(advisor.cut(json.dumps(rules), RULES_CHARS))


def world_forms(cfg: dict[str, Any], get: Callable[..., Any]) -> dict[str, Any]:
    """The form of each move as the server states it (cos20 #530); empty if the world is
    unreachable or publishes none."""
    import head

    return head.forms_of(world_info(cfg, get))


def world_numbers(cfg: dict[str, Any], get: Callable[..., Any]) -> list[str]:
    """How the world counts, in lines of ours (cos20 #533); empty if it is unreachable."""
    import head

    return head.world_lines(world_info(cfg, get))


def recent_moves(count: int) -> list[str]:
    """Its last moves from the journal, in words, as a model may read them
    (``advisor.move_for_model``: the world's reason quoted, no names of other agents)."""
    import advisor
    from words import move_words

    lines = files.tail(state_dir() / "journal.jsonl", 10 * count)  # words, missions between
    moves = [advisor.move_for_model(line) for line in lines if "action" in line][-count:]
    return [
        move_words(move)
        if move["ok"]
        else f"{move_words(move)} (refused: {move.get('why', '')})"
        for move in moves
    ]


async def right_now(state: Any) -> str:
    """This Shikigon at this moment, for the advisor: its facts, its next and its last moves."""
    import advisor

    lines = [advisor.facts(state)]
    if state is not None:
        import contracts
        from cosmergon_decider_tree import TreeDecider
        from words import move_words

        options = await advisor.proposals(contracts.Careful(TreeDecider()), state)
        said = [move_words({"action": a, "kind": mission_kind(a, p)}) for a, p in options]
        lines.append("Its rules would play next: " + " or ".join(said))
    done = recent_moves(MOVES_TOLD)
    if done:
        lines.append("Its last moves: " + ", ".join(done))
    return "\n".join(lines)


async def ask(
    agent: Any, cfg: dict[str, Any], question: str, rules: str | None = None, send: Any = None
) -> dict[str, Any]:
    """A question from you to the advisor. Asked and answered on your machine, kept in a file.

    ``rules`` ``None``: read here, inside the boundary of ``with_agent`` (until 0.1.13 the command
    read them before it, and an odd answer of the world ended it with a traceback)."""
    import advisor
    import connections

    if rules is None:
        rules = await asyncio.to_thread(world_rules, cfg, connections.bounded_get)
    state = await agent.refresh_state()
    context = "Notes:\n" + NOTES.read_text(encoding="utf-8")
    if rules:
        context += "\nRules of the world, as its server states them:\n"
        context += advisor.quoted(rules, RULES_CHARS) + "\n"
    context += "\nThis Shikigon right now:\n" + await right_now(state)
    import lessons

    learned = lessons.latest_text(state_dir())
    if learned:
        context += "\nWhat it learned from its own last moves:\n" + learned
    conf = advisor_settings(cfg)
    turn = await advisor.answer(
        conf, state_dir(), question, context, chat_tail(CHAT_KEPT), send
    )
    # Every exchange is kept, the talk is the player's (cos20 #468); the answer as long as the bar
    # shows it: until 0.1.14 a model's answer went in uncut and the terminal read it whole
    # (cos20 #492, twelfth review, B5), and the question too (thirteenth review, Kür 4).
    turn["q"] = str(turn.get("q", ""))[:QUESTION_CHARS]
    turn["a"] = advisor.cut(turn.get("a", ""), ANSWER_CHARS)
    files.append(chat_path(), turn)
    show_talk()
    return turn


class UnknownDecider(Exception):
    """The config names a decider that is not installed."""


def decider_name(cfg: dict[str, Any], conf: dict[str, Any]) -> str:
    """Which decider plays. The panel's line "advise on moves" goes over the config file for
    the built-in ones; its last step lets the player's agent take over (``head``, cos20 #527).
    A decider someone installed is theirs to keep."""
    named = str(cfg.get("brain", {}).get("decider") or "tree")
    advise = conf.get("advise")
    if advise is None or named not in BUILT_IN:
        return named
    if advise == "head":
        return "head"
    return "tree" if advise == "off" else "advised"


BUILT_IN = ("tree", "advised", "head")


def advisor_settings(cfg: dict[str, Any]) -> dict[str, Any]:
    """``advisor.settings`` as every caller in the brain reads them: the one place the day's
    limit is set. While the head has taken over, its limit (``head_max_per_day``, the player's
    to set, cos20 #527 D4) is the one limit, for every call on the one counter: a move, a look
    back, a question, a word, the dry run. Until 0.1.14 two callers set it by hand, and a question
    and the dry run were cut at ``max_per_day`` while the panel showed no limit (cos20 #566, F4)."""
    import advisor

    conf = advisor.settings(cfg, state_dir())
    if decider_name(cfg, conf) == "head":
        conf = {**conf, "max_per_day": conf.get("head_max_per_day", 0)}
    return conf


def advisor_now(cfg: dict[str, Any]) -> dict[str, Any]:
    """Who answers and how often it advises, for the panel."""
    import advisor

    conf = advisor_settings(cfg)
    name = decider_name(cfg, conf)
    advise: int | str = advisor.every(conf) if name == "advised" else 0
    if name == "head":  # the head plays every move
        advise = "head"
    return {
        "picked": advisor.configured(conf),
        "label": advisor.who(conf) if advisor.configured(conf) else "",
        "via": str(conf.get("via") or "http"),
        "advise": advise,
        "calls": advisor.calls_today(state_dir()),
        "limit": int(conf.get("max_per_day", 0) or 0),
    }


WORDS_ON_STDIN = ("words come on stdin or when it asks, never as arguments: arguments are "
                  "readable by every local user")
ADDRESS_ON_STDIN = ("an address comes through the panel or on stdin, never as an argument: it can "
                    "carry a name and a password, and arguments are readable by every local user")


def advisor_command(cfg: dict[str, Any], what: str, rest: list[str]) -> dict[str, Any]:
    """What the panel's "WHO ANSWERS?" needs: look, try, take, switch, drop."""
    if what in ("models", "try") and rest and not rest[0].startswith("agent:"):
        return {"ok": False, "why": ADDRESS_ON_STDIN}  # see the comment on stdin below
    import advisor
    import connections

    home = state_dir()
    conf = advisor_settings(cfg)
    # The bar sends an address, a model and a key on stdin as one JSON line: an address can
    # carry a name and a password, and arguments stand in every local user's process list
    # (cos20 #492 F3). Arguments still work at a terminal for an agent (``agent:pi``), never for
    # an address: it can carry a name and a password (0.1.4, H1/H6).
    given = json_on_stdin() if what in ("models", "try", "key") and not rest else {}
    if what == "list":
                return {"now": advisor_now(cfg), "found": connections.found(
            conf, connections.bounded_get, info=lambda: world_info(cfg, connections.bounded_get))}
    where = str(given.get("where") or (rest[0] if rest else ""))
    if what == "models" and where:
        if where.startswith("agent:"):
            return connections.agent_listing(
                where[6:], info=lambda: world_info(cfg, connections.bounded_get))
        key = connections.secret_for(home, conf, where)  # "" for a ? or # (models_at says why)
        return connections.models_at(where, connections.bounded_get, key)
    if what == "key":  # never as an argument, so it never stands in a process list
        if not given.get("key") or not given.get("where"):
            return {"ok": False, "why": "a key comes on stdin with the address it is for"}
        if not connections.base(str(given["where"])):
            return {"ok": False, "why": connections.ADDRESS_REFUSED}
        with files.held(home):  # as every other writer of the advisor's files (b964644, B2)
            connections.keep_key(home, str(given["key"]), str(given["where"]))
        return {"ok": True}
    connection = str(given.get("connection") or (rest[0] if rest else ""))
    if what == "try" and connection:
        model = str(given.get("model") or (rest[1] if len(rest) > 1 else ""))
        if connection.startswith("http:") and connections.has_query(connection):
            return {"ok": False, "why": connections.ADDRESS_REFUSED}
        choice = pick(connection, model)
        if choice is None:
            return {"ok": False, "why": "unknown connection, or no model named"}
        tried = {**conf, **choice}
        # read only if the agent's version is not in its own list (``untried``)
        connections.remember_world(lambda: world_info(cfg, connections.bounded_get))
        patient = advisor.sender(tried, home, patience=advisor.ANSWER_PATIENCE)
        result: dict[str, Any] = connections.run_loop(connections.probe(patient))
        if result["ok"]:
            # a new connection replaces the old one whole; how often it advises stays
            change_choice(home, lambda before: {
                **{k: before[k] for k in ("advise", "every") if k in before}, **choice})
            result["label"] = advisor.who(tried)
        return result
    if what == "advise" and rest:
        if rest[0] not in ("off", "head") and not rest[0].isdecimal():
            return {"ok": False, "why": "advise off, a number of moves, or head"}
        often: int | str = rest[0] if rest[0] in ("off", "head") else max(1, int(rest[0]))
        change_choice(home, lambda before: {
            **{key: value for key, value in before.items() if key != "every"}, "advise": often,
            **({} if often in ("off", "head") else {"every": often})})
        return {"ok": True, "now": advisor_now(cfg)}
    if what == "forget":
        # In the hold of ``change_choice``: until b964644 a ``try`` or ``advise`` that had read
        # the choice before this wrote it back after, and the forgotten model was asked again
        # (cos20 #492, Betreuer-Durchgang b964644, B2).
        with files.held(home):
            for name in (connections.CHOICE_FILE, connections.KEY_FILE):
                (home / name).unlink(missing_ok=True)
        return {"ok": True, "now": advisor_now(cfg)}
    usage = ("advisor list | models agent:NAME | key | try agent:NAME [MODEL] | advise off|N|head"
             " | forget — an address goes through the panel or on stdin")
    return {"ok": False, "why": usage}


def change_choice(home: Path, change: Callable[[dict[str, Any]], dict[str, Any]]) -> None:
    """Read, change and write the advisor's choice in one hold: the panel's "try" and "advise" run
    as processes of their own and may meet (cos20 #492, Betreuer-Durchgang 4866b11, V1)."""
    import connections

    with files.held(home):
        connections.choose(home, change(connections.chosen(home)))


def pick(connection: str, model: str) -> dict[str, Any] | None:
    """A row of the list as the settings it stands for: ``agent:codex`` or ``http:<address>``."""
    import connections

    kind, _, rest = connection.partition(":")
    if kind == "agent" and connections.AGENTS.get(rest, {}).get("proven"):
        return {"via": "agent", "agent": rest, "agent_model": model}
    if kind == "http" and rest and model and not connections.has_query(rest):
        return {"via": "http", "base_url": rest, "model": model}
    return None


def make_decider(cfg: dict[str, Any], advised: bool = False) -> Any:
    """The decider named in ``[brain] decider``: ``tree``, ``advised``, ``head``, or an
    installed one.

    Other deciders register under the SDK's entry-point group ``cosmergon.deciders``.
    ``advised=True`` builds the advisor whatever the config names (for the dry run).
    The built-in ones also talk once an advisor is set up (``speech.py``, cos20 #526);
    a decider someone installed is theirs and is not wrapped.
    """
    import advisor
    import speech

    conf = advisor_settings(cfg)
    name = "advised" if advised else decider_name(cfg, conf)

    def held(decider: Any) -> Any:  # each keeps its own wait: the head's is longer
        decider.send = while_chosen(cfg, conf, decider.send)
        return decider

    if name in BUILT_IN:
        import contracts
        from cosmergon_decider_tree import TreeDecider

        # the rules say no to a contract that would cost it (contracts.py, cos20 #492)
        inner: Any = contracts.Careful(TreeDecider())
        if name == "advised":
            inner = held(advisor.AdvisedDecider(inner, conf, state_dir(), dry=advised))
        elif name == "head":  # the player's agent chooses every move (cos20 #527)
            import connections
            import head

            def forms() -> Any:
                return asyncio.to_thread(world_forms, cfg, connections.bounded_get)

            def numbers() -> Any:
                return asyncio.to_thread(world_numbers, cfg, connections.bounded_get)

            inner = held(head.HeadDecider(inner, conf, state_dir(), forms=forms, world=numbers))
        if advised or not speech.wanted(conf):  # a dry run plays and says nothing
            return inner
        key = (load_credentials() or {}).get("api_key", "")
        return held(speech.TalkingDecider(inner, conf, state_dir(), key))
    from importlib.metadata import entry_points

    installed = {point.name: point for point in entry_points(group="cosmergon.deciders")}
    if name not in installed:
        known = ", ".join(sorted({*BUILT_IN, *installed}))
        raise UnknownDecider(f"unknown decider '{name}': known are {known}")
    return installed[name].load()()


LEDGER_EVENTS, LEDGER_BOOKINGS = 72, 500  # rows of the world: a day of hours, hours of loot


async def read_bookings(agent: Any) -> tuple[Any, Any]:
    """The world's rows of what it booked on its energy, for its look back (cos20 #533);
    ``(None, None)`` with an SDK that cannot read them. The SDK's own calls say ``None`` when the
    world does not answer.

    The rows are asked for by number and held to it: a world that sends more rows than asked made
    each look back walk all of them and write a ``review/ledger.txt`` of megabytes. Only lists
    count, each cut to its number; anything else is ``None`` (cos20 #492, Betreuer-Durchgang
    c6f552f, B8)."""
    events = getattr(agent, "get_energy_events", None)
    bookings = getattr(agent, "get_energy_transactions", None)
    if events is None or bookings is None:
        return None, None
    rows = (await events(tier="hourly", limit=LEDGER_EVENTS),
            await bookings(limit=LEDGER_BOOKINGS))  # fmt: skip
    return (rows[0][:LEDGER_EVENTS] if isinstance(rows[0], list) else None,
            rows[1][:LEDGER_BOOKINGS] if isinstance(rows[1], list) else None)


def while_chosen(
    cfg: dict[str, Any], conf: dict[str, Any], send: Callable[..., Awaitable[str]]
) -> Callable[[list[dict[str, str]], int], Awaitable[str]]:
    """``send``, as long as ``conf`` names the model the player has picked.

    A look back takes minutes and many rounds, a move up to four rounds and a word, and the player
    can forget a model or pick another meanwhile: "that one, and only that one" holds there too,
    checked before every round (cos20 #492, betreuer pass 3eccea1, B2, and d2f8fbc, B1). The
    round fails as any failed call does: in a move the rules play, a look back ends. It sends
    nothing of its own: who awaits the call counts it."""
    import connections

    answers = connections.who_answers(conf)

    def chosen(messages: list[dict[str, str]], tokens: int) -> Awaitable[str]:
        if connections.who_answers(advisor_settings(cfg)) != answers:
            raise connections.AgentError("the model was changed")
        return send(messages, tokens)

    return chosen


async def learn(cfg: dict[str, Any], state: Any, force: bool = False,
                send: Any = None, agent: Any = None) -> dict[str, Any] | None:
    """A lesson from its last moves if one is due (``force``: now), written to the journal."""
    import advisor
    import lessons

    home = state_dir()
    conf = advisor_settings(cfg)
    if not advisor.configured(conf):
        return None
    send = while_chosen(cfg, conf, send or advisor.sender(conf, home,
                                                          patience=advisor.ANSWER_PATIENCE))
    head = decider_name(cfg, conf) == "head"
    world, secret = "", ""
    reader: Callable[[Path], Any] | None = None
    if head:  # it has taken over: it looks back often and reads (cos20 #527)
        import connections
        import reading

        secret = (load_credentials() or {}).get("api_key", "")
        world = await asyncio.to_thread(world_rules, cfg, connections.bounded_get)
        # it reads through the brain, never with a tool of its own (cos20 #492, K28)
        reader = functools.partial(reading.mediated, send)
    bookings = await read_bookings(agent) if head else (None, None)
    try:
        entry = await lessons.learn(home, conf, advisor.facts(state), send, force=force,
                                    head=head, world=world, reader=reader, secret=secret,
                                    ledger="\n".join(lessons.ledger_lines(*bookings)),
                                    bookings=bookings)  # fmt: skip
        if entry is not None:
            journal(entry)
    except OSError as exc:
        # The state folder is gone (``forget`` ran while the model was asked): no writer makes it
        # anew, so the lesson is not kept; the game loop ends on its own (cos20 #492,
        # Betreuer-Durchgang c6f552f, B1). It says so on stderr and in the answer.
        print(f"the lesson could not be kept ({type(exc).__name__})", file=sys.stderr)
        return {"ok": False, "why": f"the lesson could not be kept ({type(exc).__name__})"}
    return entry


NOTHING_TO_LEARN = ("nothing to learn from yet: it needs an advisor (ask in the panel) and "
                    "thirty moves since its last lesson")


async def learn_now(cfg: dict[str, Any], agent: Any) -> dict[str, Any]:
    """``learn``: a lesson now, without waiting for the hundredth move."""
    state = await agent.refresh_state()
    done = await learn(cfg, state, force=True, agent=agent)
    return done or {"ok": False, "why": NOTHING_TO_LEARN}


def learning_next(cfg: dict[str, Any], state: Any, learning: Any, agent: Any = None) -> Any:
    """The lesson running beside the moves: the one still at work, a new one when due, or
    ``None``. A lesson that broke says so on stderr (the bar shows it) and is let go."""
    import lessons

    if learning is not None and not learning.done():
        return learning
    if learning is not None and not learning.cancelled() and learning.exception() is not None:
        print(f"learning failed: {learning.exception()!r}"[:200], file=sys.stderr)
    every = lessons.LEARN_EVERY
    conf = advisor_settings(cfg)
    if decider_name(cfg, conf) == "head":  # it has taken over: it looks back often (#527)
        every = lessons.review_every(conf)
    if lessons.due(lessons.journal_tail(state_dir()), every):
        return asyncio.create_task(learn(cfg, state, agent=agent))
    return None


NOT_PLAYED = "this move could not be played"
NOT_WRITTEN = "this move was played, but could not be written down"
NOT_PLAYED_COUNT = {"since_start": 0}  # how many, in the sentence of each (status.json, the bar)


async def guarded_tick(
    agent: Any, decider: Any, done_in: int | None = None, refusals: Refusals | None = None,
    until_gone: bool = False,
) -> dict[str, Any]:
    """``tick`` behind the boundary of every move: whatever one move raises ends that move,
    never the brain (cos20 #492, sixth review, finding 3).

    The state, the choice and the move read the world's answer through the SDK and the rule tree;
    until 0.1.13 an answer of the wrong form there (a word for a number, a list for an object, no
    JSON at all) ended the brain, and the bar started it again only to see it end on the next
    move. Now the Shikigon sleeps for that move, says why in one line, and tries again on the
    next tick. Each such move is counted, in its own sentence: how often it happened since the
    brain started stands in ``status.json`` and in the bar. A key that ended and a port that
    changed hands pass on: ``with_agent`` puts it to sleep with their own words."""
    from cosmergon_agent.exceptions import AuthenticationError, SendRefusedError

    try:
        return await tick(agent, decider, done_in, refusals, until_gone)
    except (AuthenticationError, SendRefusedError):
        raise
    except Exception as exc:  # noqa: BLE001 - the boundary of a move
        NOT_PLAYED_COUNT["since_start"] += 1
        count = NOT_PLAYED_COUNT["since_start"]
        why = f"{NOT_PLAYED} ({type(exc).__name__}; {count} since the brain started)"
        print(why, file=sys.stderr)
        return fall_asleep(WORLD_SILENT, why)


def decider_for_now(
    cfg: dict[str, Any], decider: Any, chosen: dict[str, Any]
) -> tuple[Any, dict[str, Any]]:
    """A decider built from what the player picked: "that one, and only that one".

    ``advisor forget`` and ``advisor try`` change the file while the brain runs. Its decider held
    what it read at its start, and went on sending every move to the old address (cos20 #628, F2).
    The next move is played by a new one; the move under way stops asking (``while_chosen``).
    A decider someone installed is theirs: it stays, and what it asks is its own.
    """
    now = advisor_settings(cfg)
    if now == chosen:
        return decider, chosen
    return (make_decider(cfg) if decider_name(cfg, now) in BUILT_IN else decider), now


async def run(cfg: dict[str, Any], agent: Any, decider: Any) -> None:
    """A move, a pause, a move: the pause follows the world's tick, not only the clock.

    A lesson runs beside the moves, never in their way: through an agent it can take minutes.
    """
    interval = max(30.0, float(cfg.get("brain", {}).get("interval_s", 60)))
    show_journal()  # what the bar shows exists from the start, also after an update
    show_talk()
    done_in: int | None = None
    learning: Any = None
    refusals = Refusals(refusals_path())
    chosen = advisor_settings(cfg)
    waiting = False  # for another move: said once, not every few seconds
    lived = not gone()  # its key file: once it goes (``forget``), nothing more is played (K2)
    while True:
        if lived and gone():  # ``forget`` removed it: nothing more is played or written
            return
        if why := world_refusal(cfg):  # the world's port can change hands while it runs (H9)
            fall_asleep(CONFIG, why)
            return
        decider, chosen = decider_for_now(cfg, decider, chosen)
        last = await guarded_tick(agent, decider, done_in, refusals, lived)
        if last.get("gone") or (lived and gone()):  # also while ``forget`` held the move's lock
            return
        if last.get("skipped"):  # the world's tick is late, or a move by hand is under way
            if last["skipped"] == ANOTHER_MOVE and not waiting:
                note_another_move()
            waiting = last["skipped"] == ANOTHER_MOVE
            await asyncio.sleep(LATE_TICK_S)
            continue
        waiting = False
        await earn_refresh(agent)  # after the move, outside its lock (cos20 #757)
        state = getattr(agent, "state", None)
        done_in = getattr(state, "tick", None)
        learning = learning_next(cfg, state, learning, agent)
        await asyncio.sleep(pause(interval, state))


async def with_agent(
    cfg: dict[str, Any], work: Callable[[Any], Awaitable[Any]], *, once: bool = True
) -> Any:
    """Open the SDK connection around one piece of work.

    An expired key is not a crash: the Shikigon falls asleep and says why. Its world
    keeps it as a vagant that follows your last briefing (server side). A single command
    (``once``: tick, advise, ask, instruct, learn) answers anything else that went wrong as JSON
    in one sentence, not with a traceback (cos20 #492, sixth review, finding 3). The run loop
    (``once=False``) has its own boundary around each move (``guarded_tick``); what fails outside
    a move ends it with an exit code, so the bar starts it again.
    """
    # The account's lock, shared, for the whole of the work: ``register`` and ``forget`` take it
    # exclusive and refuse while anything works for the agent that lives here (found at 13ad9fc).
    # No state folder: nothing to protect, as before.
    with contextlib.ExitStack() as held:
        try:
            free = held.enter_context(files.account(state_dir(), exclusive=False))
        except files.StateGone:  # entered, not wrapped: the work's own errors pass untouched
            free = True
        if not free:
            return {"action": "none", "ok": False, "why": AT_WORK_NOW}
        return await _with_agent(cfg, work, once)


AT_WORK_NOW = "a new Shikigon or a removal is under way: try again in a minute"


async def _with_agent(
    cfg: dict[str, Any], work: Callable[[Any], Awaitable[Any]], once: bool
) -> Any:
    """``with_agent`` under the account's lock."""
    from cosmergon_agent.exceptions import AuthenticationError, SendRefusedError

    creds = load_credentials()
    if key_lost(creds):
        return fall_asleep(KEY_LOST, KEY_LOST_WHY)
    if why := world_refusal(cfg) or (key_refusal(cfg, creds) if creds else ""):
        return fall_asleep(CONFIG, why)
    agent = make_agent(cfg)
    try:
        async with agent:
            return await work(agent)
    except AuthenticationError:
        return fall_asleep(KEY_ENDED, "key expired: register a new Shikigon")
    except SendRefusedError as exc:  # the world's port changed hands at the moment of sending
        return fall_asleep(CONFIG, exc.message)
    except Exception as exc:  # one command says why in one sentence
        if not once:
            raise
        return {"ok": False, "why": f"it could not finish this ({type(exc).__name__})"}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shikigon_brain")
    sub = parser.add_subparsers(dest="command", required=True)
    reg = sub.add_parser("register")
    reg.add_argument("--new", action="store_true", help="replace the Shikigon that lives here")
    for name in ("tick", "run", "status", "advise", "learn"):
        sub.add_parser(name)
    term = sub.add_parser("terminal", help="may the terminal client open for this Shikigon?")
    term.add_argument("--key", metavar="AGENT_ID", help="print the key of this agent, if it lives")
    gone = sub.add_parser("forget")
    gone.add_argument("--yes", action="store_true", help="yes, delete it on the server and here")
    for name in ("instruct", "ask"):
        # Words come in on stdin, or when it asks at a terminal: arguments stand in
        # /proc/<pid>/cmdline for every local user (#11550). They are taken only to refuse them.
        sub.add_parser(name).add_argument("text", nargs="*")
    who = sub.add_parser("advisor", help="who answers: list, try and take a connection")
    who.add_argument("what", nargs="?", default="list")
    who.add_argument("rest", nargs="*")
    sub.add_parser("sign-in", help="start an agent's own program to sign in there").add_argument(
        "agent")
    return parser


# The umask the brain was started with; ``__main__`` sets its own to 077 (K2) and keeps this one
# for the program ``sign_in`` hands the terminal to.
INHERITED_UMASK = 0o022


def start_program(path: str, argv: list[str]) -> None:
    """Become the program at ``path`` in ``/`` (``sign_in``), with the umask the brain was
    started with."""
    import connections

    folder = connections.neutral_folder()
    os.umask(INHERITED_UMASK)
    os.chdir(folder)
    os.execv(path, argv)


def sign_in(agent: str, start: Callable[[str, list[str]], Any] = start_program) -> str:
    """Start ``agent``'s own program in this terminal, where the player signs in (pi: ``/login``);
    the bar opens the terminal for it. On success it does not return. Otherwise it says why:
    Omarchy's stub stands in the program's place (starting it would install it), or the program
    is not there. The path checked is the path started (``connections.sign_in_argv``). The
    program gets this process's environment and the umask the brain was started with, not
    the brain's own 077: the player may go on working in it.

    It starts in ``/``, as every program Shikigon starts (``connections.neutral_folder``): pi
    reads ``AGENTS.md`` and ``CLAUDE.md`` from its working folder and every folder above it,
    with tools and without asking. Until 0.1.14 it started in the folder the brain was started
    from, and a file someone else wrote there reached its system prompt (cos20 #492,
    Betreuer-Durchgang 0563e7c, B1)."""
    import connections

    try:
        argv = connections.sign_in_argv(agent)
    except connections.Placeholder:
        return connections.placeholder_why(agent) or "Omarchy's placeholder stands in its place"
    except FileNotFoundError:
        return f"{CONTROL.sub('', agent)[:WORD_CHARS]} cannot be signed in to from here"
    try:
        start(argv[0], argv)
    except PermissionError as exc:  # ``/`` is not the system's alone: nothing is started
        return str(exc)
    return ""


def _sign_in(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    """``sign-in``: what ``sign_in`` says, readable before the terminal closes."""
    print(sign_in(args.agent))
    if sys.stdin is not None and sys.stdin.isatty():
        with contextlib.suppress(EOFError):
            input("Press Enter to close this window.")
    return 1


def _local(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    """What needs no Shikigon of its own: the advisor, the terminal's world, the snapshot."""
    if args.command == "terminal":
        creds = load_credentials() or {}  # one reading: the release and the key come from it
        why = terminal_refusal(cfg, creds)
        if why:
            print(why)
            return 1
        if args.key is None:
            print(creds["agent_id"])  # whom the terminal was released for
            return 0
        # The key for descriptor 3, only if this very reading names the agent released before: a
        # ``register --new`` in between gives the dashboard no key of another one (marketplace
        # review of a3b54d3). The agent's id is the argument, never the key (``/proc``).
        if creds["agent_id"] != args.key:
            return 1
        print(creds["api_key"])
        return 0
    if args.command == "advisor":
        try:
            result = advisor_command(cfg, args.what, args.rest)
        except OSError as exc:  # its folder is gone (``forget``) or locked: nothing was kept
            result = {"ok": False, "why": f"nothing was kept ({type(exc).__name__}): "
                                          "its state folder is gone or locked"}
        print(json.dumps(result))
        return 0 if result.get("ok", True) else 1
    print(json.dumps(files.read_object(state_dir() / "status.json") or {"mood": ASLEEP}))
    return 0


def _account(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    """Its life on the server: register, a lesson now, forget."""
    import connections

    if args.command == "register":
        print(json.dumps(register(cfg, connections.bounded_post, replace=args.new)))
        return 0
    if args.command == "learn":
        print(json.dumps(connections.run_loop(with_agent(cfg, lambda a: learn_now(cfg, a)))))
        return 0
    if not args.yes:
        why = "this deletes your Shikigon on the server and its files here: add --yes"
        print(json.dumps({"ok": False, "why": why}))
        return 1
    result = forget(cfg, connections.bounded_delete)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


def _moves(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    """A move (tick), the loop (run), or a dry run with the advisor (advise)."""
    import connections

    try:
        decider = make_decider(cfg, advised=args.command == "advise")
    except UnknownDecider as exc:
        # A config it cannot follow is not a crash: it sleeps and says which names it knows.
        print(json.dumps(fall_asleep(CONFIG, str(exc))))
        return CONFIG_EXIT
    if args.command == "run":
        ASLEEP_FOR["reason"] = ""
        ended = connections.run_loop(with_agent(cfg, lambda a: run(cfg, a, decider), once=False))
        if isinstance(ended, dict) and ended.get("why") == AT_WORK_NOW:
            # A new Shikigon or a removal holds the account: not 0, the bar wakes it again.
            return CONFIG_EXIT
        # A config it cannot follow ends with its code, as an unknown decider above does: the bar
        # wakes it again after a while (Service.qml, restartLater), and a config set right or a
        # port that is yours again is followed; nothing goes out before ``with_agent`` checked
        # both. Until
        # 0.1.14 it ended with 0 and slept until the shell started again (cos20 #621, K17). A key
        # that ended or is lost wants a new one, not a restart: 0.
        return CONFIG_EXIT if ASLEEP_FOR["reason"] == CONFIG else 0
    async def work(agent: Any) -> dict[str, Any]:
        if args.command == "tick":  # the pauses of the running brain hold here too
            return await guarded_tick(agent, decider, None, Refusals(refusals_path()))
        return await advise(agent, decider)

    print(json.dumps(connections.run_loop(with_agent(cfg, work))))
    return 0


def keep_unasked(question: str, said: Any) -> None:
    """A question that never reached ``ask`` still stands in the talk, with why. The bar shows
    only the talk: it waited for an answer and then showed nothing (cos20 #628, F7). A state
    folder that ``forget`` removed meanwhile stays removed: one sentence on stderr instead (cos20
    #492, Betreuer-Durchgang c6f552f, B3)."""
    import advisor

    if isinstance(said, dict) and "q" not in said:
        why = advisor.cut(str(said.get("why") or "it could not finish this"), 220)
        try:
            files.append(chat_path(), {"at": int(time.time()), "q": question[:QUESTION_CHARS],
                                       "a": "", "ok": False, "why": why})  # fmt: skip
            show_talk()
        except OSError as exc:  # the state folder is gone (``forget``): nothing makes it anew
            print(f"the question could not be kept in the talk ({type(exc).__name__})",
                  file=sys.stderr)


def _words(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    """A word from the player: a question for the advisor (ask) or for the compass (instruct)."""
    if args.text:
        print(json.dumps({"ok": False, "why": WORDS_ON_STDIN}))
        return 1
    text = said_on_stdin("Your question" if args.command == "ask" else "Your words")
    if not text:
        print(json.dumps({"ok": False, "why": f"nothing to {args.command}: no words on stdin"}))
        return 1
    import connections

    table = cfg.get("instructions", {})
    work = (lambda a: ask(a, cfg, text)) if args.command == "ask" else (
        lambda a: instruct(a, text, table))
    said = connections.run_loop(with_agent(cfg, work))
    if args.command == "ask":
        keep_unasked(text, said)
    print(json.dumps(said))
    return 0


COMMANDS: dict[str, Callable[[argparse.Namespace, dict[str, Any]], int]] = {
    **dict.fromkeys(("advisor", "status", "terminal"), _local),
    **dict.fromkeys(("register", "learn", "forget"), _account),
    **dict.fromkeys(("tick", "run", "advise"), _moves),
    **dict.fromkeys(("ask", "instruct"), _words),
    "sign-in": _sign_in,
}


# What a terminal reads as a command: C0 (ESC among them), DEL and the 8-bit C1 (CSI, OSC).
# For the name of an agent in ``sign_in``; stderr goes by ``printable_only`` (``CutLines``).
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")


class CutLines:
    """stderr as the bar reads it: each line at most ``limit`` characters (H5, §1b). The bar's
    ``SplitParser`` keeps a whole line before it cuts it, so a line from a traceback or a
    server's message is cut here, before it can reach the shared shell.

    Printable characters only (``printable_only``, K37, K47): a world's sentence on a refused
    registration goes on stderr, and the wake script and ``register`` by hand show it in a
    terminal and in the panel. Until the Betreuer-Durchgang ab1a021 (B1) only C0, DEL and C1
    went, and a direction mark in that sentence turned the text around it."""

    def __init__(self, stream: Any, limit: int = 200) -> None:
        self.stream, self.limit, self.used = stream, limit, 0

    def write(self, text: str) -> int:
        for index, part in enumerate(text.split("\n")):
            if index:
                self.stream.write("\n")
                self.used = 0
            kept = printable_only(part)[: max(0, self.limit - self.used)]
            self.stream.write(kept)
            self.used += len(kept)
        return len(text)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.stream, name)


def end_with_its_agents() -> None:
    """The agents the brain started end with it (K14, cos20 #492): when the bar stops it
    (SIGTERM, on every change of "advise on moves"), when its terminal closes (SIGHUP) or on
    Ctrl+C. An agent runs in a session of its own (``connections.run_in_group``); until 0.1.13 it
    went on to its own end then, outside every limit."""
    import connections

    def end(signum: int, _frame: Any) -> None:
        connections.end_groups()
        raise SystemExit(128 + signum)

    for signum in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(signum, end)


def config_kind(value: Any) -> str:
    """What a value of the config is, in the words of its sentence."""
    if isinstance(value, dict):
        return "a section"
    if isinstance(value, bool):
        return "yes or no"
    if isinstance(value, int | float):  # a whole number too large for a float is no number
        return "a number" if files.finite(value) is not None else "no number"
    if isinstance(value, list):
        return "a list"
    return "text" if isinstance(value, str) else "something else"


def config_refusal(cfg: dict[str, Any], shipped: dict[str, Any] | None = None, at: str = "") -> str:
    """Why the config cannot be followed, or ``""``: a value of another kind than the shipped one.

    The shipped file says what is a section, a number, a word, a list or a yes or no, so this
    cannot lag behind it. A value of another kind used to end whichever line read it first, some
    only on a later move, and the bar started the brain again every 30 s without a sentence (cos20
    #628, F9; beyond sections and numbers #492, betreuer pass 3eccea1, B5)."""
    if shipped is None:
        with REPO_DEFAULT_CONFIG.open("rb") as handle:
            shipped = tomllib.load(handle)
    for key, value in shipped.items():
        if key not in cfg:
            continue
        kind, name = config_kind(value), f"{at}{key}"
        if config_kind(cfg[key]) != kind:
            return f"{name} in the config is not {kind}: fix {config_path()}"
        if isinstance(value, dict) and (why := config_refusal(cfg[key], value, f"{name}.")):
            return why
    return ""


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    private_state()
    try:
        cfg = load_config()
        why = config_refusal(cfg)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, OSError) as exc:
        why = f"the config could not be read: {type(exc).__name__}, fix {config_path()}"
    if why:  # as for a decider it does not know: the bar tries again (#628 F9, #621)
        print(json.dumps(fall_asleep(CONFIG, why)))
        return CONFIG_EXIT
    return COMMANDS[args.command](args, cfg)

if __name__ == "__main__":
    INHERITED_UMASK = os.umask(0o077)  # what it makes is the player's alone (K2)
    if "PATH" in os.environ:  # what it starts finds programs in absolute folders only (F1)
        import connections

        os.environ["PATH"] = connections.absolute_path(os.environ["PATH"])
    sys.stderr = CutLines(sys.stderr)
    end_with_its_agents()
    sys.exit(main())
