# Dulu

A digital adaptation of **Dulu**, a traditional Ugandan children's game in which
players flick round seeds (dulu) into a small hole in the ground and at each
other's seeds. Play against a friend on one computer, or against the computer.
The seeds are candlenuts (*Aleurites moluccanus*), in Luganda
*kabakanjagala*; the game shows real candlenut photos for the seeds. Two players share one computer and one mouse.

Game Development final examination project, Option A (childhood game adaptation).
Version: Milestone 11 (difficulty levels, match stats, named grounds), December 2026.

## Tools and versions
- Python 3.10 or newer (developed and tested with Python 3.13)
- pygame-ce 2.5 (pygame Community Edition)
- Visual Studio Code with the Python extension
- PyInstaller (only to build the stand-alone Windows program)

## How to run

### Option 1: from the source code (Windows)
1. Install Python from https://www.python.org (tick "Add python.exe to PATH").
2. Open this folder in VS Code (File > Open Folder).
3. Open a terminal (Terminal > New Terminal) and type:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python main.py
   ```
   (macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`)

### Option 2: build a stand-alone Windows program
Double-click `build_windows.bat` (needs Python installed, as above). It
creates `dist\Dulu.exe`, which runs on any Windows PC without Python: copy it
to the presentation computer and double-click it.

## How to play
The game opens on the start screen. Choose the target score (**First to 5, 10
or 25 points**; 5 is handy for a quick demonstration), choose **Two players**
or **vs Computer** (and then the computer's level: **Easy**, **Normal** or
**Hard**), pick a **ground** (click the ground button or press G; right-click
goes back), and click **Play**.
**How to play** shows the rules on screen.

- **Flicking:** on your turn, press on YOUR dulu, drag BACK (away from where
  you want it to go) and release. A longer drag gives a harder flick, but a hard
  flick is less accurate: the white cone shows where most shots will go.
- **Opening throw:** each match starts with both players throwing from the
  dashed throwing line (P1 first). The dulu flies over dips and bumps, lands,
  bounces and rolls. Exactly one dulu in the gap: that player starts. Both in
  the gap: throw again. Otherwise the dulu closest to the gap starts. A dulu
  that lands out cannot start and goes back on the line. Each dulu starts the
  match from where it landed.
- **The gap:** roll into the center gap for 1 point. The gap then locks for you.
- **Hits:** once you have been in the gap, hit the other dulu for 1 point; that
  also unlocks the gap. Before you have been in the gap, hits do not count.
- **Turns:** score and you flick again; miss and it is the other player's turn.
- **Palm rule:** after a hit, if the two dulus end up within a palm's width
  (the blue circle), the player who was hit may click to move their dulu
  anywhere inside the line (green = allowed), or press SPACE / right-click to
  leave it.
- **Knocked into the gap:** if the other player hits your dulu into the gap,
  it cannot stay there: you must click to place it somewhere else inside the
  line before play goes on (their hit still scores as usual).
- **Out of bounds:** a dulu whose centre stops outside the line is out. Send
  your own dulu out and you lose. Knock the other dulu out and you win, but only
  once you have been in the gap; before that, it is put back inside the line.
- **Winning:** reach the target score, or knock the other dulu out.
- **The ground:** dips (dark hollows) trap and hide seeds; bumps (light mounds)
  bend shots; the grassy strip along the line slows seeds down. The ground is
  different every match. A dulu close to the line glows red (NEAR THE EDGE!).

### Grounds
Each ground plays differently. The dips and bumps are still placed at random
every match.

| Ground | How it plays |
|---|---|
| School compound | The original, tuned ground: 3 dips, 3 bumps |
| Village path | Bumpy and uneven: 6 small bumps bend shots, grass tufts |
| After the rain | Muddy and slow (30 % more friction); 5 deep, soft dips with puddles |
| Dry season | Hard and fast (22 % less friction); cracked earth, seeds roll far |
| Surprise me | A different ground, chosen at random, every match |

The ground's name is shown under the field during a match. Grounds are
defined in `dulu_game/world/grounds.py`; add one by adding a line to `GROUNDS`.

### Match stats
When a match ends, the game-over screen shows a table for both players:
points, points from the gap, scoring hits, flicks taken, accuracy (share of
flicks that scored) and best streak (most scoring flicks in a row). The better
value is shown in green. The opening throw does not count as a flick.

### Playing against the computer
In **vs Computer** you are P1 and the computer is **CPU**. It thinks for a
moment, shows its aim, then flicks; it also throws, and moves its dulu when a
rule says so. It aims for the gap or for your dulu like a player would, avoids
rolling itself out, and makes human-sized mistakes so it can be beaten.
Choose its level on the start screen. The levels multiply its aim and power
mistakes (`CPU_LEVELS` in `dulu_game/settings.py`): Easy x1.7, Normal x1 (the tuned
`CPU_AIM_ERROR` and `CPU_POWER_ERROR`), Hard x0.5. In 100 simulated
computer-against-computer matches to 5 points, Hard beat Easy 77 times,
Normal beat Easy 66 times and Hard beat Normal 63 times.

