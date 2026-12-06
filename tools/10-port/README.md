# Step 10: native port

The runtime the game is linked with lives in the repo's `port/` (`port/runtime/`, `port/third_party/`); the tools that build and
check the port are here.

Step 10 is three tasks, done in this order. Each is a task of its own: one prompt, given to an agent as it is, with the state it
starts from and the state it ends at. A task starts only when the one before it reached its end; one that finds the earlier state
wrong stops and says so, it does not redo the earlier task inside itself.

| task | prompt | starts from | ends at |
|---|---|---|---|
| 1. setup | [PROMPT_setup.md](PROMPT_setup.md) | the proven C, `port/` as the kickoff copied it | `game.h`, `game.c`, `nlib.c` right for this game |
| 2. build | [PROMPT_build.md](PROMPT_build.md) | a `port/` set up | the program links; what the build left out is read and explained |
| 3. boot | [PROMPT_boot.md](PROMPT_boot.md) | a program that links | the game reaches its first screens with a picture and takes input |

| tool | what it does |
|---|---|
| [game_h.py](game_h.py) | This game's addresses for `port/runtime/game.h`, read from its code, each with the instruction it came from; `--write` fills them in, and `--boot <file>` names the executable when the disc's boot file only loads it. |
| [libc_names.py](libc_names.py) | At setup, in the build container: the game functions named like a host C library function, each with its address and the name it takes (`game_<name>`). |
| [native_build.py](native_build.py) | Builds the native (x86-64 Linux) game from the game's C in `src/` and the SDK's C in `sdk/<library>/`: compile, census, stubs, dispatch table, link with `port/runtime`. |
| [sh4abi.py](sh4abi.py) | Calls whose declaration puts the arguments where the callee's definition does not, on the host. |
| [forwarded.py](forwarded.py) | Arguments the SH-4 passes on in registers the C leaves out. |
| [dropped_args.py](dropped_args.py) | Functions whose C takes fewer arguments than its callers pass. |
| [frame_reads.py](frame_reads.py) | Functions whose C reads past its own local frame: stack words the caller passed that the C does not declare. |
| [thunks.py](thunks.py) | Short functions that end in a tail jump to another function, passing on argument registers they never write. |
| [extract_disc.py](extract_disc.py) | Every file of the disc into the folder the native game reads (`build/native/data`). |
| [where.sh](where.sh) | The host addresses a fault report prints, as functions and source lines. |
| [capture.sh](capture.sh) | Waits for the running game to reach a mode (its `PORT_BOOT_LOG` line), then reads its frame and RAM a few times with `frame_capture.py`. |
| [frame_capture.py](frame_capture.py) | The running game's last frame (every polygon and vertex) and its RAM, read from its memory without stopping it. |

## Contributions

The tools in this folder are based on the tools proposed in the [native-port branch of the fork](https://github.com/Subarasheese/virtua-tennis-decomp/tree/native-port) of [virtua-tennis-decomp](https://github.com/consolesplayingconsoles/virtua-tennis-decomp) by Subarasheese.
