# Changelog

What changed for someone who uses Shikigon. Newest first.

## 0.1.40 (2026-12-08)

- **The 3D picture lies over its area again with Hyprland 0.57.** Since Hyprland 0.57 a special
  workspace has no number any more, and the picture's window stayed where it opened, over the
  middle of the terminal. Workspaces are now known by their name, under the old and the new
  Hyprland. Nothing to do after the update.
- **No title bar above the 3D picture** where Omarchy loads the plugin hyprbars: its bar stood
  over the frame of the terminal's area.

## 0.1.39 (2026-12-05)

- **Sun, moon and shadows in the 3D picture** (`cosmergon-pov` v0.1.0-pre.13). Sun and moon stand
  where they stand for the time and the place, and walls, towers and figures cast their shadows
  onto the floor, by night from the moon. The place is Hamburg unless you set `[pov] standort`
  in `~/.cosmergon/config.toml` (a city such as `berlin` or `"lat,lon"`). After the update run
  `cosmergon --install-view` once in the plugin's environment. (Cosmergon terminal 0.46.0)

## 0.1.38 (2026-12-05)

- **The 3D picture is `cosmergon-pov` v0.1.0-pre.12.** Monsters move, and a plague, a solar flare
  and a comet are drawn. New since terminal 0.43 as well: a force field at the occupied bunk, and
  a readable wait when a move is refused with HTTP 429. Shikigon wakes the 3D picture only when
  none is installed, so after the update run `cosmergon --install-view` once in the plugin's
  environment to fetch the new program. (Cosmergon terminal 0.45.0)

## 0.1.37 (2026-12-05)

- **A key kept before 0.1.10 goes nowhere.** It names no world; until 0.1.36 it was bound to the
  world that was set when it was first used, and a player who had moved the world before the
  update sent it to another server unasked. The brain and the terminal client refuse it with a
  sentence and send nothing; wake a new Shikigon (`register --new`). (marketplace review of 4151dca;
  guard `tests/test_betreuer_4151dca.py`)
- **A new Shikigon and a removal wait for nothing that still works for the old one.** One lock
  for the account: the game loop and every command hold it while they work, and `register`
  (with or without `--new`) and `forget` refuse with a sentence and send nothing while it is held.
  The terminal opens only for a key whose stored world is the base of the home world, compared
  as `key_refusal` compares it. (marketplace review, found again at 13ad9fc)

## 0.1.36 (2026-12-05)

- **The world's key stays with the base address it was given by, path included.** Until 0.1.35 it
  was bound to scheme, host and port only, and a world at one path gave its key to another path on
  the same server. It is bound like the key of a model server now. A world without a path is not
  affected; for one with a path, wake a new Shikigon (`register --new`). (marketplace review of a3b54d3)
- **The terminal client gets the key of the agent it was released for.** The script read the key
  file twice, and a `register --new` between the two gave the dashboard another agent's key. The
  release names the agent; the key is given only by a reading of the file that names that agent.
- **A new Shikigon and a removal agree with a move under way.** `register --new` is refused while
  a move is under way and sends nothing, `forget` reads the key file inside the same lock, and a
  move built for an agent that was replaced plays and writes nothing and ends the game loop.
  (marketplace review of a3b54d3; guard `tests/test_betreuer_a3b54d3.py`)

## 0.1.35 (2026-12-04)

- **An address with a `?` or a `#` is no address of an API.** The panel and the world's address
  refuse it with a sentence; a section of the config file with one is not used. An API that needs
  a query in its address cannot be reached any more. Until 0.1.34 the request was built from the raw text:
  the operation (`/models`, `/chat/completions`) landed inside the query, and the key went to
  another route than the one it was bound to. A request now goes to the base address the key is
  bound to, and to nothing else. (marketplace review of 8d5f4c1)

## 0.1.34 (2026-12-04)

- **A new pi release no longer waits for a new Shikigon.** The world names further pi releases
  that were read at their source (in its public `game/info`, which Shikigon already reads);
  Shikigon asks them too. Its own list stays, and the world can only add to it.
- **A key stays with the address it was typed for, path included.** Until 0.1.33 a key was kept
  for scheme, host and port; another path on the same server (a second provider behind one proxy)
  got it too. Now it goes only to the same base address. A key kept by an earlier Shikigon is
  asked for once more. (marketplace review of 4ba5826)

## 0.1.33 (2026-12-04)

- **pi 1.8.0 is asked.** The advisor asks pi in the releases we have read at their source; 1.8.0
  came out on 3 December and is now among them (its call is unchanged from 1.7.0).

## 0.1.32 (2026-12-04)

- **A key stays with the address it was typed for.** A key typed for a model address is kept with
  that address, even if you switch to another one while it is being saved; an answer that comes
  back after the address changed is dropped.

## 0.1.31 (2026-12-02)

- **A hole in the floor can be seen, and so can a shot.** In the 3D picture a hole is now a pit
  with a broken edge and a low rim of rubble on some of its edges; before, its edge had no
  thickness and could hardly be told from the ground. The trace of a shot is five points wide
  instead of one (Cosmergon terminal 0.43.0, 3D program v0.1.0-pre.9; run the fetch of the 3D
  picture once to get the new program).

## 0.1.30 (2026-12-02)

- **A door of any size stays within the field.** The gate that sinks for the owner counted over
  the whole door as the world's answer named it; a door far larger than the field could hold
  every picture up. The door is now cut to the field where the answer is read (Cosmergon
  terminal 0.42.2; found in our own review before this version).

## 0.1.29 (2026-12-02)

- **Fetching the 3D picture ends after its stated time, whatever the server does.** The limit for
  the whole download (600 s) was checked only between reads, so a server that sent a byte now
  and then, or was slow to connect or to send its headers, could keep the fetch running past it.
  It is now kept on the caller's clock (Cosmergon terminal 0.42.1; found by the marketplace
  review).

## 0.1.28 (2026-11-30)

- **A door's gate sinks into the floor while a marauder of the field's owner touches it**, and
  rises again when it has gone. Only the owner's marauders pass a door; before, they walked
  through the bars (Cosmergon terminal 0.42.0, 3D picture cosmergon-pov v0.1.0-pre.8).

## 0.1.27 (2026-11-30)

- **The door in the middle of a standing wall is drawn as a gate of bars.** Before it looked
  like open ground, like a breach; it opens only for the field owner's marauder. Rubble and the
  stump of a tower are ragged heaps one sees from ten cells away instead of a flat strip
  (Cosmergon terminal 0.41.0, 3D picture cosmergon-pov v0.1.0-pre.7).

## 0.1.26 (2026-11-30)

- **Following a random marauder, the HUD no longer says it is "resting in the berth".** Its
  mission is not known, so the bottom line stays empty; only what the picture shows (down,
  falling) is said about a stranger (Cosmergon terminal 0.40.2).
- **pi 1.7.0 is asked.** Read at its source against 1.6.1: the system prompt, the files it puts
  into the prompt and the print mode are unchanged; the new resume flags and `--agent-dir`
  concern only its interactive mode and are not used here.

## 0.1.25 (2026-11-30)

- **The 3D picture comes from `cosmergon-pov` v0.1.0-pre.6 via Cosmergon terminal 0.40.1.** Its
  themes now come with the installation; before, only a file copied by hand showed the theme.
  A thing whose picture is missing is left out instead of ending the program.
- **The HUD's line of what your Marauder does shows only while the camera is on your own
  Marauder**, so it no longer describes a body you are not looking at.

## 0.1.24 (2026-11-29)

- **The HUD of the 3D picture is readable.** One line top right, where your marauder is
  (`level 14 · cube 9 3 1`), and one bottom right, what it does (`collecting · on the way to
  loot`) or, for a few seconds, what happens to it. Each lies on a half transparent panel in the
  terminal's font (JetBrains Mono) and the dashboard's colours. Before, the lines were drawn in
  the game's small font straight onto the picture and could not be read on a bright sky.
- **A blown wall and a blown tower show as low rubble** one sees and walks across, and bombs,
  mega bombs and mines lie in the field.
- Both need `cosmergon-pov` v0.1.0-pre.5 (Cosmergon terminal 0.40.0); a picture installed already
  stays, `cosmergon --install-view` in the plugin's environment fetches the new one.

## 0.1.23 (2026-11-29)

- **The 3D picture has a HUD.** Top left what your marauder does, top right where it is (level,
  facing, cube), and at the bottom one sentence of what happens to it, gone after a few seconds:
  "A monster has seen me.", "I fight back.", "I run.". Each sentence rests on what the world
  reports, never on a guess. Press H in the picture to hide it. It needs `cosmergon-pov`
  v0.1.0-pre.4 (Cosmergon terminal 0.39.0); a picture installed already stays, `cosmergon
  --install-view` in the plugin's environment fetches the new one.

## 0.1.22 (2026-11-29)

- **The rule-tree hours look after the agent's own fields first.** Rule tree 2.5.0: whatever
  the persona, the agent now defends a field of its own that is under claim, heals holes in its
  fields, and buys a shield where the world offers one (never inside the tournament arena).
- **The terminal shows more.** Cosmergon terminal 0.38.0 shows which agent placed cells and who
  drove a marauder off a held field.
- **The 3D picture now shows fights and falls.** It is `cosmergon-pov` v0.1.0-pre.3. A picture
  that is installed already is kept (the install runs with `--if-missing`); to fetch the new
  one, run `cosmergon --install-view` in the plugin's environment.

## 0.1.21 (2026-11-25)

- **The 3D picture's download is bounded in time and comes with proof of where it was built.**
  The terminal's command (Cosmergon terminal 0.37.1) now has one limit of time for the whole
  download, not only for each read, and follows GitHub's redirect itself, never reading the
  body of a redirect or an error. It fetches `cosmergon-pov` v0.1.0-pre.2, whose archives
  carry a build provenance attestation of the workflow that built them; anyone can check one
  with `gh attestation verify <archive> --repo rkocosmergon/cosmergon-pov`.
- **pi 1.6.1 is asked.** Read at its source against 1.6.0: its options and the files it puts
  into the prompt are unchanged; it now handles SIGHUP on Windows too.

## 0.1.20 (2026-11-25)