### Keys
| Key | Action |
|---|---|
| Mouse | Drag back and release to flick or throw; click buttons |
| G (start screen) | Change the ground (left/right arrows too) |
| H | How to play (pauses the match) |
| M | Sound on/off |
| F11 | Full screen on/off |
| R | New match |
| SPACE / right-click | Leave your dulu where it is (palm rule) |
| Esc | Back to the start screen (on the start screen: quit) |

## Window and full screen
The game starts in full screen. Press **F11** to switch to a normal window,
which can be resized, maximised and minimised like any other window
(minimising during a match pauses it). The game is always drawn at 960 x 640
and scaled to fit, so on wide screens there are dark bars at the sides.
To start in a window instead, set `START_FULLSCREEN = False` in `dulu_game/settings.py`.

## Settings
All tuning values are in `dulu_game/settings.py` (colours are in
`dulu_game/colors.py`), for example:
- `OPENING_GAP_RULE`: what landing in the gap on the opening throw means:
  `"start_only"` (default: only decides who starts), `"entered"` (also counts
  as having been in the gap) or `"point"` (also scores 1 point).
- `TERRAIN_ENABLED = False` for flat ground.
- `USE_PHOTO_SEEDS = False` to draw the seeds instead of using the photos.
- `AIM_WOBBLE`, `EDGE_ROUGH_FRICTION`, `PALM_DISTANCE`: difficulty and balance.

## Tests
Run `python tests/run_tests.py` from this folder. It runs 123 automated test
cases (the rules of every milestone, the opening throw, the menus, match
stats, difficulty levels, grounds, and balance checks) without opening a
window, and prints PASS or FAIL for each. The test cases are grouped by
topic in `tests/check_*.py`; `tests/harness.py` holds the shared helpers
(`check()`, and `press()`, `key()`, `run_until()` to play the game like a
player would).

## Files
The game is in the `dulu_game` package, organised in layers: each layer
only uses the ones below it, and nothing in `presentation/` can change how
the game plays (the automated tests check this).

```
main.py                     starts the game (python main.py)
dulu_game/
  game.py                   Game class: window, game loop, input, match flow
  states.py                 the game's states (screens and match phases)
  options.py                choices made on the start screen
  presentation/             everything the player sees and hears
    renderer.py               draws a match: field, seeds, aiming, scores
    title_screen.py           start screen (options and buttons)
    help_screen.py            How to play (text and drawing)
    game_over_screen.py       winner and match stats table
    background.py             paints the ground, dips, bumps and puddles
    effects.py                floating messages, dust, chips, confetti, shake
    sound.py                  sound effects generated in code
    ui.py                     fonts, text and menu buttons
  logic/                    the rules and the decisions players make
    rules.py                  judge_flick(), palm_rule_applies(), judge_opening()
    player.py                 Player (score, gap status) and MatchStats
    ai.py                     the computer opponent and its levels
  world/                    the physical things on the ground
    dulu.py                   a seed: flick, throw, movement, drawing
    hole.py                   the center gap: slope pull and drop-in rule
    terrain.py                dips, bumps and the rough edge
    grounds.py                the named grounds
    physics.py                seed-on-seed collisions, shared slow-down
  settings.py               every tuning number
  colors.py                 every colour
  resources.py              finds image files (also inside Dulu.exe)
assets/                     candlenut_photo.jpg and the two round seed
                            images cut from it (candlenut_p1/p2.png)
tests/                      run_tests.py, harness.py, check_*.py
tools/make_sprites.py       cuts the seed images from the photo
                            (developer tool; needs Pillow)
docs/screenshots/           screenshots from each milestone
build_windows.bat           builds dist\Dulu.exe and the installer
Dulu.spec, installer.iss    PyInstaller and Inno Setup build settings
```

## Known limitations
- No online play.
- The computer plans its shots as if the ground were flat (it ignores dips and
  bumps, though it does allow for the ground's friction).
- Mouse only (no touch or keyboard aiming).
- The picture keeps its 3:2 shape when scaled, so wide (16:9) screens show
  dark bars at the sides in full screen.
- The stand-alone `.exe` must be built on Windows with `build_windows.bat`;
  it was not tested on the examiner's computer in advance.

## Credits and attribution
- **Game rules:** Dulu is a traditional Ugandan children's game; the rules
  are inherited from the traditional game as the developer played it. The
  digital design, physics, screens and tuning are original to this project.
- **Seed photo:** `assets/candlenut_photo.jpg`. Source: ______________________
  (fill in where the photo came from and its licence, or replace it with your
  own photo of your dulu and run `tools/make_sprites.py`).
- **Other graphics and sound:** all other graphics are drawn in code and all
  sounds are generated in code; no other third-party images, fonts or audio
  files are used (the text uses pygame's built-in default font).
- **Libraries:** pygame-ce (GNU LGPL 2.1), https://pyga.me; PyInstaller
  (GPL 2.0 with a bootloader exception that allows distributing built programs).
- **AI assistance:** Claude (an AI assistant by Anthropic) was used for
  planning, code generation and review, automated testing and balance
  measurements, and drafting documentation. All design decisions were
  reviewed by the developer, who can explain and modify every part of the code.
