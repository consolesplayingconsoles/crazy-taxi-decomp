# Native Port

**Experimental.** A native port: the game's own C ([src/](../src/), [sdk/<library>/](../sdk/)) built into an x86-64 Linux program that runs
without an emulator. The console's RAM is mapped at its addresses, the game's C is compiled for the host with the SH-4's
sizes, and this runtime stands in for the hardware and the boot ROM. The tools that build and check it are in
[tools/10-port/](../tools/10-port/README.md).

## What is here

| path | what it is |
|---|---|
| [runtime/runner.c](runtime/runner.c) | The program's entry: maps the RAM, loads the game's executable (`GAME_BOOT` in `game.h`), runs what the start code runs, then the game's main; the watchdog and the fault reports. |
| [runtime/hw.c](runtime/hw.c) | The hardware registers the game's C touches (system bus, interrupts, timers, DMA, the G2 bus) and the interrupt delivery. |
| [runtime/pvr.c](runtime/pvr.c), [draw.c](runtime/draw.c), [render.c](runtime/render.c), [render.h](runtime/render.h) | The PowerVR: the tile accelerator's lists, textures, and the drawing through OpenGL. |
| [runtime/aica.c](runtime/aica.c), [sound.c](runtime/sound.c), [sound.h](runtime/sound.h), [adx.c](runtime/adx.c) | The sound chip (its ARM7 and channels) and ADX playback. |
| [runtime/files.c](runtime/files.c) | The disc's files from a folder (`--data DIR`): ADXF and the gdFs calls the game makes. |
| [runtime/vmu.c](runtime/vmu.c) | The memory card as a folder of files (the backup library, `bu*`). |
| [runtime/platform.c](runtime/platform.c) | The window, the controller (SDL gamepad or keyboard), the sound thread, the peripheral API (`pd*`). |
| [runtime/boot.c](runtime/boot.c) | The debug log: with `PORT_BOOT_LOG` set, each change of the game's mode and sub-mode, with the frame. |
| [runtime/bios.c](runtime/bios.c), [system.c](runtime/system.c) | The boot ROM's system calls (system information, flash, GD-ROM vector) and the system settings. |
| [runtime/nlib.c](runtime/nlib.c) | The NAOMI library's model kernel and matrix calls, for a game built on that library. |
| [runtime/sh4.c](runtime/sh4.c), [interp.h](runtime/interp.h) | An SH-4 interpreter for the functions that have no C. |
| [runtime/shim.c](runtime/shim.c), [prelude.h](runtime/prelude.h), [port.h](runtime/port.h) | The SH-4 instructions with no C form (fsca, ftrv, fipr, fsrra) and what every game file is compiled with. |
| [runtime/game.c](runtime/game.c), [game.h](runtime/game.h) | **The scaffolding:** this game's addresses and the host versions of its console-only library functions. |
| [third_party/sa_numeric/](third_party/sa_numeric/NOTICE.md) | The SH-4's float approximations. |
| [Dockerfile](Dockerfile) | The build container. |

## To bring up a game

Three tasks, in this order, each given to an agent as its own task: [setup](../tools/10-port/PROMPT_setup.md) (`game.h`: the
addresses, and `GAME_BOOT`, the file it runs; `game.c` pruned; `nlib.c` kept or removed), then [build](../tools/10-port/PROMPT_build.md)
(the program links, its summary read), then [boot](../tools/10-port/PROMPT_boot.md) (from a program that links to its first screens).
The commands:

- **The build container**, once: [Dockerfile](Dockerfile) (clang 16, LLVM 16, SDL 3, Mesa, Xvfb, gdb). Its name goes in the repo's
  `.env` as `PORT_IMAGE`, beside `GDI` (your original disc):

  ```
  docker build -t mygame-port port
  ```

- **Build** the program, named after your disc image: `build/native/<your disc's name>`. `PORT_WIDESCREEN` in `.env`: `1` 16:9 (the
  game's view wider, its menus 4:3 in the middle, its HUD at the sides with `GAME_HUD_MODE` in `game.h`), `0` the console's 4:3.
  `--keep-objects` compiles again only the files whose text changed:

  ```
  docker run --rm -v "$PWD":/work -w /work "$PORT_IMAGE" python3 tools/10-port/native_build.py
  ```

- **The disc's files**, once, into the folder the program reads:

  ```
  python3 tools/10-port/extract_disc.py "$GDI"
  ```

- **Run** it. On x86-64 Linux with SDL 3, directly:

  ```
  "build/native/<your disc's name>" --data build/native/data
  ```

  Anywhere else, in the container on a virtual screen, with a screenshot every 300 frames (`--seconds` ends the run; `--init`
  gives the container an init process, without which `xvfb-run` never starts the program):

  ```
  docker run --rm --init --security-opt seccomp=unconfined -v "$PWD":/work -w /work "$PORT_IMAGE" \
      xvfb-run -a -s "-screen 0 1280x960x24" "build/native/<your disc's name>" --data build/native/data --seconds 60 \
      --screenshot-every 300 build/native/shot
  ```

  A crash prints where it stopped as host addresses (`rip=...`, `callers ...`); [tools/10-port/where.sh](../tools/10-port/where.sh),
  run in the container, turns them into function names and source lines.