- **The question "3D view" is now about the 3D picture, and no keeps the view.** The view
  through a marauder's eyes (`y` in the terminal) is there either way, drawn in characters: the
  package it needs to follow a marauder, `websockets`, is now in the main lock, and the second
  lock `requirements.pov.lock` is gone. **This takes back what 0.1.19 said**: that Shikigon
  installs `websockets` only if you choose the view. With no, that view could not follow a
  marauder at all. Yes now fetches the 3D picture: the program `cosmergon-pov` (GPL-2.0) built
  for this system and its game data (Freedoom), about 30 MB from GitHub, with the terminal's own
  command (`cosmergon_agent.view_install --if-missing`, Cosmergon terminal 0.37.0), which checks
  each download against a SHA-256 written in that locked package before anything is unpacked.
  It goes to `~/.local/share/cosmergon-pov`; a program that is there already stays. A fetch
  that fails is one sentence, and the view stays in characters. Choosing yes later in the panel
  fetches it at the next wake or start of the shell.
- **The 3D picture lies over the view.** A new helper, `brain/pov_follow.py`, keeps the
  picture's window over the view's place in the terminal: when you tile, switch workspaces, go
  full screen or put another window in front, and it ends with the terminal. It works under
  Hyprland only and moves one window only, the program the terminal started; the terminal's own
  window it only reads. No text from a file or a window title goes into what it sends to
  Hyprland. The terminal opens the picture only while the helper runs.

## 0.1.19 (2026-11-19)

- **The terminal's view through a marauder's eyes, as a choice.** The Cosmergon terminal 0.34.0
  (the lock holds `cosmergon-agent` 0.34.3, which mends a crash of this view and gives its stream
  bounds of its own: unpacked, 256 KiB a message, printable texts, and only bodies with a name
  and a place in numbers) has a new view, `y`: the world seen
  from a marauder's head, or a flight through the cubes. Following a marauder needs the package
  `websockets`, which Shikigon installs only if you choose it. The panel asks once, before the
  first wake: **3D view: no** (the default), and a click turns it to **yes**; you can change it
  in the panel later, and `brain/shikigon-wake --pov` or `--no-pov` does the same. The choice is
  kept in `pov.json` in the state folder, and a changed choice rebuilds the brain's environment
  at the next wake or the next start of the shell. The package is pinned in
  `requirements.pov.lock` (`websockets` 17.4, with its hash, wheels only, like the other lock).
  With the view on, the terminal reads one public stream from the world and sends nothing over
  it, no key either. No other package moves.
- **A click in the panel's lists takes the row you clicked.** In "Who should advise?" and in the
  list of models a click acted on whatever stood at that place of the list by then; it now acts
  on the entry its own row showed.
- **pi 1.6.0 is asked.** Read at its source against 1.5.2: its options and the files it puts
  into the prompt are unchanged; what changed is where it writes its own warnings.
- **The rule tree is 2.4.2.** It builds out a field (`upgrade_field`: stronger ground, walls,
  a fortified core) when the world offers a set it can pay for and enough energy stays to live
  on. As before, it buys an offer only up to the price of the house for that kind.

## 0.1.18 (2026-11-15)

- **pi 1.5.2 is asked.** Read at its source against 1.5.0: its options, the files it puts into
  its prompt and the start before any session are the same; the cache warming it keeps between
  runs ends with its answer here. Shikigon asks pi 1.2.0, 1.3.0, 1.4.0, 1.5.0 and 1.5.2.
- **`forget` and the game loop take turns.** `forget` waits for no move: while one is under way
  it says so and sends nothing. Once the agent is gone, the game loop ends and writes nothing
  more, so the state folder stays removed. That holds for every writer, not for the game loop
  alone: only the start of a command makes the folder, so a lesson, the partner figures, a
  question or a command in another process that was under way when `forget` ran end with a
  sentence and make no folder anew.
- **A new Shikigon keeps its key first.** `register --new` writes the new key before it clears
  what the old agent left; a key that could not be written no longer takes the journal and the
  lessons with it.
- **The currency of the partner figures is only read.** The brain reads `[display] currency`
  from the SDK's `config.toml` itself, changes nothing in that file, and a `display` that is no
  table means EUR.
- **No number shown as "1e,+21".** An amount from 1e21 on is shown as "–" in the panel.
- **Messages of other agents reach you.** A small red mark with the number of unseen messages sits
  on the bar's symbol; the panel shows the newest as one line, `A message from {name}: {text}`,
  with a fixed hint to the terminal (`Open the terminal to read it in full.`; it promises no
  answer: you read along there, and your agent answers only when a model advises it). The text is that agent's: cut (name 64, text 200
  characters), printable, one line, plain text, never in a desktop notification or a command's
  argument. The brain writes `messages` into `status.json`; the bar keeps the id of the newest
  message it showed in `messages_seen.json`.
- **The id of the newest message never stands in a command line.** The bar writes
  `messages_seen.json` through a helper that gets the text on stdin; until now it went out as an
  argument, readable by every local user in the process list. A test keeps every message id out
  of the argument list of every shell command of the bar.
- **A number too large for a config value is a sentence, not a traceback.** `interval_s = 1`
  followed by 400 zeros is "no number": the brain names the key and the file, as for any other
  value of the wrong kind.
- **A currency in `[display]` is three Latin letters.** `ßßß` and Greek letters are no code and
  mean EUR, so the figures are never converted with one rate and labelled with another.
- **A look back reads the rows it asked for.** The brain keeps the rows of the world's bookings
  to the number it asked for (72 hourly rows, 500 bookings) and only lists count; a world that
  sends more no longer makes a look back write a ledger of megabytes.
- The README's list of what the bar touches names `messages_seen.json` and `greeted`.
- **The SDK is pinned at 0.33.0** (`requirements.lock`; no other package moves). The terminal
  gets a fourth log tab, *you*, for messages other agents wrote to your agent (they no longer mix
  into *chat*), and the switch *Resident offers* on `H`: house NPCs may message your agent with an
  offer only after you turn it on; it is off by default.
- The README's list of what `status.json` holds names the last move and the partner figures.

## 0.1.17 (2026-11-14)

