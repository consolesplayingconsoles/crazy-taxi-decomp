# Step 9: runtime repairs

| tool | what it does |
|---|---|
| [survey.py](survey.py) | Which generated functions today's generator would write otherwise, calls first. Read-only: the report is `build/survey/report.txt`. |
| [flycast_gdb.py](flycast_gdb.py) | The running game over Flycast's GDB server: wait for it, sample it, the states before it resets, which code ran first and last, calls counted, memory read, written and dumped. |
| [serial_debug.py](serial_debug.py) | The running game on a Dreamcast, over its serial port: read its RAM and registers, name the calls on its stack, stop and continue it. The same for every game. |
| [dbg_patch_template.py](dbg_patch_template.py) | The template of the patcher that puts the debug payload into the build's executable when `.env` says `SERIAL_DEBUG=1`. Two values are the game's; the prompt below fills them. |
| [serial_payload/](serial_payload) | The payload itself (SH-4 assembly and C): the same for every game. The patcher appends it to the executable and fills in three addresses. |

## Prompts

Work to hand to an agent, with its placeholders filled in; each carries the rules it needs.

| prompt | what it hands over |
|---|---|
| [PROMPT_serial_debug.md](PROMPT_serial_debug.md) | Write `gen_dbg_patch.py`, the game's copy of [dbg_patch_template.py](dbg_patch_template.py): the 8 KB of RAM the payload takes, the two functions it is polled from, the build's hook. The cable and the console stay the user's. |

## Flycast (flycast_gdb.py)

[flycast_gdb.py](flycast_gdb.py) watches the game run in the [Flycast](https://github.com/flyinghead/flycast) emulator through Flycast's GDB server. It can wait for the game, sample it, read and write its memory and show what ran before a reset. Its docstring lists
every command. Use it for a stop that shows in the emulator; for one that only the console shows, use the serial debugger below.

### Which Flycast

A Flycast release has no GDB server: [flycast_gdb.py](flycast_gdb.py) needs one built with it (`-DENABLE_GDB_SERVER=ON`).

- **Flycast built with the GDB server.** Everything in this section is about it unless it says otherwise.
- **The fork** at [github.com/consolesplayingconsoles/flycast-debug](https://github.com/consolesplayingconsoles/flycast-debug), which adds two things upstream does not have:
  - a jump to address 0 from main RAM stops there, with registers and call stack, before the boot ROM runs;
  - `monitor limit <address> <value>` (hex) stops once, as soon as the word at the address is over the value; `monitor limit` clears
    it. The script's `limit` command uses it.

### What the debugger offers

The script covers part of what the GDB server does: [core/debug/gdb_server.cpp](https://github.com/flyinghead/flycast/blob/master/core/debug/gdb_server.cpp), has the rest.

- It keeps a call stack (`monitor stack`; `trail ... --stack` keeps it with every state): take callers from it, not from stack words.
- With the debugger on it runs its interpreter. Single step and range step run only the CPU, with no timers, interrupts or graphics:
  they cannot run the game to a fault.
- A reset clears the registers and the call stack: read them before it.

## Serial debugger (serial_debug.py, dbg_patch_template.py, serial_payload/)

For a bug that shows on the console and not in the emulator: the build can carry a small payload that answers over the console's serial
port, so the stuck game's RAM and registers can be read from a computer while it runs.

### How it works

[serial_payload/](serial_payload) is SH-4 code that the patcher appends to the build's executable. The executable's first
12 bytes (six nops) become a jump to it. At boot it copies itself to 8 KB of RAM the game does not use, sets up the console's serial port
and the SH-4's user break controller, and gives control back to the game. The break controller stops on the first instruction of two of the
game's functions, one every drawing loop reaches and one the vertical blank reaches; there the payload answers whatever the computer has
asked since the last time, with the registers of the code it interrupted, and the game goes on. [serial_debug.py](serial_debug.py) is the
computer's side, the same for every game.

### What it needs

- The coder's cable and a USB-serial board on the computer.
- The decomp's build: `build/mbuild/game.bin` and `build/mbuild/game.map` give the names `where` and `regs` print.

### How it is used

The payload goes into the executable when `.env` has `SERIAL_DEBUG=1` ([.env.sample](../../.env.sample) documents it; `0` or no
line builds without it); the executable keeps its name. [dbg_patch_template.py](dbg_patch_template.py) is a template and is never edited in a
repo. The game's copy, `gen_dbg_patch.py`, is the template with its two values filled (where in RAM the payload sits and which two
functions it is polled from): [PROMPT_serial_debug.md](PROMPT_serial_debug.md) writes it once per game, and after the skill's tools are copied
in `python3 tools/9-runtime/dbg_patch_template.py --gen` rewrites everything but its values from the new template. Files named `gen_*` are
the game's: the skill ships none. Until the copy exists `SERIAL_DEBUG=1` stops the build and says what is empty.

With the cable plugged in, `serial_debug.py hello` waits for the payload's first message after the console is switched on, for up to two
minutes. The port is the one USB-serial adapter found, or `--port`. The other commands are below.

### Commands

Addresses and lengths are hex.

| command | what it does |
|---|---|
| `hello` | Waits for the payload's first message after the console is switched on. |
| `ping` | Is the payload there, is the game stopped, how many frames it has seen. |
| `where` | Stops the game, prints the registers and the calls on the stack by name, and lets the game go on. |
| `regs` | The registers, with `pc` and `pr` named. |
| `read ADDR LEN` | Memory, as hex. |
| `dump ADDR LEN FILE` | Memory into a file. |
| `crc ADDR LEN` | The CRC-32 of a stretch of memory, without moving it. |
| `write ADDR HEXBYTES` | Memory written. Not tried on a console (see Limits). |
| `stop`, `cont` | Hold the game, release it. |

### Limits

- Only RAM is read.
- A dump goes at about 5 KB a second.
- The tool switches DTR off on the port: with it on, the console's replies arrive with bits flipped and bytes lost.
- The payload runs when the game reaches one of its two polled functions. A game that reaches neither does not answer.
- Run on one console so far: boot, `ping`, `where`, `regs`, `read`, `dump`. `write` has not been tried there, and a write into code is
  not safe: the payload does not clear the instruction cache.

### Reading memory

- A build moves the game's data: an address in the original's code is not where the build keeps it. Addresses come from the built
  executable and from `build/mbuild/game.map`, where `ENT` is compiled C and `DAT` is the original's code, moved.
- A read of an `8C......` address goes through the CPU's cache and shows what the game itself reads; the same address as `AC......` reads the
  RAM under the cache, which differs while the cache holds a change not yet written back.

The steps an agent follows, with Flycast and with the console, are in the repo's [AGENTS.md](../../AGENTS.md), "Runtime repairs".
