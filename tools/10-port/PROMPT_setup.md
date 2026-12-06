# Prompt: setting up the native port for this game (step 10, task 1 of 3: setup)

Give this to an agent as it is. It is self-contained; the agent needs no other briefing. Step 10 is three tasks in order, each a
task of its own: setup (this one), build ([PROMPT_build.md](PROMPT_build.md)), boot ([PROMPT_boot.md](PROMPT_boot.md)).

---

**Starts from:** the game's proven C and a `port/` as the kickoff copied it. **Ends at:** `port/runtime/game.h`, `game.c` and
`nlib.c` right for this game. Building and running are the next tasks, not this one.

Read first what other ports found: every "Step 10" entry of the evidence, whatever the game
(<https://github.com/consolesplayingconsoles/dc-decomp-kickoff/tree/main/docs/evidence>).

Set up `port/` so that this game's proven C (`src/`, `sdk/<library>/`) can be built into the native program. The runtime in
`port/runtime/` is the skill's, the same for every game, except two files that are this game's: `game.h` (its addresses and the
file it runs) and `game.c` (host versions of its console-only library functions). Everything you decide lands in those two files,
or in removing `nlib.c`. The tools in `tools/10-port/` are not edited here: a thing they get wrong is reported, and fixed in the skill
with a test.

Read too: `port/README.md` (what each runtime file is, the commands) and `tools/10-port/README.md`. Run from the repo root.

1. **The names shared with the host's C library.** The native program links the game's C with the host's C library, so a
   game function named like one of the host's (`free`, `memcpy`, `rand`, `sprintf`) gets the name `game_<name>` first. In the
   build container (the image from `port/Dockerfile`, see `port/README.md`): `python3 tools/10-port/libc_names.py` prints them
   with their addresses. Rename each one yourself, as a whole word, in the game's own files only: its C (`src/`,
   `sdk/<library>/`), `functions.txt` and the other name lists (`sdk.txt`, `sdk-verified.txt`, `missed.txt`,
   `tests/equivalent.txt`, `docs/equivalent.md`), and the case files in `tests/` (their contents, and a file named after the
   function). Not in `port/`, not in `tools/`: there the name is the host's. Read what changed: a use that is not the function
   (a word in a comment, a local variable) is put back. Then the split (`tools/1-2-baseline/split_asm.py`, as `setup.sh` runs
   it) and `bash build.sh`: the build still matches. `setjmp` and `longjmp` are not listed: they stay the host's.
2. **game.h, the addresses.** `python3 tools/10-port/game_h.py --write`. It reads them from the code once steps 1-2 named the SDK
   (`_INITSCT`, `syHwInit`, `syIntInit`, `kmiInterruptHandlerSH`, the division helpers), and prints each with the instruction it
   came from. Check every one against `functions.txt` and the code (`python3 tools/sim/shdis.py <start> <end>`):
   - `GAME_START`: the start code, the function that calls `_INITSCT` (it fills the system stack area with `SEGA`, then calls
     `_INITSCT`, `_INITLIBH` and main). The entry may copy code first and jump through it, so the tool does not follow the entry; a
     start code `functions.txt` does not list is found by its `bsr` to `_INITSCT`, from where a literal points.
   - `GAME_INITLIBH`, `GAME_MAIN`: the start code's next two calls; `_INITLIBH` is often unnamed (a `jmp` to the library modules'
     entry table with r4 loaded from a word).
   - `GAME_INTEVT_COPY`: the word the exception code stores INTEVT (0xFF000028) to. The address may be built from immediates
     (`mov #-1`, `shll16`, `shll8`, `add #40`); the tool follows the registers.
   - `GAME_DEFAULT_HANDLER`: the value `syIntInit` stores into every slot of the interrupt table (at `stc vbr` + 0x200). Nothing
     calls it, so `functions.txt` may not list it (`missed.txt` does).
   A value it cannot find stays 0 and is named, with the `#error` left in: find it by hand, and say how. `GAME_NL_LIST_PTRS` is
   always by hand in a game on the NAOMI library (0 without it).
3. **game.h, the file it runs.** `GAME_BOOT` is the disc file the runner loads as the game's executable; the default is the disc's
   boot file, `1ST_READ.BIN`. The project decompiled one file of the disc: the repo's `1ST_READ.BIN`, which `setup.sh` extracted (its
   `BOOT` line) and checked. When that is not the disc's boot file, because the boot file only loads it (a menu or a loader that
   starts the game), name it: `python3 tools/10-port/game_h.py --write --boot <file>`. Check by bytes: the disc file you name equals
   the repo's `1ST_READ.BIN`.
4. **game.c.** The build links the library's C in `sdk/` weak, so a function in `game.c` wins over it: keep it. A function the
   game's own C in `src/` defines is defined twice and the link fails: remove that one from `game.c`, and list what you removed.
5. **nlib.c.** Only for a game built on the NAOMI library (an `nl` function in `functions.txt`); without it, remove the file. With it,
   its constants are those of the game the runtime was first brought up on: find each as the same library variable or table in
   this game, by matching the library functions that use it, and say which function showed each.

One `game.h` value is not known at setup: `GAME_TA_ISP_OFFSET`. `pvr.c` draws, at each render, the polygon buffer nearest at or
above `PARAM_BASE`; that is a default from one layout (Power Stone 2's), right for Crazy Taxi and Virtua Tennis too. Leave the
value undefined. It is set in the boot task when a run shows the default takes a wrong buffer (Jet Set Radio: its library is set
up twice, and an empty buffer from the first set-up was the nearest): with `PORT_DEBUG_PVR=1` the renders report 0 polygons while
the list inits name other buffers, and the value is a list init's base minus the render's base, both printed by that switch.

Rules: write only `port/runtime/game.h` (through `game_h.py`, then by hand for what it could not find), `port/runtime/game.c`
(removals), the names of step 1 (in the game's own files), and remove `port/runtime/nlib.c` when the game has no
NAOMI library. No edit of the runtime's other files or of the
tools, no new script, no git.

Report: the functions renamed in step 1 (or none), then a table, one row per `game.h` value (value, where it came from: the tool's instruction or how you found it by hand), then
`GAME_BOOT` (the file, and that its bytes equal the repo's `1ST_READ.BIN`), the functions removed from `game.c`, `nlib.c` (removed,
or its constants with the functions that showed them). Under it: what is not done. Short. The next task is the build.
