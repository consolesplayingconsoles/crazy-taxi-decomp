# Prompt: the serial debugger for this game (step 9)

Give this to an agent as it is. It is self-contained; the agent needs no other briefing.

---

Write `tools/9-runtime/gen_dbg_patch.py` for this game, so that `SERIAL_DEBUG=1` in `.env` puts the serial debug payload into the
executable the build from C writes, and `tools/9-runtime/serial_debug.py` can read the running game's RAM over the console's serial
port. `dbg_patch_template.py` is the skill's template and is not edited: its two values under `GAME` (`BASE`, `POLLED`) are empty.
`gen_dbg_patch.py` is the game's copy of it with those two filled; until it exists the build refuses. Everything else (the template,
`serial_debug.py`, `serial_payload/`) is the same for every game and is not changed here.

Read first: `tools/9-runtime/README.md` (the serial debugger section) and the docstring of `dbg_patch_template.py`. Run from the repo root.
First write the copy: `python3 -I tools/9-runtime/dbg_patch_template.py --gen` (it keeps the `GAME` block of a copy already there).
Nothing here runs on the console and no build is yours to run: the user builds and plugs the cable.

1. **The executable's start.** The first 12 bytes of the executable (`build/mbuild/game.bin` after a build, else `1ST_READ.BIN`) must be
   six nops, bytes `09 00` six times: the patch writes its jump over them. If they are not, stop and report what the first
   instructions are. Do not choose another place: a jump over real code needs the code it covers moved, and that is the user's call.
2. **BASE: 8 KB of RAM nothing in the game uses** (`0x2000` bytes, written as an uncached address, `0xAC......`). Start from
   `0xAC00A000` (`8C00A000-8C00C000`): above the disc's boot data, under the stack the entry code fills, and the range the payload has
   run in on a console. Check it for this game, with the numbers in front of you:
   - the executable's range: `BASE` file to the end of its bss (`_bss` and its size in `build/mbuild/game.map`, `layout.txt`);
   - the stack: where the entry code sets `r15` or fills its range (the first instructions of the executable, then the code its first
     jump reaches; a fill loop writes the same word over the whole stack, `SEGA`, `0x41474553`, in the games seen) and how far down the
     game uses it. Read that code from the built executable, `build/mbuild/game.bin`, at the address the map gives: `tools/shdis.py`
     reads `1ST_READ.BIN`, the original, and the build keeps its code elsewhere;
   - the heap: the range the game gives its allocator at start-up (`docs/memory-map.md` names the SDK's allocator);
   - the system area (`8C000000` to `8C007FFF`) and the disc's boot data (loaded at `8C008000`): extract it with
     `python3 tools/1-2-baseline/gdi_read.py <the .gdi> IP.BIN <file>` and say what it holds inside the range.
   Keep `0xAC00A000` when none of these reaches it; otherwise choose a range outside all of them, normally the gap below the
   executable that the stack does not reach. Then
   fill `BASE` in the copy's `GAME` block and run `python3 -I tools/9-runtime/gen_dbg_patch.py --room`: it lists every word of the executable that holds an address inside the range.
   Explain each one by where it sits, with the bytes around it: a word at a halfword offset (not a multiple of 4) is not a pointer; a
   word inside a table of records with a fixed stride is data whose fields read as the number; a word inside code is two instructions
   that read as it. A real pointer into the range means another range.
   Say plainly that an address the game computes could still reach the range, and that only the console shows it.
3. **POLLED: two functions of `build/mbuild/game.map`**, the first one every drawing loop reaches, the second one the vertical blank's
   chain reaches, so a game that stopped drawing can still be looked into. The first is the function that ends a frame (it calls the
   library's render-end, or waits for the next frame) and that every drawing loop calls; the second is a function the library calls from
   its vertical-blank interrupt: find who registers it (a call that sets a vertical-blank callback or an interrupt function by type) and
   what the library's documentation or its names say that type is. Katana games usually have `kmRender` and `sdSysVsyncServer`; a
   library may have neither. For each: it is in the map; the code enters it at its first instruction (look at its callers in `src/`
   and in `asm/` (a name there has a leading underscore): a `jsr` or `bsr` to it, not a jump into its middle; a function nothing calls is not
   reached, whatever its name); its first instruction is not a delay slot; say whether it is compiled C (`ENT`) or the
   moved original (`DAT`). If a name is missing, pick the nearest function that does the same and say why. Say what shows that the
   second one runs at the vertical blank; when nothing does, write "unproven" in the report. If the game has no vertical
   blank function you can name, write `'0'` for the second: no second point.
4. **Fill the `GAME` block of `tools/9-runtime/gen_dbg_patch.py`**: one comment on each value says how it was found (map line, address,
   function names). Change nothing else in that file.
5. **The build calls it.** The end of `tools/8-build/mbuild.py` must have, after the executable and the map are written:
   `import gen_dbg_patch as dbg_patch` (falling back to `dbg_patch_template` when there is no copy) and
   `if dbg_patch.wanted(): say(dbg_patch.apply(OUT + '/game.bin', OUT + '/game.map'))`. If it does not, the repo's tools are behind the
   skill's: say so and stop; the tools are updated from the skill, never edited here.
6. **`.env.sample`** has the `SERIAL_DEBUG` line (see the skill's `template/env.sample`); add it if the repo's file lacks it.
7. **Check what can be checked without the console:** `python3 -I tools/9-runtime/gen_dbg_patch.py` compiles the payload with your values
   (a compile: run it only when no build of the user's is running). It must print the payload's size.

Rules: write only `gen_dbg_patch.py` (through `--gen`, then its `GAME` block) and the line of `.env.sample`. No other script, no new
tool, no build, no console, no git. `serial_payload/` and `serial_debug.py` are not edited here: a thing they cannot do is added in the
skill, with a test.

Report: a table, one row each for `BASE` (range, what lies next to it, the `--room` result), `POLLED` (both names, addresses, `ENT` or
`DAT`, how each entry was checked) and the `mbuild.py` lines (present, or the tools are behind). Under it, in one or two lines, what is not proven (the
console has not run this payload for this game), and what the user does next: `SERIAL_DEBUG=1` in `.env`, build, plug the cable, then
`python3 tools/9-runtime/serial_debug.py hello` before switching the console on. Short.
