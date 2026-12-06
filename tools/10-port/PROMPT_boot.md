# Prompt: booting the native port of this game (step 10, task 3 of 3: boot)

Give this to an agent as it is. It carries the context; the agent brings what it knows of its own machine and of the game. Step
10 is three tasks in order, each a task of its own: setup ([PROMPT_setup.md](PROMPT_setup.md)), build
([PROMPT_build.md](PROMPT_build.md)), boot (this one).

---

**Starts from:** a native program that links, the disc's files extracted, and the build task's report with the four argument
checks' lists. If the program does not link, stop and say so: the build is its own task. **Ends at:** the game boots: it reaches
its first screens with a picture and takes input. From there to a game that plays right through is the same work repeated, one
stop at a time, for as long as the operator wants it; say how far it got.

No tool does this end to end. The tools built the program and listed the mistakes already known; the rest is finding out why this
game stops where it stops. What other ports learned is written down, and most of your time is saved by reading it before the
first run.

Committing the repo before you start is encouraged: it gives a state to come back to. Getting the game to boot may leave the repo
dirty (a hand edit to get past a fault, a local change to the runtime); that is expected. What to clean afterwards, and how, is
the operator's decision.

## 1. Read what other ports found

The master copy of the evidence is on GitHub, one file per game:
<https://github.com/consolesplayingconsoles/dc-decomp-kickoff/tree/main/docs/evidence>. Read every "Step 10" entry in it, whatever
the game (Crazy Taxi's are the longest), before anything else. When you later find a cause, search all the files again for its
mechanism (not for the function's name): it has often happened before, and the entry says what closed it.

## 2. What the port is

- The game's proven C (`src/`) and the library's C (`sdk/<library>/`), compiled for x86-64 Linux with the SH-4's sizes. The
  console's RAM is mapped at its own addresses, so the C reads and writes the addresses the original did.
- `port/runtime/` stands in for the hardware and the boot ROM: the PowerVR, the sound chip, the drive and its files, the pad, the
  memory card, interrupts and timers. It is the skill's and the same for every game, except `game.h` (this game's addresses, the
  file it runs) and `game.c` (host versions of its console-only library functions). `port/README.md` says what each file is.
- A function with no C runs from its original bytes in an SH-4 interpreter, unless it is inside a `hardware` range of `sdk.txt`:
  then it is a stub that reports itself and the runtime answers for it.
- A library the runtime replaces is replaced whole, or not at all. Host code answering some functions of a library while the
  game's own C runs the others on the host's handles stalls or faults far from the cause.
- The console build is not touched by any of this: it compiles `src/` alone. C that works on the console and fails on the host
  differs in one of a few known ways (the table under "Debugging the native port" in `AGENTS.md`).

## 3. The tooling for a run

`port/README.md` has each command; `tools/10-port/README.md` lists the tools.

1. **The lists from the build task** (`dropped_args.py`, `forwarded.py`, `frame_reads.py`, `thunks.py`): have them at hand. A
   fault is often already on one of them.
2. **Test 0**: headless, with a time limit and screenshots (`--seconds`, `--screenshot-every`; the folder for the screenshots must
   exist). It needs no window, sound or pad, so it is the same in the build container and on a Linux host, and it answers three
   things: does it start, does it fault or stall, is there a picture. Read the log's last lines and look at the screenshots. A run
   that ended without a fault is not a run that passed: a program that draws a black screen for a minute also ends cleanly, and a
   stall can come after the time limit. Give it long enough to pass the game's own loading, and say what the screenshots show.
3. **After a change**: build again with `--keep-objects` (only files whose own text changed are compiled), then test 0 again.

After test 0 the two ways to run are equal: on x86-64 Linux with SDL 3 the program runs directly, with its window, sound and
pad; anywhere else it runs in the container on a virtual screen. Anything judged by eye or by hand needs the first, or a
remote view of the container's screen.

## 4. What you know about this game

Before the first fault, write down what you know or can find about the game itself, from the repo, from the disc and from
similar games:

- **What it runs.** The disc's boot file may only load the real executable (`GAME_BOOT`); other files may be loaded as code later.
- **Its libraries.** The NAOMI library or not (`nlib.c`); CRI's file and sound libraries and how much of them the map names;
  whether it reads the disc through the library's file system directly as well.
- **Its data.** Where the files sit on the disc (the top folder or below), archives, the number of partitions it opens, streamed
  sound.
- **Its start-up path**: the screens before the title, a loading screen that waits on files, what the title needs.
- **Its hardware habits**, where known: store queues, render to texture, modifier volumes, the clock, the memory card at boot.

Each of these decides something in `game.h`, `game.c` or the runtime before it shows up as a fault. Say what you assumed and
what you checked.

## 5. Debugging

The port is an ordinary host program with symbols. Read "Debugging the native port" in `AGENTS.md` first; this adds the order
of work and the issues met so far. Commands differ by machine: take the image name and the disc from the repo's `.env`
(`PORT_IMAGE`, `GDI`), never from this text.

**Order of work for one stop.**
1. The log's last lines say which kind it is: a fault (host addresses), a stall (the watchdog's "no frame"), an exit through
   the game's own error routine, or frames with the wrong picture.
