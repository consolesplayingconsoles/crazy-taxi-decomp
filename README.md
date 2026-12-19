# Crazy Taxi decomp

![decomp progress](badges/progress.svg?p=100.0&b=100.0&a=83&s=12)

**Explore this decomp project with [Shuriken Explorer](https://consolesplayingconsoles.github.io/dc-shuriken-explorer/) and see the game's models, skeletons, animations, textures, images, sounds, text and side-by-side C and assembly code directly in your browser.**

**A complete decompilation of the Dreamcast Crazy Taxi**. It builds and plays. No issues are known, please report any.

Its sibling is the [Crazy Taxi (NAOMI) decomp](https://github.com/consolesplayingconsoles/crazy-taxi-naomi-decomp), the arcade game, started from this one.

It rebuilds the game's executable byte for byte.
A function is **done** when its C behaves like the original's code: `tools/sim/equiv.py` runs both on test cases and compares
every register and memory write the original makes. The C is not the original's bytes. The game is built from it with the
movable build (`make c`), which compiles the C, lays it out where the original code was, and keeps the original's data and
library code at their addresses. How strong each function's proof is depends on how much of its code the cases run;
[`docs/equivalent.md`](docs/equivalent.md) lists that per function.

_**This is not a traditional, human-idiomatic decompilation.** It is structured and documented for AI consumption,
and its tooling is built for the automation and scale of that paradigm.
If needed, a human-idiomatic rewrite can start from it, as a fork or a new project.
This project constitutes a solid stepping stone for such a target: it contains equivalent C, the asset maps,
the Shuriken Explorer code and asset views, the build pipeline and the author's notes in [docs/engine.md](docs/engine.md)._

**This repository contains no game code or data.** You supply your own disc; [`setup.sh`](setup.sh) generates
everything game-derived on your machine, and `.gitignore` keeps it out of git.

## Tools

The necessary toolset for this decomp is [dc-decomp-kickoff](https://github.com/consolesplayingconsoles/dc-decomp-kickoff)'s, at the version in [`KICKOFF`](KICKOFF). Get it once:

```
git clone --branch "$(cat KICKOFF)" --depth 1 https://github.com/consolesplayingconsoles/dc-decomp-kickoff
cp -R dc-decomp-kickoff/scripts/tools tools
```

## Build and run

You need: your own copy of the disc as a `.gdi` with its track files, Python 3, Docker, and a Katana SDK (its Hitachi
assembler and linker do the build; any folder layout works).
Docker must be running: the first build makes a small tools image and assembles every file (a few minutes). On Linux
x86_64 without Docker, `DC_LOCAL=1` runs the tools through `wibo` instead.

### On the Dreamcast

1. Copy the settings file:

   ```
   cp .env.sample .env
   ```

2. Fill in the values in `.env`.

3. Read your disc and split the executable (once):

   ```
   make setup GDI="path/to/your disc.gdi"
   ```

4. Check the split rebuilds the original byte for byte (ends with `MATCH`):

   ```
   make
   ```

5. Build the game from the C into a copy of your disc:

   ```
   make disc GDI="path/to/your disc.gdi"
   ```

6. Play `build/disc-cbuild/Crazy Taxi (Europe) (En,Ja).gdi` in a Dreamcast emulator, or from a GDEMU SD card on the console.

### Native (x86-64 Linux)

See [port/README.md](port/README.md#to-bring-up-a-game).

## Progress

<!-- progress -->
```
TOTAL TEST COVERAGE           83.0%  the instructions the cases ran, of all instructions, over the 3189 functions that can be C; the 3148 functions that reached the check are measured, the others count 0
FUNCTIONS LEFT  (100.0% complete) 1  of the 3189 functions that can be C (4 with no C form are counted apart)
BYTES LEFT    (100.0% complete) 188  of 529528 bytes of code that can be C
FUNCTIONS                            
  unnamed                         0  functions still called FUN_... (0 of 3411)
  Not written C                   1  188 bytes
  Written C with errors           0  0 bytes
  Not drawn                       0  0 bytes
  Drawn with errors               0  0 bytes
  Checked with errors             0  0 bytes
  No C form                    0.1%  an instruction or a register convention with no C form
  documented                 100.0%  3411 named functions in docs/*.md
SDK                                  
  with C                      96.5%  2057 of 2131
  object code only             3.5%  74 of 2131
  not done                     0.0%  0 of 2131
  no C form                    2.1%  an instruction or a register convention with no C form
  hardware (from total)       25.9%  564 of 2176
GAME ASSETS (EXTRA)                  
  models named                37.1%  1010 of 2723 models: a name, or a named table or collection
  characters named            15.5%  9 of 58 characters (note rules)
  sounds named                 3.1%  22 of 716 sounds (sound rules)
  tables named                14.7%  14 of 95 model tables (table rules)
```
<!-- /progress -->

Updated on every commit by `tools/hooks/pre-commit` (enable once per clone:
`git config core.hooksPath tools/hooks`).

## Examples

Mods built on top of this decomp, running on a real Dreamcast: an Extreme Tux Racer course, Doom's E1M1 and the Pac-Man maze, as playable levels, and Walking Tour on foot.
More pictures, how to build them and their licences are in the [examples README](examples/README.md).

<table>
  <tr>
    <td><img src="examples/screenshots/tux-racer-1.jpg" width="200" alt="Tux Racer course: the cab on the snow"></td>
    <td><img src="examples/screenshots/doom-1.jpg" width="200" alt="Doom E1M1: the cab with the arrow"></td>
    <td><img src="examples/screenshots/pac-man-1.jpg" width="200" alt="Pac-Man maze: a ghost over the cab"></td>
    <td><img src="examples/screenshots/walking-tour-1.jpg" width="200" alt="Walking Tour: picture 1"></td>
  </tr>
  <tr>
    <td align="center"><a href="https://www.instagram.com/reel/DfCv8f5x_46/">Tux Racer Video</a></td>
    <td align="center"><a href="https://www.instagram.com/reel/DfF62DVxLiG/">Doom Video</a></td>
    <td align="center"><a href="https://www.instagram.com/reel/Dfy8q-7RTQ7/">Pac-Man Video</a></td>
    <td align="center"><a href="https://www.instagram.com/reel/DexUUJZxsxl/">Walking Tour Video</a></td>
  </tr>
</table>

### Other mods (not included)

Four Dragon Ball mods are built the same way on this decomp.

<table>
  <tr>
    <td><img src="docs/screenshots/snake-way-1.jpg" width="200" alt="Snake Way: the cab driving down the road"></td>
    <td><img src="docs/screenshots/snake-way-2.jpg" width="200" alt="Snake Way: Goku driving, the cab seen from the side"></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><a href="https://www.instagram.com/reel/DfRemPvRd4t/">Snake Way Video</a></td>
  </tr>
</table>

<table>
  <tr>
    <td><img src="docs/screenshots/namek-1.jpg" width="200" alt="Namek: the cab on a path by the cliffs and water"></td>
    <td><img src="docs/screenshots/namek-2.jpg" width="200" alt="Namek: the cab racing across the water"></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><a href="https://www.instagram.com/reel/DfXQBXJxI0P/">Namek Video</a></td>
  </tr>
</table>

<table>
  <tr>
    <td><img src="docs/screenshots/satan-1.jpg" width="200" alt="Mr. Satan: a passenger waving by the cab in the arena"></td>
  </tr>
  <tr>
    <td align="center" colspan="1"><a href="https://www.instagram.com/reel/DfmRFXWxy7w/">Mr. Satan Video</a></td>
  </tr>
</table>

<table>
  <tr>
    <td><img src="docs/screenshots/trunks-1.jpg" width="200" alt="Future Trunks: the cab in the grey wasteland"></td>
    <td><img src="docs/screenshots/trunks-2.jpg" width="200" alt="Future Trunks: the cab crossing the wasteland, a figure on the right"></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><a href="https://www.instagram.com/reel/DfmRFXWxy7w/">Future Trunks Video</a></td>
  </tr>
</table>

## The steps

This decomp follows the steps of the dc-decomp-kickoff skill: six from the disc to checked C for every function, then three to build, run and stabilise the game from that C, then the native port. [`AGENTS.md`](AGENTS.md) has the detail.

| #             | Step                                    | You provide                           | What it does                                                                                                                                                                                                                                                                                 |
|---------------|-----------------------------------------|---------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1             | **Decomp project setup**                | The disc as a `.gdi`, a Katana SDK    | Installs the tools (Docker, Python 3) and checks your game disc and SDK.                                                                                                                                                                                                                     |
| 2             | **Signature-driven baseline**           |                                       | Splits the executable into one assembly file per function, rebuilds it **byte for byte**, names functions by signature.                                                                                                                                                                      |
| 3             | **Asset mapping**                       |                                       | Writes the text, model, texture and audio maps.                                                                                                                                                                                                                                              |
| 4 (optional)  | **Opportunity-driven optional boosts**  | The materials                         | Uses what you hand over (a later port, a prototype, cheat codes...) to save work in later steps.                                                                                                                                                                                             |
| 5             | **Incremental script-generated decomp** | SDK library sources                   | Matches the SDK's own library source against the original bytes, then checks script-generated C on test cases in a simulator, with directed cases for what they miss. Matching projects do matching C here.                                                                                  |
| 6             | **Experience-driven agentic decomp**    |                                       | Takes what is left one pocket at a time, writing C and test cases until each function is checked equivalent on test cases in a simulator. The plan is in [`AGENTS.md`](AGENTS.md).                                                                                                           |
| 7             | **Code size reduction**                 |                                       | Shrinks the compiled C to the size of the original game code; a smaller function replaces the old one only if it still passes the check.                                                                                                                                                     |
| 8             | **Build from C**                        | The disc as a `.gdi`                  | Builds the executable and a disc image from the C (`make disc GDI="your disc.gdi"`). The SDK stays the original bytes by default; building it from C too is possible, and is work on your side.                                                                                              |
| 9             | **Runtime repairs**                     | Flycast GDB, coder's cable (optional) | Traces each stop to its function and step, fixes it there and builds again, until the game is stable (`status.txt`: boots to menu, playable, stable). Flycast GDB and a serial debugger help. After a tools update, a read-only survey lists the generated functions worth generating again. |
| 10 (optional) | **Native port**                         | Docker, your disc (`.gdi`)            | Native port tooling on top of the checked C, for running the game outside the console as an x86-64 Linux program (experimental). For a port, every SDK function needs C except the hardware drivers.                                                                                         |

## Supported version

|                |                                                                   |
|----------------|-------------------------------------------------------------------|
| Release        | Crazy Taxi (Europe) (En,Ja), GD-ROM, MK-51035, V1.000, 2000-01-20 |
| `1ST_READ.BIN` | 1,477,040 bytes, SHA-1 `2756d6c828b5a3848189cd84cac62bc9cb0a94b7` |
| Linked at      | `0x0C010000`                                                      |
| SDK era        | Shinobi 1.62, KAMUI 1.11.0.1, ADXT 5.66                           |

Other releases are different builds: [`setup.sh`](setup.sh) refuses them rather than produce a broken split.

## What is here

**Instructions for agents and people working on the decomp**

| path           | what                                                                                                                                               |
|----------------|----------------------------------------------------------------------------------------------------------------------------------------------------|
| [AGENTS.md](AGENTS.md)    | The steps this decomp follows, and the per-function loop: Equivalent first, Matching as the bonus. The tools to try at step 6 are listed there |
| [KICKOFF](KICKOFF)      | The version of dc-decomp-kickoff this repo follows                                                                                                 |
| [.recomp.json](.recomp.json) | The project's metadata (game, version, status, approach) in the recomp.fyi format                                                                  |

**Documentation**

| path                             | what                                                                                                                                                   |
|----------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| [README.md](README.md)                      | This file                                                                                                                                              |
| [docs/engine.md](docs/engine.md) | The author's notes: the particularities of this game's code and data, and what was learned                                                             |
| [docs/equivalent.md](docs/equivalent.md)             | The evidence for each Equivalent function (written by `tools/sim/equiv.py`)                                                                                |
| text-map/                      | (generated) The executable's strings, how much text each disc file holds, and every image file (`images.tsv`): counts and lists to read, not a verdict |

**The functions and their names**

| path                       | what                                                                                                                                    |
|----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------|
| [functions.txt](functions.txt)            | Every function: address, size, name (`FUN_<addr>` = not named yet). The source of truth for boundaries; [asm/](asm/) is generated from it     |
| [globals.txt](globals.txt)              | Named globals: address and the original name                                                                                            |
| [symbols.txt](symbols.txt)              | Addresses the C units use that no file defines yet (RAM, data inside asm)                                                               |
| [sdk.txt](sdk.txt)                  | The bundled Sega SDK's code (for `tools/progress.py`)                                                                                   |
| [models.txt](models.txt), [model-map/](model-map/) | What is known about the game's 3D models: tables whose layout is understood (read by `tools/3-assets/model_map.py`), and the map built from them |
| [BASE](BASE)                     | Link address                                                                                                                            |

**The C**

| path | what |
|---|---|
| [src/](src/) | C: Equivalent files (checked by `tools/sim/equiv.py`, not built; the `gen_*.c` files were written by `tools/5-generated/gen_equiv`) and matching C units (built, see below) |
| [partial/](partial/) | C that was written but did not pass the check: drafts, counted apart from done |
| [sdk-verified.txt](sdk-verified.txt) | Library functions whose bytes the SDK source you supplied reproduces (written by `tools/5-generated/sdk_source.py`) |
| [sdk-headers/](sdk-headers/), [sdk-patches.txt](sdk-patches.txt) | The SDK headers and the changes to the supplied sources that `tools/5-generated/sdk_source.py` needs |

**The proof**

| path | what |
|---|---|
| [tests/<file>/<function>.json](tests/) | The test cases of each function |
| [tests/equivalent.txt](tests/equivalent.txt) | The functions found Equivalent |
| [badges/](badges) | The progress badge, written by `tools/progress.py`: `progress.svg`. It also shows the statuses of [status.txt](status.txt) that have two marks (BUILDS FROM C, BOOTS TO MENU, PLAYABLE, STABLE) as a grid, Dreamcast and Native, ticked, crossed, or a question mark where not tested yet (`[?]`); each needs the ones above it in its column |

**Scripts and tools**

| path | what |
|---|---|
| [setup.sh](setup.sh) | Extract and verify your executable, generate [asm/](asm/), [text-map/](text-map/) and [model-map/](model-map/) |
| [Makefile](Makefile) | The build commands: `make setup`, `make`, `make c`, `make disc`, `make progress` |
| [build.sh](build.sh) | Assemble, link, convert, compare with your original |
| [disc.sh](disc.sh) | Build a playable disc image of your version (files you put under `disc/`) |
| [textures.sh](textures.sh) | Optional: every standard texture on one page, to look through |

**Local only (git-ignored)**

| path | what | written by |
|---|---|---|
| tools/ | The toolset, dc-decomp-kickoff's at the version in [`KICKOFF`](KICKOFF) | you, once ([Tools](#tools)) |
| 1ST_READ.BIN, asm/, objects.txt | Your executable and the assembly generated from it | [setup.sh](setup.sh) (with `tools/1-2-baseline/gdi_read.py` and `tools/1-2-baseline/split_asm.py`) |
| sdk-source/ | The C of the library functions, from the SDK source you supplied | `tools/5-generated/sdk_source.py` |
| build/ | Build output, the generator's log ([build/gen_run.log](build/gen_run.log)) and its report of why functions failed ([build/gen_failed.txt](build/gen_failed.txt)) | `make` (build/obj/, build/out.bin), `make c` (build/cbuild/), `tools/5-generated/gen_equiv` (its log and report) |
| state/ | Working state: notes, failed cases, the remaining-functions report ([state/remaining.md](state/remaining.md)) and its cache | `tools/5-generated/gen_equiv` (failed cases), `tools/5-generated/remaining.py` (the report), `tools/common/ledger.py` (notes) |

## Model map

[`setup.sh`](setup.sh) also builds [`model-map/game.dcgs`](model-map/game.dcgs) (with `tools/3-assets/model_map.py`): every model it recognises in the disc files, the
table in the executable that holds it, the texture lists, every sound it recognises (CRI ADX and AHX streams, and the sound
banks), and, where a skeleton is known, characters assembled from their parts. It is plain tab-separated text in sections (`[models]`, `[assemblies]`, `[rigs]`, `[bones]`, `[audio]`, `[textures]`) and it is
**committed**: it holds addresses, offsets, sizes and names only, no game bytes or text (the text map is the one
that stays local). Regenerate it with `python3 tools/3-assets/model_map.py 1ST_READ.BIN "$(cat BASE)" functions.txt "<your disc>.gdi" model-map`.

- **No setup needed to start.** With no rules the map still lists every model it recognises, grouped by the table that holds it.
- **[`models.txt`](models.txt) is what is known about the game's models**, one rule per line: `chars` and `structs` (tables whose
  layout is understood), `rig` / `bone` / `assemble` (a skeleton posed from a motion record), `nodes` / `nodelayout` (linked node structs in
  the executable, each character placed in its bind pose), `textures` (pairs a
  model file with a texture file of another name; matching names are found by themselves), `note`, and the two a
  person adds by naming things: `name <file> <offset> <text>` (one model), `sound <file> <entry> <text>` (one sound), `image <file> <offset> <text>` (one picture) and `table <address> <group> <label>`
  (a whole table). The syntax is in the header of `tools/3-assets/model_map.py`.
- **Naming convention.** A row shows the name first and the id beside it, and only the id when there is no name.
  Names are tidied the same way everywhere: words separated by single spaces (underscores and camelCase become
  spaces), each word starting with a capital, no parentheses. Ids (hex offsets, table addresses, the game's own
  identifiers) are never changed.
- **Naming things.** Edit [`models.txt`](models.txt) and rerun the tool, or use a model viewer that opens this folder and writes
  the `name` and `table` lines for you, into two sorted blocks at the end of the file, so a naming session is a small
  `git diff`. Commit the diff.

## Equivalent C and shared library code

How strong an Equivalent function is depends on its test cases, so `tools/sim/equiv.py` reports how many of the original's instructions they
run. The original's code is kept as one assembly file per function, the baseline the build keeps checking. C written by `tools/5-generated/gen_equiv` is
script-generated: it is checked on generated cases, which are then widened (`gen_equiv --direct` and `--retest`, and cases by hand for the branches
nobody ran). There is no pass mark: a function that passes is done, and the total test coverage on the badge says how strong the evidence is. [`AGENTS.md`](AGENTS.md) lists the steps this decomp follows.

`src/<file>.c` with no `@unit` header is C checked for behaviour only: `python3 tools/sim/equiv.py src/<file>.c`
runs each function in an SH-4 interpreter twice per test case, the original bytes and your compiled C,
and they must agree on calls, memory writes and the result. Passing functions are listed in
[`tests/equivalent.txt`](tests/equivalent.txt) and counted as done. The loop, and how to write many of them quickly, is in
[`AGENTS.md`](AGENTS.md) and the kickoff skill's `docs/equivalent-pipeline.md`.

## Matching C units (the build tier)

A file `src/<name>.c` whose first line is `/* @unit <start>-<end> [shc options] */` replaces every
asm file in that address range. [`build.sh`](build.sh) compiles it with the SDK's `shc` to assembly, lays it
out exactly like the original (`tools/1-2-baseline/fill.py`: alignment as nops, reserved gaps as `0xEE`, padded
to `<end>`), assembles it and links it in place; the result still has to `MATCH`. A unit with
constant data (initialised local arrays, const tables, string literals) also names where the
original link put that data: `/* @unit <start>-<end> @data <dstart>-<dend> [shc options] */`. The
data becomes its own piece at that range, in source order; both ranges must start and end on asm
file boundaries (add them to [`functions.txt`](functions.txt): `F <addr> 0 FUN_<addr>` for a function start,
`D <addr> 0 data_<addr>` for a data boundary, which is not counted as a function). A unit is one
original source file: all its functions share literal pools, so it goes in only when all of it
matches. A unit can sit in a folder of [`src/`](src/) (`src/<dir>/<file>.c`) and name pieces of its own (`@ddata`, `@bdata`); options starting with `+` in the header
(`+pool32`, `+synth16`, `+r04`, ...) are opt-in layouts and compilers for the files that need them; a unit that asks for none gets the default layout.
`tools/common/fcmp.py` and `tools/7-reduction/permute.py` compare and rewrite a unit function by function. A game with code overlays builds them with
`bash build_overlays.sh`. The options and overlays are described in the kickoff skill's `docs/matching-units.md` and `docs/overlays.md`.
`python3 tools/progress.py` reports the state,
each function in one bucket: done (equivalent C; matching C and SDK source part of it), named only (a name is
not done work), unnamed; plus documented functions and named globals. [`docs/equivalent.md`](docs/equivalent.md) holds
the evidence for each equivalent function.

## Names

Names come from signature matching against the Katana SDK's own libraries (only unique matches are applied);
small wrappers inherit the name of the function they call.

## How this was started

This repo was autogenerated using
[dc-decomp-kickoff](https://github.com/consolesplayingconsoles/dc-decomp-kickoff). It follows the steps above; [`AGENTS.md`](AGENTS.md) says how.

## Legal

This is a fan exercise: taking Crazy Taxi apart, function by function, to understand how a game we love works. It is
written down as readable equivalent C and notes for anyone who wants to look inside too.

- **No game data here.** This repository holds no executable, disc image, models, textures, sounds or text from the
  game. `setup.sh` reads what the build needs from your own disc, and that stays on your machine. Without a copy of the
  game, nothing here builds or runs.
- **Your own copy.** Use a backup of a disc you own. A mod made with what you learn is applied by each player to their
  own copy, within the game's licence and the law where you live.
- **Share your work, not the game.** Patches and code that hold none of the game's data are yours to share. Disc images,
  game files and builds that contain them are not, so please don't post or ask for them here. Such requests will be
  closed.
- **Not the original source.** The C was reverse engineered from the executable. It is not the developer's source code
  and contains none of it.
- **The SDK is not here either.** The build needs a Katana SDK, which you bring yourself. Repositories that hold such
  material (for example `Kochise/dreamcast-docs`) are named solely as examples of the type of material required. This
  project has no affiliation with, and makes no representation regarding, those repositories, their contents, or their
  licensing. You are solely responsible for determining whether you are entitled to obtain and use any such material.

All credit for the game goes to the team that made it. Crazy Taxi and its publisher's trademarks belong to their owners,
and this project is not affiliated with or endorsed by them. Studying their work this closely only deepens the
admiration for it.

## About the author

📸 **Instagram:** [@consolesplayingconsoles](https://www.instagram.com/consolesplayingconsoles/)

🔗 **Everything else:** [consolesplayingconsoles.com](https://consolesplayingconsoles.com)