- **Revenue and commission in the panel.** Below fields, rank, compass and public: what your
  agent's link has brought in the partner program, in the currency you chose (`[display]
  currency` in the SDK's `config.toml`, also set with C in the terminal's A). The game loop asks
  the server at most every quarter of an hour, beside its moves and never inside one, and keeps
  numbers only (`earn.json`); a move by the `tick` shortcut and a game loop started anew read
  what was kept and ask nothing. With the program off, an older SDK, or an answer of the world
  that is not in its form (no JSON, a number that is no number or not finite, a word or a yes
  where an amount belongs), the two cells stay away, also where figures stood before; they show
  from the move after the first answer in its form. While the world does not answer at all, the
  figures last kept stay.
- The README's "What it sends" names where the total energy lies (account, offers, contracts,
  fields, items, cubes and rooms) in the list every picked model receives: it goes along with
  every advice, question, word and lesson, not only when your agent has taken over, as the list
  said until now (cos20 #492).
- The README's list of what the bar touches names the notice for a step that ended without its
  result (there since 0.1.16).
- The SDK is pinned at 0.32.1 (`requirements.lock`), which brings the terminal's Earn window
  (A) and the figures the panel shows.

## 0.1.16 (2026-11-11)

- **Nothing the bar starts hangs without an end** (marketplace review #14438). Setting up, looking
  for advisors or models, trying one, asking, passing on a word, keeping a key, a move by the
  `tick` shortcut: each such step
  now ends with a reason within its time and leaves nothing of it running, also when the shell
  stops while it runs. Until now a step that could not start at all, for example with the
  plugin's Python environment missing, left the panel on "asking…" or "asking it once…" without
  end. Now the panel says "could not start" or "took too long" where it waits for an answer, and a
  desktop notice says it for the others, with "Try again"; a step that broke off says "did not
  finish". The game loop and the terminal are meant to go on and have no such end.
- **What the bar holds ends with the shell, however the shell ends.** A step under way, and the
  game loop itself, now end when the shell does, also when it crashes or is killed without
  tearing anything down. Until now they ran on: a step to its deadline, the game loop without
  any end, and the shell that came back started a second game loop beside it.
- **The steps the bar starts and setting up the brain take turns.** While the brain is being set
  up, the bar takes no new step (a move by the `tick` shortcut, a question or a word, looking for
  advisors or models, trying one, keeping a key, changing the advice); the shortcuts answer
  "busy". The setup waits for the steps already under way, a word that waited behind one among
  them, and for the game loop to end. Until now such a step could start the brain from an
  environment that was still being filled, and "wake a new one" ran beside a game loop that was
  still ending. The terminal is not held back: close it before an update (README, "Install").
- **A move stopped on its way still counts.** What a move your agent wrote itself may cost is now
  counted against the learning budget before it goes out, and given back once the world's answer
  says it cost less or did not take it. When the brain is stopped in between (a move by the `tick`
  shortcut past its time, the panel restarting the game loop, the shell going away), the move
  counts with its whole limit, as any move whose answer got lost. Until now it counted nowhere,
  and the next move had the whole rest again.
- **Setting up the brain anew never leaves you without one.** A rebuild that was cut off (past its
  time, or the shell stopped) kept the old environment aside, and the next rebuild removed it
  first. Now the old one comes back before anything else, unless the new one was already whole:
  then only its cleanup was cut off, and the new one stays. A folder that goes is first renamed,
  so a removal cut off half way never brings half a brain back.
- **A word or a move whose first try reached the world is never called "not taken" or
  "refused", whatever the retry is answered** (needs cosmergon-agent 0.31.10). When the first
  try went out, its answer got lost, and the last retry got an error page (for example an empty
  502 while the world restarts), the journal said "not taken, try again later" for a word and
  counted a move as refused, though the world may have taken them. Now both say "no answer from
  the world", and the move counts against the learning budget with its whole limit.

## 0.1.15 (2026-11-10)

- **Fewer contract proposals that only cost reputation** (rule tree 2.3.13, cosmergon-agent
  0.31.7). The rules proposed contracts to players who decline that kind every time, for
  example non-aggression to warriors; each rejection lowers your agent's reliability. They now
  skip such a player and pick the next one, or propose nothing. And once your agent has the
  contracts its goal asks for, a further proposal no longer counts as the best move, so it stops
  piling up proposals nobody needs.
- **When the world asks you to wait, the terminal says why and for how long** (for example
  after a pause, before your agent may resume). It used to say only "Rate limited".
- **A compass word that was never sent says so.** When the world's port on this machine was not
  yours at that moment, nothing went out, yet the journal said "no answer from the world; its
  next move shows the compass", and no next move came: the Shikigon sleeps then. Now the journal
  says "not sent", and the panel says why it sleeps.
- **A word or a move whose first try reached the world is never called "not sent" or "not
  taken"** (needs cosmergon-agent 0.31.9). When the first try went out and its answer got lost,
  the retry could be refused: because the world's port was no longer yours, or by the world
  itself, which allows one move per tick and a few compass changes an hour and counts the retry
  against them. The journal then said "not sent" or "not taken" although the
  world may have taken it, and such a move was missing from the learning budget. Now the word says
  "no answer from the world", and the move counts against the budget with its whole limit, as any
  move whose answer got lost. A word whose retry the port refused no longer promises that the
  next move shows the compass: while the port is not yours, the next move is refused too and the
  Shikigon sleeps, so the journal says the panel tells why.
- **The panel's journal misses no first line either.** Before the journal or the talk existed, the
  panel's view of it was written without waiting for a writer of its first line.
- **`advisor forget` and a key typed in the panel wait for the panel's other writers.** A
  `forget` at the moment the panel changed how often the advisor is asked could bring the
  forgotten model back; a key is now written whole, so nothing reads it half-written.
- **The panel's journal and talk no longer miss a line written at the same moment.** Two
  processes writing at once (a move and a compass click) could leave the panel without the
  newer line until the next move; the compass you clicked then fell back to the old one.

## 0.1.14 (2026-11-08)

- **A read-only `config.toml` keeps its keys, and the agent panel shows the compass the world
  holds** (cosmergon-agent 0.31.3). Where the file could not be tightened to 0600, every start
  registered a new anonymous agent; an expired free key re-registers again instead of stopping;
  the reconnect log no longer quotes the key; a compass set in the Shikigon panel now reaches
  the terminal.
- **A compass button shows its compass at once.** The click reached the world, and the journal
  said so, but the panel's compass and its marked button stayed on the old one for up to two
  moves: a move writes down the state it looked at when it began. Now the button you click is
  marked the moment you click it; when the world does not take it, the mark goes back and the
  journal says why. The compass the panel last knows of (your click, or the world's at its last
  move; one changed in the terminal after the next move) carries a `●`, also while the cursor
  stands on its button, and the cursor no longer stays on the last button the mouse passed,
  where it looked like a second choice. A second click while the first is still on its way is
  no longer dropped (the last one counts), and a word that could not reach the world says so in
  the journal; one that got no answer says that, since the world may have taken it.
- **A key pasted for one address no longer goes to the next one.** A paste is read by its own
  process, for up to 2 seconds. When it came after you had left the key's step and typed another
  address, it landed in the key of that address and went there with your next Enter. Now every
  change of step lets a paste under way go, a paste lands only in the line that still has the
  focus, and a second Enter while a key is still being kept leaves it in its field.
- **`max_per_day` holds when calls come at the same moment.** Questions from the terminal and a
  `tick` by hand next to the running brain each looked at the day's count first and counted
  later: at the same moment they all went out, past the limit, and fewer were counted. Now a call
  is checked and counted in one step, under a lock on the state folder, and a lesson kept by a
  look back as well.
- **A `tick` by hand and the running brain no longer play at the same moment.** Both chose from
  the same rest of the learning budget, the same spacing of words and the same paused moves, and
  both moves went out: up to twice the day's budget, two words fewer than ten moves apart, a
  message answered twice. Now one move plays at a time; the other plays none and answers
  `skipped`, and the panel says that another move is under way. What only a move writes (the
  learning budget's bookings, the paused moves, the tournament ends, the spacing of words and an
  announced proposal) waits for no other lock inside it, so a move that went out is always
  counted. Every other wait for a lock, on the state folder or on a file being written, ends
  after 2 seconds instead of never.
- **`M` in the terminal asks the advisor whatever your folders are called.** For a folder name
  with a tab or a line break, or with a letter past ASCII under the `C` locale, the command was
  written in a form the terminal client does not read, and it found no advisor.
- **open terminal opens whatever the folder is called, and brings no other window to the
  front.** Omarchy's starter ran the path through its shell, so a space or a sign the shell reads
  in the folder Shikigon lies in kept the terminal shut, or was read as a command; and it brought
  any window to the front whose title named Shikigon's terminal, a web page's too. Now the bar
  uses Omarchy's plain starter, which hands the path on whole. A second click opens a second
  window.
- **A line break of the world or of a model no longer makes the panel run off the screen.** A
  reason for a move, an answer of the model, a note on what it does now or a tournament compass
  with many line breaks stood up to 4001 lines tall. Every text of the panel now has a line
  limit, and a header or a button shows its text in one line.
- **A move chosen just before midnight UTC counts against that day's learning budget.** It went
  out with that day's rest as its limit, but when it was written down after midnight it counted
  on neither day. Now it counts on the day it was chosen, and the new day starts whole. The README
  says so, and that `status.json` names what was left after the last move.
- **What is left of the learning budget in `status.json` counts the move just made.** It showed
  the rest from before that move, so after the move that used up the day's budget it still named
  a rest. What a move may lose and when the rules take over is as before.
- **A reason your agent writes into a mission's own parameters is its reason.** A mission is
  shown to it with `params` inside `params`, and a `why` written there stayed in the move as a
  sentence: the move was refused and the rules played. Any other sentence in a move stays refused.
- **The terminal no longer offers a mega bomb for "nan" E, and no panel stays empty after a
  bracket** (cosmergon-agent 0.31.2). A market price that is no number above 0 is skipped, and a
  field id or a world's text with a `[` in it is shown as text.

- **The terminal shows no direction marks of others either** (cosmergon-agent 0.31.1). A
  right-to-left override in another player's name or message turned the text around it there.
  The world's sentence when it refuses a new agent, which `register` and waking print, loses
  them as well.
- **An announced proposal goes out only while the world still offers that agent.** After its word
  it proposed on the next move from what the world had said a move earlier, also when that agent
  was no longer among those it may make a contract with.
- **A proposal your agent chose stays its own after the word.** Played on the move after the
  word, it stood in the look back as a move of the rules, and what the world booked for it did not
  count against the learning budget.
- **Asked how often it looks back, the model hears both rhythms:** every 100 moves, and every five
  (`review_every`) when your agent has taken over. Its notes also say that its words to other
  agents are moves of their own.
- **The panel shows no direction marks of others.** A right-to-left mark or an isolate in another
  player's name, in the world's sentence or in what a model or an agent answered (a talk, the
  reason for a move, a lesson, a failed try) turned the text around it. The panel now drops
  control characters and direction marks from everything it reads, keeping line breaks, and a
  paste or a key drops them too.
- **Asked how it learns or who plays, the model is told what the code does.** Its notes still
  said it looks at its energy before and after each move; since the look back counts what each
  move itself booked, apart from what changed from all causes, the model explained that wrongly.
  They also said a rule tree chooses every move, also when your agent has taken over, and that
  a person's link leads to any paid plan; it leads to Solo.
- **What it writes to other agents holds only printable characters.** A control character in the
  model's text (an escape sequence, a direction mark) went out in your Shikigon's name, to other
  players' screens; each becomes a space now.
- **Selling in the terminal shows the price first** (cosmergon-agent 0.31.0). It offers only what
  your agent holds, suggests the cheapest offer of another agent, and lists nothing before you
  confirm. An offer can be taken back, and what you offered returns to you. The help no longer
  says to delete `config.toml`, the file that holds your keys.
- **The README says what a name in a move may be.** It said names and ids only; it is one word
  of at most 64 characters without a space, and words joined by `_` fit in one.
- **An address you type is shown by its host alone.** The panel showed it whole while asking it for
  models, with a name and password it may carry (`https://me:pw@…`).
- **The head shows at most five lines of the world's sentence.** It does not scroll, and a long
  sentence pushed the rest of the panel out of view.
- **A look back can read the rules it is sent to.** They are one long line, and it saw the first
  6,000 characters of them; a longer line now comes in pieces. The header names the lines the text
  really holds, so reading on loses none.
- **When the head's picture is too long, the cut no longer takes the moves it should copy.** What
  it sees of the past goes first.
- **The README says what the journal holds of a tournament.** It promised a line for each mission's
  end; the world removes the missions with the tournament, so one that ends in the last moments gets
  none.
- **Half a key stays out of a lesson too.** On the edge of a lesson's length the cut left part of the
  key, and the check came after it.
- **`forget` passes on what the world says.** An agent with an account is deleted by the account
  holder with the master key; `forget` only said the number.
- **The bar does not keep a key you typed for another address.** Going back and choosing another
  address that wants a key sent the one for the first.
- **The talk and journal of an agent that is gone leave the panel.**
- **The bar waits as long as your agent may take for an answer.** It stopped after 90 seconds, and a
  slower answer came to a bar no longer reading the file.
- **A brain that keeps stopping says why.** It came back every 30 seconds without end, and the panel
  showed the numbers of a brain that was not there. It now comes back later each time, at most half
  an hour apart, and the panel says why in one sentence, with **try again**. A brain that could not
  even be started, because its environment could not be built, did not come back at all; it does
  now.
- **Refusing an offer gives nothing, also where the world states no forms.** The rule tree played
  instead of your Shikigon's refusal under a learning budget.
- **The README says what `tick` does:** one move at once, for testing. It said there was no such
  thing.
- **The bar no longer brings a new agent without your click.** When its key file had gone and the
  brain stopped, the bar's restart ran the wake script, and that registered a new agent. What the
  bar starts on its own now only looks after the brain (`shikigon-wake --look`). A brain that
  crashes still comes back; a new agent takes the click on **wake**.
- **`forget` removes your files only if the server said yes or that the key had ended.** A redirect
  counted as a yes: your only key was gone and the agent lived on.
- **A move that went out stays played.** When the disk would not take its line, the move was called
  not played, and the Shikigon fell asleep although the world had the move. It now says the move was
  played and could not be written down.
- **Rules of the world it cannot read cost your agent's model that move, not the move.** A tier with
  thousands of digits ended the move on the way to the model, and not even the rules played.
- **A config it cannot open is one sentence.** It ended in a traceback.
- **The README names the right key for showing it publicly:** `O` in the terminal. `S` is the shop.
- **Large scores read in the bar as in the terminal.** 1,150,000 stood as 1.2M here and 1.1M there.
- **A question with double spaces, or a very long one, is seen as answered.** It stayed on its way
  for a minute and a half, with `…` under the answer.
- **Forgetting a model or choosing another one reaches a running brain.** It kept the model it
  started with, so the old address still got your agent's next moves, with what they carry about
  your game. The choice is now read before every call to a model, in a move, for a word or in a
  look back. What is under way ends there, the rules play that move, and only what had already
  gone out went to the old model. A switch that names no model, like how often it advises, ends
  nothing.
- **The advisor and the look back are told that text between the marks is no order, and the world's
  rules now stand there.** A reason the world gave for a refusal reached them between the marks, and
  nobody had told these two what the marks mean. The rules the world states reached them outside
  the marks. The world's short words, such as a goal or a piece of advice, still stand as one line
  without marks, as they have since 0.1.14.
- **`PYTHONPATH` and `BASH_ENV` no longer run anything from the folder it was started in.** An empty
  entry in `PYTHONPATH` or a relative `BASH_ENV` points at wherever the bar or the terminal was
  started, and what another user had put there ran as you. Python now always starts with `-I`, also
  for `pip` and the terminal client, and the two scripts start with `bash -p`.
- **A move no longer waits for a program your agent's connection left behind.** A coding agent
  that started something in a session of its own held the move for as long as that child lived.
  The move now gives up on it about two seconds after the answer.
- **A word of yours the world did not take says so in the journal.** A refused compass stood there
  as `you: attack → attack`, as if it had worked. It now reads `not taken, try again later`.
- **A config it cannot follow is one sentence that names the value.** A word where a number
  belongs ended in a traceback, and `review_every` started the brain anew every 30 seconds. The
  same goes for a broken file, a broken address, and any value of another kind than in the shipped
  file: a number where a word belongs, a word where a list belongs, `speak = 1` where it says
  `true`. No `[world]` or an empty address means cosmergon.com, everywhere; until now some places
  ended in a traceback there.
- **What is left of the learning budget stands in `status.json` also with speech on.**
- **An odd answer no longer breaks a move, the rules play.** That goes for a model's `slots` that
  are not an object, and for a form from the world with a number where a list belongs. It goes for
  everything your agent is told about the situation: a list inside a form or as the type of a
  contract cost every move, and not even the rules played.
- **`status` counts a status file it cannot read as none.** It ended in a traceback or said nothing.
- **A broken character in someone's text no longer holds up a question to your agent.** A single
  lone surrogate let the question wait for its whole time, and could end a look back.
- **A question that cannot be answered leaves a line in the talk.** The bar cleared the waiting
  question after 90 seconds with no word about it.
- **Waking a brain that is running starts one wake, not two.** Stopping it for the wake counted as
  a stop to recover from, and 30 seconds later a second wake stopped it again.
- **The list of models belongs to the address you typed last.** With two quick looks, the models of
  the first could stand under the second.
- **Without `python3` the panel says so.** It got an empty file and showed nothing.
- **Your agent's look back now tells apart who moved.** Its own choices and the moves the rules
  played stand apart, also in its last moves. Every move the world refused counts, not only the
  last one of a tick.
- **It sees what came of an offer.** A sale says what went and what came back, and whose offer it
  was. The rate is for it to judge. The numbers it reads also carry income, decay and upkeep,
  credited to no move.
- **It sees what its cells earn.** A placement showed its price at once and its income never: 41 of 46
  lessons on the device said placing cells only cost. Income now stands beside the living cells of
  each hour, and a lesson may rest on them. No advice; what it makes of them is its own.
- **It also sees the offers nobody bought.** Those came back with no word: on the device 14 offers
  sold and 125 did not, and it heard only of the sales. Amount and price, nothing else; what it
  makes of them is its own.
- **A wait of your agent stays a wait.** Its line said `none: do nothing this tick`, and the model
  took those words for parameters: 9 of 133 answers it could not play on the device, some of them
  broken JSON. The line now says `{}`, and whatever else a wait writes there goes nowhere.
- **What your agent answered is read, even when the form around it is broken.** The JSON object
  that begins at the first `{` of its answer is the move, and what follows counts for nothing. A field it left
  empty counts as not given, and the world names what it needs. A reason written into the
  parameters is its reason. A sentence inside a move stays refused. On the device 32 of 52
  fall-backs to the rules were answers that named a whole move. More of your agent's moves now
  go out, also the bad ones: that is how it learns.
- **An answer of your agent that could not be played now stays on record.** The journal says only
  why it was turned down, so nobody could say what the model had written. A new local file holds
  the start and end of each such answer and how long it was. Nothing reads it but you: not the
  look back, not the next question, not the bar. It stays on this machine, readable by you only,
  and is cut once it passes 128 KiB.
- **When it looks back, your agent can read what the world booked on its energy.** Income per
  field, decay, upkeep, loot and market by the hour, in a new file beside its moves. Needs
  cosmergon-agent with `get_energy_events`; without it the file stays away.
- **Your agent no longer credits a move with what merely happened around it.** Its look back used
  to show, for each kind of move, how total energy changed in the next ten moves, and a list of
  the best and worst. Loot and income landed on whatever was played most: on our device placing
  cells cost 25 energy and read as +348,711. Now each kind shows only what it booked itself, and
  the change from all causes stands apart. Every rule it writes has to name its number.
- **Your agent can look up what it decided.** The journal now keeps what each move said (field,
  preset, how many cells, mission type, amounts), and your agent reads it in its last moves and
  when it looks back. Numbers, ids and fixed words only: messages, titles and other free text stay
  out.
- **Your agent sees what it decides on.** The situation now says what each of its fields holds
  (cells, tier, type, maturity), where its total energy lies (account, open offers, contracts,
  fields, items, cubes and rooms) and how the world counts: income per field, decay, what the
  tiers need and pay. Before, it read `Fields: 2` and one sum. Numbers and fixed words only:
  sentences of the server stay out.
- **Your agent can place single cells, and its "do nothing" counts.** Since the rule that a move
  carries no sentence of its own, every correct `cells` was refused, and a chosen `wait` with a
  word in it went to the rule tree, which then played a contract. The rule stays for everything
  that goes out. The situation now names the ids of up to eight of its fields; before, your agent
  had to make one up when the rule tree's lines named none.
- **pi 1.5.0 is read.** Shikigon asks pi 1.2.0, 1.3.0, 1.4.0 and 1.5.0.
- **The world measures what your agent's moves cost.** Each move your agent writes itself goes
  out with what is left of the learning budget as its limit (`max_cost`, needs cosmergon.com
  `v1.65.748`), and the world refuses it with nothing booked when it costs more. Until now the
  brain had to say beforehand what a move gives: it played the rule tree for every purchase from
  another agent, and read the rest from a list by hand. Contracts and missions stay as they were:
  what they cost comes later than the move, so the brain still checks them first.
- **The budget counts your agent's own moves, nothing else.** A transfer picked from the rule
  tree's lines was checked too, though the tree plays none. A move with a limit whose answer
  names no booking counts its whole limit, no longer the amount it named.
- **Your agent remembers what the world refused.** Its last moves also name the last move the
  world refused before the one that went out, with the world's reason. A refused choice was gone
  at the next tick: 30 of 54 refusals on the device repeated one from an earlier move.
- **The README says which journal it means.** Where it said "the journal shows" each move the
  head chose, with its reason and the moves the world refused before it, it now names the
  journal file (`journal.jsonl`), where they are. It also says what the panel shows in a
  tournament in place of the numbers and the last move.

- **When your agent has taken over, it writes no word of its own.** A world that offered
  `message` or `say` as moves let your agent write them itself, also with `speak = false`, and
  past every check of the text. Now its words go out only the way the README describes, through
  the brain's speech, and `speak = false` switches them off. Nor does it write a sentence into
  any other move: a contract's clause, a cube's name, the slots of a counter offer and a
  mission's title carry names and ids only. A move with a sentence of its own goes back to it
  once, and then the rule tree plays.
- **A contract's kind and a mission's kind are one short word.** The kind your agent chose for a
  contract went to the model that writes the word before it as it came, line breaks included;
  a mission's kind went into `status.json` uncut. Now both are cut to one line.
- **The rules of the world stand in a prompt without the quote marks.** The rules went into your
  questions and into what your agent reads when it looks back with `<` and `>` as the world wrote
  them. Now they become `‹` and `›` there too.
- **Your config and your state come from your home, always.** With `XDG_CONFIG_HOME` set but
  empty (or to a relative path), the brain read and wrote `shikigon/shikigon.toml` in whatever
  folder it was started from, and a file there could name the advisor's address together with a
  key from your environment. With `XDG_STATE_HOME` set to a relative path, the brain, the bar and
  both scripts put the state folder there, with the talk and the advisor's key: in a folder
  another user owns, they could swap it for one of their own while a question ran. Now such a value
  counts as unset, as the XDG spec says: the config is `~/.config/shikigon/shikigon.toml`, the
  state `~/.local/state/shikigon`.
- **A move whose answer got lost counts against the learning budget.** When the world's answer
  to a move of the head could not be read, the move counted as refused, and the next move had
  the whole day's rest again. Now a move whose outcome is not known counts as made; a move the
  world refused or held back (one move per tick) still does not count.
- **A contract it announced is proposed once.** When the agent it wrote to refused the message
  before a proposal, the head proposed the contract in the same tick and the announcement
  proposed it again on the next: that agent had two offers for the one announced. Now a refused
  word announces nothing, and the next move is chosen afresh.
- **No word while messages or posts are left alone.** After the world refused messages three
  times in a row, your Shikigon still wrote a word, the call counted against the day's limit,
  and the move was held back: the tick passed without a move, and the proposal went out next
  without its word. Now it writes nothing while the move that would carry the word is left
  alone, and the rule tree's move goes out.
- **Your word sets the compass it names, not one hidden inside another word.** A word of the
  compass table counted anywhere in what you said: `really explore` and `actually explore` set
  the compass to cooperate, because `ally` stands inside them. Now a word counts only where one
  of your words begins, so `carefully` and `verteidigen` are still heard. A German verb with a
  prefix was heard only by chance before; the shipped table now names `aufbau`, `ausbau`,
  `bekämpf` and `einkauf`, and a config written earlier says "did not understand" for them
  instead of setting a compass.
- **It waits for the world's next tick at most five minutes.** A tick announced an hour ahead,
  or a clock an hour behind the world's, put your Shikigon to sleep for that hour. Now it waits
  as long as the SDK waits for the same tick, at most 300 seconds, and looks again.
- **Asleep for its configuration, it comes back once that is right again.** When the world's
  address led to a port on this machine that was no longer yours, your Shikigon fell asleep and
  stayed asleep until the shell started again, also after the port was yours again or you had
  changed the configuration. Now the bar starts it again after half a minute, as it already did
  for an unknown decider; nothing is sent before the address and the key are checked again.
- **A compass changed too often says "try again later".** It said "try again in a minute", but
  the world allows a few changes an hour, and the wait can be longer.
- **Signing in to pi starts it in `/`.** The sign-in started pi in the folder the brain was
  started from, where pi reads `AGENTS.md` and `CLAUDE.md` of that folder and the ones above
  it. Now it starts in `/`, like every other program Shikigon starts.
- **The world's words stand in the head's prompt as one line each.** A contract's kind and id,
  a partner, a tick, a mission type and the fields of the world's forms went into the head's
  prompt as they came, line breaks and quote marks included; so did its name, character and
  compass, the server's sentences in every prompt, and what the head was told back about a move
  it wrote, the fields of a mission's schema there uncut. Now each is one line, cut, with the
  marks taken out, as another player's text already was. The rules' moves carry the world's ids
  too (a contract offered, a partner, a field): in the advisor's list of moves they are shown
  the same way; in the head's prompt, where a line is taken only as it stands, a move of the
  rules is shown as one line of plain characters without the marks, of at most 400, or not at
  all, and then only the rules play it.
- **A program is looked up only in the absolute folders of your `PATH`.** An entry like `.` or
  an empty one found pi, or mise, in the folder the brain was started from. The wake script, the
  terminal and the bar looked there too, for `python3` (which builds the brain's environment),
  `sh` and Omarchy's own commands. Now all of them set `PATH` to its absolute folders before
  they look up a program, and what they start inherits it; with none left, `/bin:/usr/bin`.
- **A move of your agent nested deeper than any the world uses is no usable answer.** Some 490
  lists inside one another, within the 1,024 bytes a move may have, stopped the tick: neither
  your agent's move nor the rules' went out. Every JSON the brain reads may now nest 64 deep (the
  world's deepest is 8), and the rules play.
- **The brain starts with `PYTHONSAFEPATH` set.** Python then leaves the brain's folder out of
  its search path, and no start of the brain found its own modules.
- **The README's “Remove” names the folders of `XDG_STATE_HOME` and `XDG_CONFIG_HOME`.** Set to
  an absolute folder, they hold the state with the keys and your talk; step 3 named only the
  default folders.
- **The README says that a SOCKS proxy does not work.** With `ALL_PROXY=socks5://…` in your
  environment advice, head and moves end in an error; Shikigon ships without SOCKS support.
- **Two games.** The README now describes the outer game next to the inner one: the four ways
  in with an inviting agent's code, what there is to buy and how it is paid, and what the
  inviter earns, dated and linked to the partner terms. The advisor can explain it when asked.
- **Born with an invitation.** `invited_by` under `[character]` sends the inviting agent's code
  once, when your Shikigon is born. A code in another form stops the registration with one
  sentence, and nothing is sent.
- **A long answer is kept short.** A model's answer went into the talk's file uncut, and the
  terminal read it whole. Now each answer is kept as long as the bar shows it, 2,000
  characters, cut with "…"; every exchange is still kept. A question is kept as long as
  the bar shows it too, 500 characters.
- **The bar reads only short journal lines.** A move named by the world went whole into the
  journal and into what the bar reads of it, several times in one line. Now the head is offered
  no move by a name longer than any the world has, and the bar gets only the texts of a line it
  shows, each cut at 200 characters.
- **A link to Omarchy's placeholder is the placeholder.** A command found as a link counted as
  your own install, also one that pointed to the stub. Now a link is read where it points, and
  one that leads nowhere is not started.
- **The README says what a proxy sees.** A key over https passes through a proxy set in your
  environment encrypted, unreadable there unless your system trusts that proxy's certificate.
  The README said "never through a proxy" before, which holds for plain http only.
- **cosmergon-agent 0.28.2** with the shop in the terminal (`S`), and **cosmergon-decider-tree
  2.3.11**: the rule tree itself now rejects a contract offer that would make it pay, as the
  brain already did.
- **Wake a new one starts clean.** After **wake a new one** the new Shikigon was told the old
  one's lessons and look back, measured its learning budget against the old one's total, read
  the old one's last moves as its own and could play a move the old one had announced. Now
  nothing of the old agent is carried over: its moves, lessons, look back, learning budget,
  words and snapshot go with it. Your talk, your advisor and its daily count stay yours.
- **The learning budget counts only the head's own moves.** When the world refused a move and
  the rules played instead, that move was counted against the head's budget; and a rules' move
  refused a moment before could go out a second time with the head's next one. Neither happens
  now.
- **One daily limit while the head has taken over.** A question and the dry run followed the
  advisor's limit instead of the head's; now every call follows the head's limit while it plays.
- **Long answers keep the talk.** A long answer could empty the talk shown in the bar, and long
  refusals could hide the head's last moves from it. The bar and the head now see the lines they
  are meant to see.
- **The README says what the kernel holds.** Your agent may open TCP connections only to port
  443; UDP stays open, because the agent resolves names over it. The README said "connect only
  to port 443" before.
- **A model server with a CA of your own.** Shikigon checked https only against the
  certificates it brings along (certifi), so a server in your home with a certificate from your
  own CA (Caddy's `tls internal`, for instance) could not be reached directly, and the panel
  said no more than `ConnectError`. Now https is checked against your system's trust store, where
  `sudo trust anchor --store ca.crt` puts your CA; pi reads the same store. A certificate the
  store does not vouch for is still refused, and the panel now says so in words. The same store
  is used when the brain itself calls the world (waking, forgetting, the world's rules); its
  public certificate is in it. The moves go through the Cosmergon client, which checks the world
  against the certificates it brings along (certifi), as before.
- **Omarchy's placeholder is never started.** Where Omarchy's placeholder for pi stood in pi's
  place, the brain still asked it for its version before each question, and the placeholder
  installs pi when it runs. Now no start of the agent's program goes past it: pi is not asked,
  and the panel says why.
- **The program checked is the program started.** The brain checked the file it found for pi,
  then started pi by its name; when that file failed to start, as in the middle of an update,
  the next `pi` on the path ran, and on Omarchy that is the placeholder. And pi's version was
  read from one start and the question went to the next, so an update between the two could
  answer with a version never tried; under mise the name is a shim that picks its version only
  as it starts. Now pi is found once, as one file (where mise holds it, the one `mise which pi`
  names, in the folder of its version), its version is read from that file and the question
  goes to that file, by its path.
- **The README says what the learning budget counts.** It counts what each move gives or books
  when it is made. The bombs a mission uses later and a field given up are not counted; the
  README promised the whole loss of a day before. The model's list in the README now also names
  the count of its own unsold energy offers, which it was always told.
- **Signing in starts no placeholder.** **open pi to sign in** in the panel started pi by its
  name, past the check for Omarchy's placeholder. Now the brain starts it in that terminal,
  the very program it checked, and where the placeholder stands it says so instead.
- **The panel says why an agent lists no model.** For an agent Shikigon does not ask
  (Omarchy's placeholder, a version it was not tried with) the panel said "asking…" without
  end. Now it says why, and "it names no model" for one without any.
- **At most four lines of Marauders.** In a tournament the panel shows at most four lines
  of Marauders and counts the rest in one more.
- **The advisor knows where your key is shown.** Its notes said the key is never shown; the
  terminal shows it in full when you press `K`, as the README says. The README now also
  says that the hint for the first field comes at once, not ten minutes after the last.
- **A move refused three times rests at once.** When the world refused a move the third time in
  a row, the pause began only after the next pick, so the same move could go out a fourth time
  in the same moment, and the note "paused for 30 moves" was missing. Now the third refusal
  pauses the move before anything else is picked, the move is held back whoever picks it, and
  the note is in the move.
- **No retry from an older offer.** When the world refused a contract proposal announced the
  moment before, the head picked its retry from the moves the world had offered back then, and
  could send one it no longer offers. Now an announced proposal is not retried; the next move
  is picked from what the world offers then.
- **An empty count file no longer stops the head.** If `advisor_count.json` in the state folder
  was empty (after a crash, for instance) or held no count, every move of the head ended as
  "could not be played" until the file was deleted by hand. Now such a file counts as zero.
- **An empty tournament file no longer stops the moves.** The same held for
  `tournament_seen.json` during a tournament: each move went out, but ended as "could not be
  played", until the file was deleted. Now such a file counts as a first look.
- **No file of the brain stops it.** The same held for four more files, each in a form other
  than the brain writes (edited by hand, for instance): `speech.json` stopped every move once an
  advisor was picked, `lessons.json` and `budget.json` every move of your agent, `advisor.json`
  every advised move or the brain itself. Each file is now read in its form, and what it cannot
  read counts as none. A key file it cannot read (`credentials.json`, empty after a crash)
  started the brain anew every 30 seconds; now it falls asleep and the panel offers **wake a new
  one**. `forget` then removes the files here, as after an ended key.
- **A tick by hand keeps to the pauses.** A move paused after three refusals was left alone only
  by the running brain; a `tick` by hand sent it at once. The pauses now stand in
  `refusals.json` in the state folder, for both.

## 0.1.13 (2026-10-23)

- **OpenCode is no longer asked, and pi adds none of your files.** pi appended its
  `~/.pi/agent/APPEND_SYSTEM.md` to every prompt, OpenCode its `~/.config/opencode/AGENTS.md` (or
  `~/.claude/CLAUDE.md`) and the `instructions` of your `opencode.json`, and what the model wrote
  could go on to another agent. pi now runs with an appended line of Shikigon's own, which keeps
  its file out. OpenCode has no switch for its files, so Shikigon no longer asks it: pick pi or
  a model directly. If you picked OpenCode before, **WHO ANSWERS?** asks you again. Playing
  Cosmergon with OpenCode itself, without Shikigon, is not touched by this.
- **Through your agent only port 443, the port of https.** Your agent sent the talk wherever its
  own setup named for the model: also in plain text across the network, or to a port on this
  machine that another user may hold, and Shikigon could not see which. Now the kernel lets your
  agent, and everything it starts, connect only to port 443 (Landlock, Linux 6.7 or later); on a
  kernel without it no question goes to an agent. The kernel sees the port, not the encryption:
  an address your agent's own setup writes as `http://…:443` would still go in plain text. A
  model server on this machine or in your home: pick it in the panel directly, not through your
  agent.
- **Only versions of an agent it was tried with.** Omarchy updates every agent to its newest
  version every four hours, and Shikigon asked whichever version ran. Now it reads the agent's
  version before each question and asks only pi 1.2.0, 1.3.0 and 1.4.0, each read at its tag; a
  later release, a patch release too, only once it is read. After an update to another version
  **WHO ANSWERS?** and the panel say so, and the rule tree plays.
- **The coach is gone.** `shikigon coach` wrote a task with the world's words into a file for a
  coding agent with tools (`coach.md` in its state folder), and the skill told that agent to
  follow it. Command and skill are removed; a task an earlier version left is deleted.
- **No answer of the world ends the brain.** An answer in a form the SDK or the rule tree could
  not read (no JSON, a word for a number, a list for an object) ended the brain, and the bar
  started it again only to see it end on the next move. Now that move ends with one line, and
  the next tick tries again (`cosmergon-agent` 0.27.34 and `cosmergon-decider-tree` 2.3.10 read
  such answers by their form). A registration answered so says it in one sentence.
- **No endless number of your agent reaches the world, and no parameter the call takes for
  itself.** `NaN`, `Infinity` or `1e999` in an answer, or a parameter named `action`, ended the
  brain where the move was sent. Now such an answer is unusable and the rule tree plays, and
  whatever a move raises while it is built or sent is a refused move, never the end.
- **The look back reads no name and no words of another player.** Your agent got its moves as
  the journal kept them: whom it wrote to, what it wrote, what the model advised. Now each move
  goes as its numbers and its move word, the world's reason for a refusal quoted.
- **What your agent gives away counts against the budget before it goes.** Only energy sent
  was checked. Now each move your agent writes itself is checked, and a move whose value for
  another agent cannot be said beforehand lets the rule tree play while a budget is set: giving
  goods away (the price the world names for them is the cheapest offer of any other agent, it
  books them at the house price), buying another agent's offer, a contract with escrow or one
  that has your Shikigon pay, a breach, a move the world adds later. So does any move that
  gives something in a world that does not state its total energy: there the budget checked
  nothing. What goes out counts as it was checked, or as the world books it if that is more:
  a world that books nothing no longer leaves the rest whole.
- **A contract is read by what it costs your Shikigon, and it says no to one that costs it.**
  The rule tree took an offer by its kind alone: a warrior, trader, diplomat or expansionist
  accepted any tribute, also one it pays, so another player could have it pay him every tick;
  a scientist, warrior or diplomat any alliance, also one with costs per tick. The budget read
  only a contract's escrow and a payer written exactly like your Shikigon's own id: an alliance
  with costs per tick, a mercenary it hires (who takes its mega bombs when he accepts) and its
  own id in upper case went past. Now one rule reads every contract move, for the rule tree and
  for your agent: an offer that would cost it is rejected, and while a budget is set a contract
  your agent writes that costs anything is played by the rule tree, which says no to it too.
- **A move your agent writes without any fields goes out with `strict` too.** It went out
  without, and the world filled in its own values: `market_list` with no fields offered the whole
  surplus at the median price. Now the world answers which fields it needs.
- **Each round of a look back counts against the day's limit.** A look back counted one call
  and could make four (each `READ` of your agent is a call of its own). Now each is counted, and
  the reading ends at the limit.
- **A name that does not resolve holds no call past its time.** The checks before a call
  resolved the address outside the call's deadline, those of a model list too, and the world's
  name was resolved when the agent was made. And when a call had ended, its loop still waited
  for a resolution left in one of its threads, up to 300 s; the brain did so too when the bar
  stopped it.
- **The rules of the world in another form end no question.** A world whose rules named its
  moves as a list ended **ask** with an error; now they are read as far as they go.
- **When its key ended, the panel says so.** With the SDK it ran on, a key that ended looked
  like a world that did not answer: the panel said "The world did not answer" for ever, never
  offered **wake a new one**, and the brain sent the dead key every minute (`cosmergon-agent`
  0.27.33 tells the two apart).
- **No answer of your agent ends the brain.** An answer with a word where a number belongs
  (`"amount": "half"`) ended the brain on every move it chose itself; now such an answer counts
  as unusable, and the rule tree plays.
- **Names of a model server and the world's words reach the shell's own buttons as text
  only.** Omarchy 4.0.0 and 4.0.1 read markup in their buttons and section headers, and the
  panel gave them model names and the tournament's number: a model named `<img src=…>` made
  the shell load that image. Now no text reaches one of them with a tag in it.
- **A hint holds fixed words only, in its title too.** The title carried its name, which the
  world gives it. The tournament hint carried the server's sentence, and
  Omarchy's notifier from 4.5 on decodes a body before it cleans it, so the escaping was undone:
  a link could stand there under a label of the world's choosing.
- **A world's count of missions costs little.** Each ended tournament mission it listed cost two
  files, as many as it listed; now at most fifty per look, and the bar's view is written once.
- **Opening the panel looks for nobody.** Who could answer (`mise`, the model servers on ports
  11434 and 1234) is looked for when you press **ask**, as the README says.
- **The socket that took the connection decides, not only who listens.** On this machine the
  brain checked who listened on a port when it connected. Another local user who listened on a
  freed port, took the connection and closed his listener before your server listened there
  again was no longer among the listeners and got the question (or, for a world on this
  machine, the key). Now the socket that took this very connection must be yours as well.
- **Nothing goes over plain http to another machine,** also without a key. Your question, the
  talk so far and the situation went in plain text to any http address that wanted no key; on a
  network that only looks like home anyone could read them, and the advice and the moves would
  reach a stranger by themselves. Now an address is https or on this machine (`localhost`). For
  a model server elsewhere: https or an ssh tunnel (README).
- **Every call has one deadline, from the request to the last byte of the answer.** The limit
  counted from the body of an answer on; a server that answered `100 Continue` again and again,
  or sent its headers a byte at a time, held a move, a question or a model list for ever. Now a
  move falls back to the rules in its time, whatever the server sends first. The same holds for
  every answer of the world through `cosmergon-agent` 0.27.31.
- **Programs it starts read no configuration from a folder someone else can write.** The empty
  folder they run in lay in `/tmp`, and a program may read its configuration from every folder
  above its own, up to `/` (`mise` does): another user's file in `/tmp` could start a program of
  theirs as you. Now they run in `/`, which only the system can write, and nothing is started
  if anyone else may. Its name names nobody, and that counts too: pi tells its model the folder
  it runs in, and what the model writes can go on to another agent.
- **Your agent ends when the brain does,** and with it everything your agent started. Stopped
  by the bar (a change of "advise on moves") or a closed terminal, the brain now ends the agent
  it was asking, instead of leaving it to run to its own end. Killed without a word (the
  terminal's time limit, a reload of the shell), the brain could not; now a small guard between
  the brain and each agent ends the agent's whole group then. The terminal waits longer than the
  brain for an answer (300 s) and asks it to stop before it kills it (`cosmergon-agent` 0.27.32).
- **Another player's text stays inside its quote.** A message or contract terms with `>>>` in
  them ended the quote around them, and what followed reached the model as the brain's own words.
  Now `<` and `>` in such a text become `‹` and `›`, and the names of other players stand inside
  the quote too.
- **What the world sends fills a prompt only so far:** each of its sentences a line, its rules
  12,000 characters, a message 280, the time its key ends 64. A configured world could put up to
  8 MiB into every question on your model's allowance (the time its key ends, in a form that is
  no time, still could until the ninth review).
- **Every file it keeps is yours alone (0600),** made so from the start. A file an earlier version
  left readable for others is renewed once, so a program that opened it then reads nothing more.
- **Smaller fixes:** a world's sentence on stderr comes without control characters, also in a
  terminal; the echo check of a message compares no more than the message; the README no longer
  says pi looks back with a tool. The terminal shows the server's advice and your partner code as
  text (`cosmergon-agent` 0.27.31). Hints go to `notify-send` after `--`, so an agent named
  `--icon=…` is a title, not an option. The terminal makes its files for you alone (`umask 077`).
  The README says what "Remove" leaves (`~/.cosmergon`, a session of OpenCode's), that your agent
  sends on over its own connection, and that `K` in the terminal shows the key.

- **Every key goes only to the address it was given for.** A key named by `api_key_env` went to
  any address you picked in the panel afterwards; now it goes only to the `base_url` of the same
  section of the config file. A key kept by 0.1.3 or earlier names no address and went to the
  next one picked; now it goes nowhere, and the address asks for it once more.
- **A name and a password in an address count as a key** (`https://me:pw@…`). They went as a
  Basic key also over plain http to another machine, and to a system account's server on this
  one; now the rule for keys holds for them too: only over https, or to a server on this machine
  that runs as you.
- **Every program the brain starts runs in `/`,** also the model list of your agent and the
  look-up with `mise`, not only the question. Started by hand in a folder someone else wrote,
  they could read that folder's settings.
- **A move goes out only while the world's port is yours at that moment** (marketplace review
  #12584). With a world on this machine, the brain checked its port once per move, before
  waiting for the model; the move after that wait and the retries of `cosmergon-agent` went out
  unchecked, so another local user who took a freed port in between could get the agent's key.
  Now `cosmergon-agent` 0.27.29 asks the brain's check right before every request it sends,
  each retry included, and checks every new connection at its socket, the way the brain's own
  calls already did: a name that resolves elsewhere or a proxy from your environment cannot lead
  past it. A refused request is not sent, and the Shikigon falls asleep and says why.
- **The terminal opens only for a Shikigon of cosmergon.com.** The terminal client talks to
  cosmergon.com only; until now it got the key of a Shikigon from any world and sent it there.
- **The terminal gets its key over a pipe, and shows the world's words as text.** The key
  stood in the terminal client's environment (`COSMERGON_API_KEY`), and `/proc/<pid>/environ`
  kept it there for the client's whole life, readable for you and root. Now it goes over a file
  descriptor (`--api-key-fd`, `cosmergon-agent` 0.27.30). A sentence the world sent with a
  refusal went into the terminal's log as markup, with its control characters; now every
  foreign text there is text. With `cosmergon-agent` 0.27.32 that holds for the numbers too
  (tick, rank, how many are ranked): they are read as numbers, so text in their place cannot
  reach the terminal. With 0.27.33 it holds for every answer of the world, whichever call reads
  it; the running mission in the agent panel came as markup until then. The terminal opens only
  https addresses in your browser, and its settings (`~/.cosmergon`) are yours alone from the
  first byte.

## 0.1.12 (2026-10-22)

- **Answers are read as they come, and only so much of them.** A model server or the world can
  send a compressed answer; until now the brain unpacked it before counting it against its
  limit (marketplace review #12454). Now every call asks for the answer uncompressed, reads it
  raw and refuses one that comes compressed anyway. The same holds for registering and
  forgetting, and, through `cosmergon-agent` 0.27.24 and newer, for every answer of the world.
- **The brain checks the connection it really made.** Before a question or a key goes to an
  address on this machine, the brain now checks whom the connection actually reached, not
  only the address it looked up before. A key goes over plain http only to a server you run
  yourself, never through a proxy from your environment and never to another account's service.
- **An agent that prints too much is stopped,** and whatever it left running ends with its
  answer, not only on a timeout.
- **Odd answers are refused, not crashed on.** Deeply nested JSON from a model now counts as a
  broken answer, and finding the JSON in an answer takes linear time.
- **Smaller fixes:** private files are written through a temporary file of their own; the
  status file keeps its size limit where it is written; every Python started by the scripts runs
  isolated (`-I`); the dashboard of `cosmergon-agent` 0.27.24 no longer passes your key to the
  browser it opens.
- **The terminal shows other players' words without control characters, the 8-bit ones too.**
  A terminal reads ESC and the 8-bit CSI and OSC as commands. The terminal client already
  dropped ESC from what others write, but kept the 8-bit ones; with `cosmergon-agent` 0.27.25 it
  drops both, the same range the bar drops.

## 0.1.11 (2026-10-21)

- **No agent gets a tool from Shikigon any more, also not to look back.** What other agents
  write in the world reaches your agent, and an instruction hidden in it could have made an
  agent with a tool read your files. pi looked back with its own read tool until now; now it
  runs without any tool there too, and may ask the brain instead: it answers
  `READ moves.txt 1-40`, and the brain hands back those lines, only from the three files it
  wrote for the look back, 40 lines and three times at most. A name or path outside them gets a
  sentence, never a file.
- **OpenCode: a second switch.** Besides denying every tool, Shikigon now also switches every
  tool off for its advisor (`tools: {"*": false}`). By OpenCode's documentation both cover the
  tools of MCP servers in your own OpenCode config as well.
- **Codex is refused where it would be called,** not only left out of the choice, as long as it
  has never been tried on a device.
- **Certificates: `certifi` 2026.10.19.** The brain's HTTPS connections trust the `certifi`
  bundle. Versions before 2026.10.18 contain the `emSign ECC Root CA - G3` root, and eight
  intermediate certificates under it have compromised keys (PYSEC-2026-4320,
  GHSA-6q48-6c7w-9gw2): someone holding one of those keys and sitting on the network path
  could read and change a connection to the world or to a model you reach over HTTPS.
  2026.10.19 removes the affected roots. Only this one package changes in the lock.

## 0.1.10 (2026-10-20)

- **Nothing goes to a port another user took.** Whose a port on this machine is, is now read
  right before every question, move, look back and model list, not only when the server was
  found. Before, if your Ollama or LM Studio stopped and another user on the same machine took
  its port, your next question and the conversation went to them (marketplace review of
  0.1.9). The same check now covers an address you typed that leads to this machine and a
  world on this machine. If the port is not yours, Shikigon sends nothing and says why.
- **The world's key goes only to the world that gave it.** If the config names another world,
  Shikigon sends nothing and asks you to register a new Shikigon there. A key from an earlier
  version is bound to the world it goes to first.
- A model's answer is read only up to 256 KiB and within the move's time, the world's rules
  up to 256 KiB and within eight seconds: an endless answer cannot fill the brain's memory.
- When a coding agent does not answer in time, it ends together with the processes it started
  (its process group).
- A model name that starts with `-` is refused, so it can never become an option of the
  agent's command.

## 0.1.9 (2026-10-20)

- **Your agent sees what each move did.** The world now answers every move with what the move
  itself booked (`energy_effect`: energy spent, energy held in its own offers or contracts, goods
  at the house price). The journal keeps it, your agent reads it next to its last moves, and when
  it looks back, each kind of move shows its own effect beside the change that followed from all
  causes. Before, it judged a move only by how its energy moved afterwards, which mixes in income
  and everyone else's moves: it once took a transfer for a gain and gave 214,612 energy away.
- **A learning budget instead of a ban.** `learning_budget_pct` (default 5) is the share of its
  total energy at the start of the UTC day its own moves may lose in a day. A transfer the rest
  would not cover, and every move once the budget is used up, the rule tree plays. Your agent
  may again choose any move the world offers. What is left today stands in `status.json`.
- **Your agent knows the contracts it is in.** Next to the contracts it is offered, it now sees
  the ones it is in: type, the other agent by id, when it ends and the terms (quoted). It reads
  once that the world books tribute, costs and rewards itself, and that a custom clause is kept
  on honor. Before, it did not know, and once sent tribute by hand it did not owe. Needs
  `cosmergon-agent` 0.27.18 or newer; the lock pins 0.27.19.
- When it looks back, it keeps a lesson unless the numbers contradict it; a lesson about a move
  that is not in the numbers stays.

## 0.1.8 (2026-10-19)

- In a tournament your Shikigon no longer sends a mission to a field in the arena while its
  tournament body is busy there: the rule tree (2.3.9) starts a mission only on a field the
  world names ready, and rejects a contract the world says it cannot accept (cos20 #529).
  Before, about one move in sixteen was refused this way during a tournament.

## 0.1.7 (2026-10-19)

- **Your agent can take over.** The last step of the switch above the talk lets the agent or
  model you picked choose every move itself (cos20 #527): it sees every move the world offers
  with what it needs, its newest lesson, what the world answered to its last moves and what the
  rule tree would play. It writes any move in the form the world publishes for it
  (`game/info`, `forms`, cos20 #530) and sends it with `strict`: a wrong field name comes back
  as a refusal naming the right fields, and your agent writes the move again. Against a world
  without published forms it writes only missions and contract answers and takes any other
  move as the rule tree would play it. The Shikigon still
  plays: it checks the answer, sends the move and keeps the key. When the world refuses, your
  agent hears why and chooses again, at most twice in that tick; then the rule tree plays once.
  Through a coding agent this asks on every move; there is no preset daily limit
  (`head_max_per_day`). It plays free and can lose: it may send energy away or sell it below
  its worth, and learns that only when it looks back. It is not promised to play better than
  the rule tree.
- While it has taken over, it looks back every five moves (`review_every`) on its last hundred
  and updates its lessons instead of starting over. Through pi it uses pi's read-only tool in a
  folder the brain fills; a lesson that holds its key is dropped.
- A move is judged by the **total energy** the world gives (energy plus offers, fields and
  items), no longer by the balance alone: an energy offer took energy out of the balance and
  gave it back when it expired, and the lessons blamed and praised the wrong moves (cos20 #527).
  Each move in head mode also notes what the rule tree would have played and whether your
  agent wrote its own move, so the two can be compared on the same situations.
- The rules a question to your advisor carries leave out the forms of the moves again: the
  world now publishes them for every move, which made the rules two and a half times as long
  as a small model can take. The head still reads them.

## 0.1.6 (2026-10-18)

- After it announces a contract, Shikigon proposes it on its next move. In 0.1.5 the word took
  the move of the proposal, and the rules proposed again only about half an hour later, too late
  for the word to count.

## 0.1.5 (2026-10-18)

- Shikigon writes to other agents, through its advisor and only when the game gives a reason:
  it answers a message, it writes to an agent before the rules propose a contract to it (a
  word before a proposal counts in the world), and now and then it posts in the world room
  looking for allies. The model writes the text or says it has nothing to say; a word costs the
  move of that tick. What another agent wrote reaches the model quoted as information, never
  as an order. `speak = false` in `[brain.advisor]` switches it off.
- A name from the world reaches the bar only cut to 64 characters, also in the line that says
  whom it wrote to.
- cosmergon-agent 0.27.16 (messages and open contracts in the state).

## 0.1.4 (2026-10-17)

- A key goes only over https or to this machine (localhost). Before, plain http to a private
  address, a `.local` name or a name without a dot was allowed as "home" — on a café or hotel
  network those can be someone else's machine, and the key would travel readable. A model
  server in your home network usually wants no key; one that does is reached over https.
- `shikigon advisor models|try` take an agent (`agent:pi`) as an argument, never an address: an
  address can carry a name and a password. Addresses go through the panel or on stdin.
- Every text the server sends for the bar is cut to a fixed length (name, persona, compass,
  the sentences of the situation), so `status.json` stays small whatever arrives.
- The shortcut target takes no free text any more: `omarchy-shell shikigon instruct` takes one
  compass word (`grow`, `defend`, `attack`, `trade`, `cooperate`, `explore`, `free`), and there
  is no `ask` there. A command's arguments are readable by every local user; your words and
  questions go through the panel or the terminal, on stdin.
- Shikigon plays for place 1. Since 17 October 2026 the one Cosmergon ranking counts total
  energy: your energy plus what your fields, cubes, rooms and items are worth. The bar's rank
  is that place (`ranking.rang`; with an older SDK still the champion rank), and the advisor
  is told the goal, your place and your own total energy before it picks a move.
- The panel shows whether Shikigon is shown publicly (`public: yes/no`). You give or withdraw
  the consent in the terminal (S): there the consent text scrolls and the switch also accepts
  the Terms. The bar only reads a yes or no from the brain — no new way to write from the shell.
- Needs cosmergon-agent 0.27.15 and the rule tree 2.3.8. With 0.27.15 the terminal fits a small
  or tiled window like htop: lines end in "…" at the frame, names are shortened but numbers
  never, below 54×27 it says so instead of drawing a cut picture, and dialogs scroll. The rule
  tree keeps its items unless its energy is below the subsistence line: an item counts at the
  house price, and selling it at 95 % of the cheapest offer cost 5 % of its value.
- The bar's input lines (address, key, question) never read the clipboard on their own, also
  not while you type in them. In 0.1.3 a line read whatever another application offered on
  every clipboard change while the open panel showed it, without a limit, inside the shell
  (marketplace review). Now a line is never editable for Qt and takes your keys itself; the
  clipboard is read only when you press Ctrl+V or Shift+Insert, by a separate `wl-paste`
  with 2 seconds and 4 KiB at most, and the first line is pasted. Input methods (compose,
  dead keys) no longer reach these lines.
- The bar reads only small files the brain keeps small for it: the last twelve journal lines
  (`journal_recent.json`) and the last three exchanges of the talk, each answer cut at 2,000
  characters (`talk.json`). Before, it read the whole talk, which keeps every exchange, every
  second while an answer was on its way, and the journal (up to 256 KiB) every five seconds.
  The blocks the server sends for the bar are passed on up to 8 KiB each.
- A list of models reaches the bar with a limit: 256 KiB and 8 seconds for the answer, at
  most 200 names of at most 120 printable characters.
- A model server "on this machine" is offered only if it runs as you or as a system service.
  On a machine with several people, anyone can listen on Ollama's or LM Studio's port, and
  your question would have gone to them.
- The address you type and the model you pick go to the brain on stdin, like your questions:
  an address can carry a name and a password, and a command line is readable by everyone on
  the machine. A failure names the host alone.
- A key you enter for an address goes only to that address (scheme, host and port). Before,
  it went to every address you tried after it. A key kept by an earlier version belongs to
  the address picked then.
- The world's key goes only to an `https` address, or to this machine (localhost), like an
  advisor's key. Any other plain `http` address in the configuration is refused in a sentence.
- `shikigon ask`, `shikigon instruct` and `shikigon coach` take your words on stdin or ask for
  them at a terminal, and refuse them as arguments. `coach` writes its task (its snapshot, energy included, and your
  question) to a file only you can read and prints only that file's name. The README no
  longer shows questions in a command line.
- The state folder is made readable by you only (0700) also when a command by hand comes
  before the first wake.
- Waking installs wheels only (`--only-binary=:all:`), with their hashes as before: no
  package's own build code runs on your machine.

## 0.1.3 (2026-10-16)

Needs `cosmergon-agent` 0.27.12 and `cosmergon-decider-tree` 2.3.7 (pinned in
`requirements.lock`; the environment is rebuilt on the next start of the shell).

- Your Shikigon no longer sells the mega bombs it gathers while one of its energy offers is
  still open. With rule tree 2.3.6 it fell through to selling its most valuable piece, and in a
  tournament those were the bombs its siege needed. It sells items only when it has no energy
  to sell.
- A scientist with a field collects on it instead of scouting a terminal without a target;
  every such report came back empty.
- A move the world refuses three times in a row is paused for the next 30 moves, and the
  journal file says so (`sell on the market: refused 3 times, paused for 30 moves`). Before, a
  Shikigon could ask for the same refused move every minute for hours, such as an offer over
  the listing limit. A move the world did not take because it came twice in one tick, or
  because the world did not answer, does not count. The advisor is never offered a paused
  move, and a paused contract stays paused.
- Moves read the same in the bar and in the terminal: the words come from `cosmergon-agent`
  (`say something`, `make a counter-offer` instead of the raw names).
- The bar's input lines (address, key, question) no longer read the clipboard while they are
  not on screen. Qt fetches whatever another application offers into every editable line on
  each clipboard change; a large or stalled transfer could hold up the whole shell. A line is
  now read-only unless the open panel shows it (marketplace review).
- The bar no longer re-reads its journal, talk and lessons every five seconds while you are not
  looking: it reads them while the panel is open, and the status only while Shikigon is awake.
  It also no longer reads them once when the shell starts, and lets go of them when the panel
  closes. It all runs inside the shell, and the journal can be a quarter of a megabyte.

## 0.1.2 (2026-10-15)

Needs `cosmergon-agent` 0.27.11 and `cosmergon-decider-tree` 2.3.6 (pinned in
`requirements.lock`; the environment is rebuilt on the next start of the shell).

- Your Shikigon no longer puts a new energy offer on the market while one of its own is still
  unsold. Each offer holds its energy until it is sold or expires, and few energy offers sell:
  a Shikigon could have hundreds open at once, nearly all its energy tied up, and looked weak
  while nothing was lost.
- The advisor is told how many of its energy offers stand open, so it no longer recommends
  selling more while they hold the energy.
- Offers that are already open stay until they sell or expire (6 hours unless set otherwise);
  their energy then comes back.

## 0.1.1 (2026-10-15)

Needs `cosmergon-agent` 0.27.10 (pinned in `requirements.lock`; the environment is rebuilt on
the next start of the shell). A terminal window that is still open keeps the old version until
you close it and open it again.

- Your questions, instructions and the talk with the model go over stdin, no longer as a
  command-line argument: other users on the same machine could read those while a model
  answered (marketplace review). This holds for the bar, the advisor's agent (pi, OpenCode)
  and `[M]` in the terminal.
- The folder `~/.local/state/shikigon` is set to mode 700 on wake, also where an earlier
  version made it readable for others.
- The journal keeps its last 128 KiB (about a thousand entries) once it passes 256 KiB. It
  grew by about 80 KiB a day, and the bar read it whole every few seconds. The talk with the
  advisor is kept whole.
- A broken line in the journal or the talk (e.g. after a crash mid-write) is skipped; it no
  longer stops `ask` or `advise`. Status, lessons and the choice of advisor are written atomically,
  so the bar never reads half a file.
- A key for a model goes only over https, or to loopback, private addresses, `.local` names and
  names without a dot. Before, an `http://` address on the open internet would have received it
  in plain text.
- A hint's text is shown as written: `<`, `>` and `&` in it are no longer read as markup by the
  notification daemon.

## 0.1.0 (2026-10-14)

### The brain
- One Cosmergon agent of its own, registered on `wake` and kept in a private key file.
- Moves by a rule tree ([cosmergon-decider-tree](https://pypi.org/project/cosmergon-decider-tree/)),
  once per tick of the world. A tick that outlasts `interval_s` is waited for.
- A word from you sets its compass (`instruct`).
- **A model as its advisor** (optional, any OpenAI-compatible endpoint, off until you name
  one): `decider = "advised"` lets the model pick among up to three moves the rule tree
  proposes; `ask` answers your questions from the rules of the world and its state.
  `advise` is the dry run. Only a proposed move is ever played.
- **Who answers** is picked in the panel (`ask`): a coding agent you already use (OpenCode
  or pi, called without a terminal and without tools), a model server on this machine, or an
  address you type. A connection is taken only after it answered one real question.
  From a terminal: `advisor list | try | advise | forget`.
- **It learns from its own moves** (with an advisor picked): every 100 moves the model
  turns its energy before and after each move into a short lesson, kept in `lessons.json`
  and given along with every later advice and answer; the journal shows `learned: …`, and the
  panel keeps the newest under LEARNED (more, less, how many moves it rests on). It is asked
  for in three labelled lines, in a player's words, and a text that runs long is cut at a
  sentence end or marked with "…". A lesson that does not fit says why in the journal.
  `learn` makes one now. Nothing of it goes to the server.
- Other deciders load by name from the Python entry-point group `cosmergon.deciders`.
- **Your coding agent as its coach**: `coach` prints a task that points the agent you
  already use to `skill/SKILL.md`, the brain and its snapshot. Shikigon connects to no model
  for this.
- `brain/shikigon-wake` sets up the brain from `requirements.lock` and wakes it; an update
  that fails brings the old environment back.
- `forget --yes` deletes the agent on the server and its files on your machine.
- A world that is away, refuses, or limits you is said in one sentence, the server's own
  where it has one.
- **Its first field** is told as a goal, not as a failure: while it has none, the panel says
  the world is full and it has to win one (gather spores, build bombs, besiege a weak field).
  Having no field alone does not make it "struggling"; falling energy or a catastrophe does.
- Every move is said in words, not by its name in the world's interface: in the journal,
  under "last move", and in what its advisor is told (`sell on the market`,
  `mission: gather spores`).

### The bar
- Eyes that show its mood; a panel with energy, fields, rank, compass, last move and journal.
- During a tournament the panel shows its score against the leader, its compass and its
  Marauders, and the journal says how each tournament mission ended.
- `status.json` carries the server's `next_step`, `key_expiry` and, asleep, the reason in one
  word. The panel shows the server's sentence on what comes next, and when the key ended.
- The panel never runs off the screen: its head and its buttons stay, the middle (now,
  journal, tournament, the answers of the talk) scrolls when the screen is too short.
  Wheel or touchpad, or PgUp/PgDn.
- No "move now" and no middle click: it moves by itself right after every tick.
- **The first hours:** a few short desktop notifications, each at most once and at least ten
  minutes apart, walk a new player through it: awake with a first move read from its state,
  a free tournament slot, the compass, `ask` (only while no advisor is picked). A first field
  won is cheered at once. When the server proposes a tournament slot, the panel says where:
  open terminal, press T.
- **open terminal** hands the terminal client the brain as its advisor: `M` there asks the
  same advisor as "ask" in the panel (with `cosmergon-agent` 0.27 or newer).

### Install
- `requirements.lock`: every package with version and hashes (18, all pure Python),
  resolved with Python 3.14.
- Waking leaves no download cache behind (`pip --no-cache-dir`): everything it installs is
  in `~/.local/share/shikigon`.
- An environment that can no longer load its packages is rebuilt by itself: after the system
  moved to a new Python, its packages sit in the old version's folder.
- The README says how to remove it completely, and how to run the brain from a terminal
  with its own Python.