2. A fault: `tools/10-port/where.sh` (where the build ran) turns the addresses into functions and lines. Read that C against
   the original (`python3 tools/sim/shdis.py --func <name>`) before any theory.
3. A stall or an exit: ask the running program. The `PORT_DEBUG_*` switches print what the runtime sees (`_FILES`, `_BIOS`,
   `_HW`, `_TA`, `_PVR`, `_LISTS` and the others in `port/runtime/`); `PORT_BOOT_LOG` prints the game's mode changes. A break on
   the game's exit routine gives the path that led to it.
4. A wrong picture: it is the last symptom. Print the state it depends on first (the lists sent, polygons per render, the
   game's own gates for drawing and flipping).
   A black screen with the game running: check the buffer default before the game's C. `PORT_DEBUG_PVR=1` prints each list
   init's buffer and, every 60th render, the render's base and its polygons. Renders of 0 polygons while the list inits name
   other buffers mean `pvr.c` drew a buffer the game is not filling: set `GAME_TA_ISP_OFFSET` in `game.h` (a list init's base
   minus the render's base) and build again. `PROMPT_setup.md` says where the default comes from.
5. Wrong C is checked with `tools/sim/equiv.py` on cases that reach the line in question. A pass that ran fewer than all of
   the function's instructions says nothing about the rest.

**gdb on the port.**
- The runtime uses signals for its own work. Tell gdb first: `handle SIGSEGV SIGBUS SIGALRM SIGUSR1 SIG34 SIG35 SIG36 nostop
  noprint pass`.
- Commands go in a script file (`gdb -x`), under the repo's `build/` when the program runs in a container.
- Attach late to a running program rather than starting it under gdb; it needs ptrace allowed in a container.
- A `dprintf` line can repeat when a signal arrives during the step over it: its lines give the order of events, not a count.
- `/proc/<pid>/mem` reads the console RAM and the runtime's data while the game runs, with no stop.

**Issues met so far**, by what was seen.

| Seen | Was |
|---|---|
| A fault at an address with the top bits set (`0xFFFFFFFF8C...`) | a console address the build did not route through `port_k()` |
| A callee reading garbage arguments; a fault a few calls below a short wrapper | C that takes fewer arguments than the original passes on in registers (the checks of step 3 list them) |
| A loop that never ends or runs past its buffer, in C that passed its check | a value the original kept in a register across a call, read in the C from a local nothing set; the cases never entered the loop |
| A wrong number only on the host, in library C the console never runs | generated C older than a generator fix, never regenerated; proven on cases that missed the branch |
| Every file open fails; the game leaves through its error routine | the game reads through a library path the runtime does not serve (the drive, a file system below the one replaced) |
| Loading never ends | a library half replaced; or files not found because they sit in a subfolder or behind a partition table |
| A value that is 0 on the host and takes another path silently | a hardware register the runtime leaves at 0 (a revision register, a ready word, the scanline counter) |
| Frames, but nothing or only part of the scene | lists that never reach the tile accelerator, out of step, or sent to a render the game then discards |
| A function called "without C" at run time | no C and not marked `hardware`: it runs in the interpreter, or needs C |

A cause found in generated C goes back to the generator when the same C would be written again; a cause in how the build
rewrites the C goes to the build tool; a cause in what the runtime answers goes to the runtime, with the game named. Which of
these to do now and which to leave as a local change is the operator's call.

## Report

How far it gets, said by what is on the screen (nothing, the first screen, the title, play), never by a frame count alone;
what stopped it at each step and what fixed it, what is still open, and the state of the repo: which changes are tool output and which are by hand. Short. The closed findings go to the evidence
(`docs/evidence/<game>.md`, "Step 10"), as what was seen and what closed it.
