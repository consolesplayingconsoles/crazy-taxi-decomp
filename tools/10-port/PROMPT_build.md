# Prompt: building the native port of this game (step 10, task 2 of 3: build)

Give this to an agent as it is. It is self-contained; the agent needs no other briefing. Step 10 is three tasks in order, each a
task of its own: setup ([PROMPT_setup.md](PROMPT_setup.md)), build (this one), boot ([PROMPT_boot.md](PROMPT_boot.md)).

---

**Starts from:** a `port/` set up for this game (`game.h` with no `#error` left, `game.c` pruned, `nlib.c` kept or removed). If
that is not so, stop and say what is missing: setup is its own task. **Ends at:** the native program links, and everything the
build left out or stood in for is read and explained. Running it is the next task, not this one.

Read first what other ports found: every "Step 10" entry of the evidence, whatever the game
(<https://github.com/consolesplayingconsoles/dc-decomp-kickoff/tree/main/docs/evidence>). Committing the repo before this task is
encouraged. Getting the build through may leave the repo dirty; what to clean afterwards is the operator's decision.

## What the build does

`tools/10-port/native_build.py` compiles the game's C (`src/`) and the library's C (`sdk/<library>/`) for the host with the SH-4's
sizes, counts what the objects define and need, writes a stub for each function nothing defines, builds the table from console
addresses to host functions, and links with `port/runtime/`. It compiles a rewritten copy of the C (`build/native/src/`), never
the files in `src/` or `sdk/`: the console build is not touched. `port/README.md` has the commands.

## Steps

1. **The container**, once: the image from `port/Dockerfile`, its name in the repo's `.env` as `PORT_IMAGE`, beside `GDI` (the
   disc image: the program is named after it) and `PORT_WIDESCREEN`. A key that is missing stops the build and names itself. On
   x86-64 Linux with the same compiler and libraries the build also runs without the container.
2. **Build.** The first time everything is compiled. After that `--keep-objects` compiles again only the files whose own text
   changed; `--only PATTERN` and `--compile-only` narrow it further while one file is being worked on. The count the build prints
   includes the files it skipped.
3. **Read the summary**, not the exit code. Three files say what happened:
   - `build/native/errors.txt`: the files that failed to compile, each with its first error.
   - `build/native/census.txt`: what was stubbed, the data names, the names taken from the host's C library.
   - `build/native/link_errors.txt`: when the link failed.
4. **Solve what stops it**, one kind at a time (below), and build again.
5. **The disc's files**, once, into the folder the program reads: `python3 tools/10-port/extract_disc.py "$GDI"`.
6. **The argument checks**: `dropped_args.py`, `forwarded.py`, `frame_reads.py`, `thunks.py`. Each lists C that the SH-4 forgives
   and the host does not. Do not fix them here: keep the lists for the boot task, where a fault is often already on one. An empty
   list is not a proof that there is none.

## What stops a build, by kind

**A file that does not compile.** Read its first error against the rewritten text in `build/native/src/`, then against the
file in `src/` or `sdk/`.
- A type the build's prelude does not have (a `StkN` structure of a size not in `port/runtime/prelude.h`): the build removes
  each file's own typedef and counts on the prelude's list.
- A declaration that disagrees with another file's, or with the definition: on the SH-4 both shapes put the values in the same
  places and nothing complained.
- A type the calling-convention pass copied from a definition into a caller that does not have it.
A cause in how the build rewrites the C is the build tool's, with a test; a cause in the C is the C's, and goes back to the step
that wrote it. Which to fix now and which to work around locally is the operator's call.

**A function stubbed** (the census). What it means depends on the function:
- one of the game's own (`src/`): it has no C. Say which, and why (`python3 tools/5-generated/classify.py <name>`);
- a library function inside a `hardware` range of `sdk.txt`: expected, the runtime answers for it;
- a library function outside one: with no C it runs from its original bytes in the interpreter, and is reported when called.
  One whose only C is the SDK's own source (`sdk-verified.txt`) has nothing in the repo to compile: the build takes it from the
  operator's staged source when that is there, and otherwise it needs C in `sdk/<library>/` (Jet Set Radio: thirteen such
  functions, written by hand from the disassembly and proven on hand cases).

**A name shared with the host's C library** (the census's "host libc"). The game's own were named `game_<name>` at setup
(`libc_names.py`), so the game calls its own heap, `memcpy`, `rand` and printf; `setjmp` and `longjmp` stay the host's. What the
census lists is what the game calls without C of its own for it: those go to the host's. A name there that the game does define
(`functions.txt`) means the setup's rename was not done: do it, do not go on.

**A data name** the C uses gets its console address from `symbols.txt` or `globals.txt`. One in neither gets storage of its own,
which the code that reaches it by address never sees: add it where the decomp names its data.

**The link fails.** A function defined twice is one that both `port/runtime/game.c` and the game's own C define: that is
setup's, say so. An undefined name the census did not stub is the build tool's.

## Report

Whether it links. Then, short: the files that failed and what each needed; the stubbed functions by kind (the game's own with
no C, hardware, interpreted); the host C library names and which side each went to; the four checks' counts and where the lists
are; what was changed in the repo to get here, tool output and by hand apart; what is not done. The next task is the boot.
