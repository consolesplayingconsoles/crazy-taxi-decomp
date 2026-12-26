# Library and startup functions

What the functions under the game do, read from the executable: startup, the C runtime, the model library, video memory, the disc,
the controllers, the memory card and the interrupts. The game's own functions are in [engine.md](engine.md).

## Startup


| Address | Function | What it does |
|---|---|---|
| `0x0C010000` | `bootRelocate` | the first code that runs: copies `0x0C010100`-`0x0C014000` to `0x0C004000` through uncached addresses and jumps there |
| `0x0C020000` | `entry_0c020000` | the entry of the main program, jumped to by `bootJumpUncached`: turns the caches on (the control register at `0xFF00001C`, masked with `0x89AF`, with bit 11 set) and jumps to `0x0C14AB60` |

## Pose blending


| Address | Function | What it does |
|---|---|---|
| `0x0C066C94` | `FcvInterpolateBuffer3op` | blends two poses into a third: `(a, b, out, weight)`. The first 5 vectors go through `nlGetAverageVector`, the 12 sets of three angles from `+60` through `GetAverageAngle`, with the weights `1 - weight` and `weight` |

## C runtime: arithmetic

The compiler calls these for what the processor has no single instruction for. They take their operands in `r0`-`r2` and keep the other registers.


| Address | Function | What it does |
|---|---|---|
| `0x0C080F10`, `0x0C080FC4` | `_divls`, `_divlu` | 32-bit division `r1 / r0`, signed and unsigned; dividing by 0 gives 0 and stores error `0x44E` at `0x0C2B7BA0` |
| `0x0C08106C`, `0x0C081134` | `_modls`, `_modlu` | the remainder of `r1 / r0`, signed and unsigned; the same answer to a zero divisor |
| `0x0C089500` | `_divws` | 16-bit signed division `r1 / r0`; a zero divisor stores the same error |
| `0x0C080EF8` | `_bfxlu` | reads an unsigned bit field out of the word at `r2`; `r1` holds the shift and the width |
| `0x0C080EC0` | `_bfslu` | writes the value in `r0` into a bit field of the word at `r2` and leaves the other bits |
| `0x0C088F88` | `_log10` | the base 10 logarithm of a double, cut to a whole number: the exponent times a constant plus `_log10_series` of the fraction |
| `0x0C088FD2` | `_log10_core` | splits the double for `_log10` into a fraction and a power of two; 0 gives 0, infinity and not-a-number set an error |
| `0x0C089154` | `_log10_series` | the logarithm of that fraction, summed as a series |

## C runtime: copies and text


| Address | Function | What it does |
|---|---|---|
| `0x0C0811EC`, `0x0C081324` | `_quick_evn_mvn`, `_quick_odd_mvn` | copy a block of whole words from `r2` to `r1` by jumping into an unrolled list of moves, for an even and an odd number of words |
| `0x0C081268` | `_quick_mvn` | copies `r0` bytes of whole words from `r2` to `r1`: up to 64 bytes unrolled, longer ones in a loop |
| `0x0C081398` | `_slow_mvn` | copies `r0` bytes from `r2` to `r1`, one byte at a time |
| `0x0C085DAC` | `_slow_strcpy` | copies a text; byte by byte when an address is not a multiple of 4, else it goes on to `quick_strcpy1` |
| `0x0C087410` | `quick_strcpy1` | copies a text a word at a time until a word holds a zero byte, then finishes by bytes |
| `0x0C088738` | `_slow_strcmp1` | compares two texts: words while both addresses are multiples of 4, bytes otherwise; returns the difference of the first bytes that differ |
| `0x0C087FCC` | `_xtostr` | writes a floating-point number as text for `%e`, `%f` and `%g`: 17 digits from `_xti`, rounded to the precision (6 when none is given), with sign, point and padding |
| `0x0C088A5C` | `_xti` | turns a double into a whole number of a given count of digits, its power of ten and its sign; returns 0, or 1, -1 and 2 for plus infinity, minus infinity and not-a-number |
| `0x0C088DFC` | `setjmp` | saves every register in a buffer and returns 0 |
| `0x0C088D88` | `longjmp` | loads the registers saved by `setjmp` and returns there with the given value (1 when it is 0) |

## Model library: matrices and light table


| Address | Function | What it does |
|---|---|---|
| `0x0C077120`, `0x0C078930` | `nlAddMatrix`, `nlSubMatrix` | add a 4x4 matrix to the current one, or subtract it, element by element |
| `0x0C0788C0` | `nlScale` | scales the current matrix: its first three rows times x, y and z |
| `0x0C07AC10` | `nlObjPutInit` | fills the highlight table at `0x0C2B3578`: 32 rows of 128 floats, each a curve from 0 to 1 raised to the row's power, so a higher row gives a smaller highlight. Called by `InitNaolib` and `InitNaolib2` |

## Model library: drawing

`nlObjPut` and the others of its family walk a model's records and hand each strip to one of these. The routines are the same in every
family; the end of the name says how the colour of a vertex is made:

| Ending | Colour of a vertex |
|---|---|
| `sidx` | lit: the normal against the light, plus a highlight from the table of `nlObjPutInit` |
| `satu`, `sidx_satu` | lit the same way; the light above a limit is scaled and added to the highlight |
| `spd` | taken ready from the model, with no highlight |
| `spd_ofst` | taken ready from the model, colour and offset colour |
| `bump` | lit by a bump texture: the light's direction against the vertex's three axes becomes the two bump angles |
| `vtxcol` | four bytes of the model times the material's colour, written as floats in 64-byte vertices |


A strip wholly in front of the near plane goes to a `tex` routine (or the plain `displayStrip_bump` and `_vtxcol`); one that may cross it
goes to an `nc` routine, which cuts it.

| Address | Function | What it does |
|---|---|---|
| `0x0C081660`, `0x0C082794` | `displaypolygondata_sidx`, `displaypolygondata_sidx_satu` | draw a whole model: for each record, test its sphere against the view, send its parameters, then pass each strip to a strip or triangle routine |
| `0x0C083930`, `0x0C08450A` | `nlObjPut_vtxcolbridge_spd_x_tail_0c083930`, `nlObjPut_vtxcolbridge_spd_ofst_x` | the record loops of the `spd` and `spd_ofst` families: send the strip's parameters and pick the strip or triangle routine |
| `0x0C082B60`, `0x0C086080`, `0x0C086B00` | `displayStrip_tex_sidx_satu`, `displayStrip_bump`, `displayStrip_vtxcol` | draw a strip with no near-plane cut |
| `0x0C0835C0`, `0x0C0861E0`, `0x0C086C20` | `displayTriangle_tex_sidx_satu`, `displayTriangle_bump`, `displayTriangle_vtxcol` | draw a list of separate triangles with no near-plane cut |
| `0x0C082F00`, `0x0C083D40`, `0x0C084920`, `0x0C086340`, `0x0C086D40` | `displayStrip_nc_sidx_satu`, `displayStrip_nc_spd`, `displayStrip_nc_spd_ofst`, `displayStrip_nc_bump`, `displayStrip_nc_vtxcol` | draw a strip, cutting each triangle that crosses the near plane |
| `0x0C0833C0`, `0x0C084300`, `0x0C084F60`, `0x0C086720`, `0x0C087220` | `displayTriangle_nc_sidx_satu`, `displayTriangle_nc_spd`, `displayTriangle_nc_spd_ofst`, `displayTriangle_nc_bump`, `displayTriangle_nc_vtxcol` | draw separate triangles with the same cut; one of eight cases is picked by which corners are in front |
| `0x0C087318` | `displayTriangle_nc_vtxcol_tail_0c087318` | the end of one of those cases: sends the last corner, cut, and goes back to the loop |
| `0x0C082020`, `0x0C083180`, `0x0C0840C0`, `0x0C084CA0`, `0x0C0864E0`, `0x0C086FA0` | `nl_objasm_transform_vtx_sidx`, `nl_objasm_transform_vtx_satu`, `nl_objasm_transform_vtx_spd`, `nl_objasm_transform_vtx_spd_ofst`, `nl_objasm_transform_vtx_bump`, `nl_objasm_transform_vtx_vtxcol` | reads the next vertex (or the one a reference points to), transforms it, works out its colour and compares its depth with the near plane |
| `0x0C0823A0`, `0x0C083520`, `0x0C084460`, `0x0C0850C0`, `0x0C086860`, `0x0C087380` | `nl_objasm_transform_tri_sidx`, `nl_objasm_transform_tri_satu`, `nl_objasm_transform_tri_spd`, `nl_objasm_transform_tri_spd_ofst`, `nl_objasm_transform_tri_bump`, `nl_objasm_transform_tri_vtxcol` | transforms the three corners of a triangle and leaves in `r9` one bit for each that is in front |
| `0x0C0820C0`, `0x0C083240`, `0x0C084100`, `0x0C084CE0`, `0x0C0865E0`, `0x0C087060` | `nl_objasm_send_vtx_sidx`, `nl_objasm_send_vtx_satu`, `nl_objasm_send_vtx_spd`, `nl_objasm_send_vtx_spd_ofst`, `nl_objasm_send_vtx_bump`, `nl_objasm_send_vtx_vtxcol` | divides the vertex by its depth and writes it to the graphics chip; the last of a strip gets the end mark |
| `0x0C082100`, `0x0C083280`, `0x0C084140`, `0x0C084D20`, `0x0C086620`, `0x0C0870A0` | `nl_objasm_save_vtx_sidx`, `nl_objasm_save_vtx_satu`, `nl_objasm_save_vtx_spd`, `nl_objasm_save_vtx_spd_ofst`, `nl_objasm_save_vtx_bump`, `nl_objasm_save_vtx_vtxcol` | keeps a transformed vertex in a ring of four |
| `0x0C082120`, `0x0C0832A0`, `0x0C084160`, `0x0C084D40`, `0x0C0870C0` | `nl_objasm_shift_vtx_sidx`, `nl_objasm_shift_vtx_satu`, `nl_objasm_shift_vtx_spd`, `nl_objasm_shift_vtx_spd_ofst`, `nl_objasm_shift_vtx_vtxcol` | copies the colour of the newest saved vertex to the two before it, for flat shading |
| `0x0C082160`, `0x0C0832E0`, `0x0C0841A0`, `0x0C084D80`, `0x0C086640`, `0x0C087100` | `nl_objasm_send_saved_vtx_sidx`, `nl_objasm_send_saved_vtx_satu`, `nl_objasm_send_saved_vtx_spd`, `nl_objasm_send_saved_vtx_spd_ofst`, `nl_objasm_send_saved_vtx_bump`, `nl_objasm_send_saved_vtx_vtxcol` | sends a vertex of the ring |
| `0x0C0821A0`, `0x0C083320`, `0x0C0841E0`, `0x0C084DC0`, `0x0C086680`, `0x0C087160` | `nl_objasm_clip_send_vtx_sidx`, `nl_objasm_clip_send_vtx_satu`, `nl_objasm_clip_send_vtx_spd`, `nl_objasm_clip_send_vtx_spd_ofst`, `nl_objasm_clip_send_vtx_bump`, `nl_objasm_clip_send_vtx_vtxcol` | sends the point where the line between two saved vertices meets the near plane, every value blended |

## Model library: modifier volumes

`nlObjPutMvClosedVolumeUseViewMatrix` draws a model as a volume (the shadows) through `nlObjPutMVAsm`. A volume is sent as 64-byte
triangles; `p0`, `p1` and `p2` are the corners.


| Address | Function | What it does |
|---|---|---|
| `0x0C085160` | `nlObjPutMVAsm` | draws the model's records as volume triangles, cut at the near plane |
| `0x0C085BC0` | `nl_objput_mv_get_and_calc` | transforms the next vertex and compares its depth with the near plane |
| `0x0C085BF0`, `0x0C085D5C` | `nl_objput_mv_calc_p0p1_A`, `nl_objput_mv_calc_p0p2_C` | work out where an edge (`p0`-`p1`, `p0`-`p2`) meets the near plane and write it in the triangle |
| `0x0C085CAC`, `0x0C085C6C` | `nl_objput_mv_calcsend_p0p1`, `nl_objput_mv_calcsend_p0p2` | the same, then send the triangle |
| `0x0C085C2C` | `nl_objput_mv_send_p2` | writes corner `p2` and sends the triangle |
| `0x0C085C4C` | `nl_objput_mv_cont_strip_C` | writes the last corner into the next triangle, so the strip goes on |
| `0x0C085D04`, `0x0C085D40` | `nl_objput_mv_restore_p1_A`, `nl_objput_mv_restore_p0_C` | write back a corner kept from before the cut |
| `0x0C085CE8`, `0x0C085D98` | `nl_objput_mv_send_edge_A`, `nl_objput_mv_send_edge_B` | write the first words of the next triangle and send what is ready |

## Memory and video memory


| Address | Function | What it does |
|---|---|---|
| `0x0C14F544` | `syMallocInit` | sets up the heap: start rounded up and size down to 32 bytes, the heap's words at `0x0C2B9338`-`0x0C2B9364`, then the whole block given to `game_free` |
| `0x0C156960` | `kmytex_ABSalloc_tail_0c156960` | the body of `kmytex_ABSalloc`: takes video memory at a given address. Finds the free block that holds the range, cuts it in up to three and lists the middle one as used; 3 when the range is not free |
| `0x0C15725C` | `FBfree` | gives a block of video memory back and joins it with the free blocks it touches |
| `0x0C157360` | `FBfree_tail_0c157360` | the end of `FBfree`: puts the block at the top of the free list and returns 0 |
| `0x0C157E84` | `kmiFBSearchFreeBoth` | finds an address free in both halves of video memory: walks the free list in steps of 32 bytes and asks `kmiFBSearchFree` for each; -1 when there is none |
| `0x0C15E4B0` | `kmChangeContextSuperSample_tail_0c15e4b0` | the end of `kmChangeContextSuperSample` that clears bit 12 of the texture word and keeps the context's new value |

## Disc


| Address | Function | What it does |
|---|---|---|
| `0x0C14E330` | `gdFsInitOvl` | sets the disc driver's table of functions (`0x0C174E14`) and calls its start function |
| `0x0C14D83C` | `gdFsFinishG` | takes the driver's two interrupt handlers out, closes every file handle and forgets the work area |
| `0x0C14DC84` | `gdFsGetDrvStatG` | asks the driver for the drive's state; -1 when it fails |
| `0x0C14DCBC` | `gdFsReqDrvStatG` | queues a request for the drive's state; -13 when there is no handle or the driver refuses |
| `0x0C14DD8C` | `gdFsDaPlayG` | plays music tracks `(first, last, repeats)`; the first track must be 3 or more |
| `0x0C14DE98` | `gdFsDaPlaySctG` | plays music between two sectors, from sector `0xB05E` on |
| `0x0C15FC8E` | `gdFsSearchPath` | looks a folder path up in the disc's path table, part by part, and returns the folder's first sector; 0 when it is not there |
| `0x0C16027C` | `gdFsReqRd32` | queues a read of sectors into memory by DMA; the address must be a multiple of 32. Cut to the end of the file |
| `0x0C160366` | `gdFsReqGdRd` | queues a read whose data is fetched later in pieces |
| `0x0C160444` | `gdFsTrans32` | fetches a piece of that read by DMA; address and size must be multiples of 32 |
| `0x0C160720`, `0x0C160758`, `0x0C160790` | `gdFsEntryRdEndFunc`, `gdFsEntryTrEndFunc`, `gdFsEntryErrFunc` | set the function, and its argument, that a file handle calls when a read ends, when a piece has arrived, and on an error |

## Controllers and the peripheral bus: the calls

`pd` functions are what the game uses; `kd` functions queue one command for a device and, when the driver asks for it, run
`kdRecvFrame` at once.


| Address | Function | What it does |
|---|---|---|
| `0x0C14E664` | `pdInitPeripheralEx` | clears the 24 device slots (52 bytes each), starts the driver when given a work area, and marks every slot empty |
| `0x0C14E9B4` | `pdExecPeripheralServerUser` | refreshes the 24 slots: buttons held, pressed and released for a controller, an empty slot for the rest |
| `0x0C14EBAE` | `pdGunGetLatchedPort` | the port whose light gun reported a position |
| `0x0C161870` | `kdDmaEndHandler0` | runs when a transfer on the bus ends: receives the frame, runs the light gun step, then calls each registered handler |
| `0x0C16202E` | `kdExitSystem` | takes the driver's four interrupt handlers out, stops the bus and clears the handler table |
| `0x0C162700` | `kdGetSystemInfo` | the address of the driver's information, `0x0C2EC254` |
| `0x0C1625EA` | `kdSetDriverMode` | sets one of ten options of the driver by number, through the `mpdrv_` setters below |
| `0x0C1620FC`, `0x0C162122` | `kdSetDeviceRequest`, `kdSetAllStatusRequest` | ask a device what it is, in short and in full |
| `0x0C162148`, `0x0C16216E` | `kdSetDeviceReset`, `kdSetDeviceKill` | reset a device; switch it off |
| `0x0C162194`, `0x0C1622D8` | `kdSetGetCondition`, `kdSetSetCondition` | read a device's state (buttons, sticks); set it (the vibration) |
| `0x0C1621BA`, `0x0C162200` | `kdSetGetMediaInfo`, `kdSetBlockRead` | ask a memory card for its layout; read a block of it |
| `0x0C162260` | `kdSetGetLastError` | asks a device for the result of its last command; the card's block write ends with it |
| `0x0C16228C`, `0x0C1622B2` | `kdSetARControl`, `kdSetFT4Control` | send the two control commands of the AR and FT4 devices |
| `0x0C16231C` | `kdSetTransmitAgain` | asks a device to send its last answer again |
| `0x0C162342` | `kdSetResetPattern` | sends the reset pattern to a port |
| `0x0C1627C4`, `0x0C162820`, `0x0C1628FA`, `0x0C162A2C`, `0x0C162B10` | `kdSetDeviceRequestEx`, `kdSetAllStatusRequestEx`, `kdSetDeviceKillEx`, `kdSetBlockReadEx`, `kdSetGetLastErrorEx` | the same commands with a function to call when the answer arrives; -2 when the driver is busy |

## Controllers and the peripheral bus: the driver


| Address | Function | What it does |
|---|---|---|
| `0x0C16E580` | `mpdrv_init` | starts the driver: aligns the two transfer buffers to 32 bytes, asks every port what is plugged in and turns the bus on |
| `0x0C16EC74` | `mpdrv_exit` | waits for the transfer in progress, turns the bus off and resets its registers |
| `0x0C16F7DC` | `mpdrv_make_devicedata` | turns a received frame into the device's entry: swaps its two buffers, then fills it as a main device or as one plugged into it |
| `0x0C16F65A`, `0x0C16F6DC` | `mpdrv_hreset`, `mpdrv_sdckbdisable` | write the one-word bus commands `0x300` (reset pattern) and `0x400` for a port in the send list |
| `0x0C16FD4C`, `0x0C16FE18`, `0x0C16FDD4`, `0x0C16FD90`, `0x0C16FCEA`, `0x0C1700C8`, `0x0C16FE5C`, `0x0C16FEAE`, `0x0C16FF78`, `0x0C16FFE4`, `0x0C170028`, `0x0C170078`, `0x0C170130` | `mpdrv_set_dreq`, `mpdrv_set_allstatreq`, `mpdrv_set_dreset`, `mpdrv_set_dkill`, `mpdrv_set_getcond`, `mpdrv_set_setcond`, `mpdrv_set_getminfo`, `mpdrv_set_bread`, `mpdrv_set_getlerr`, `mpdrv_set_transagain`, `mpdrv_set_arctrl`, `mpdrv_set_ft4ctrl`, `mpdrv_set_end` | take the driver's lock, add one command to the send list with the function of the same name ending in `_ns`, and free the lock; -2 when it is taken |
| `0x0C16EE32`, `0x0C16EE46`, `0x0C16EE72`, `0x0C16EE86`, `0x0C16EEBE`, `0x0C16EED2`, `0x0C16EF0C` | `mpdrv_nopcount`, `mpdrv_speed`, `mpdrv_debugmode`, `mpdrv_dreqcount`, `mpdrv_rootplay`, `mpdrv_gunmode`, `mpdrv_autoflash` | set one option in the driver's work area |
| `0x0C16EE3C`, `0x0C16EE50`, `0x0C16EE7C`, `0x0C16EE90`, `0x0C16EEC8`, `0x0C16EEDC`, `0x0C16EF16`, `0x0C16EE28`, `0x0C16EEAA` | `mpdrv_get_nopcount`, `mpdrv_get_speed`, `mpdrv_get_debugmode`, `mpdrv_get_dreqcount`, `mpdrv_get_rootplay`, `mpdrv_get_gunmode`, `mpdrv_get_autoflash`, `mpdrv_get_swapmode`, `mpdrv_get_optimize` | read one option back |
| `0x0C16EEB4` | `mpdrv_get_lastsendaddr` | the address of the last list sent |

## Memory card

Each card command runs in a fiber of its own: the `bu` function stores the command and its arguments, `vmsfs_c_dispatch` runs it.


| Address | Function | What it does |
|---|---|---|
| `0x0C1505CC` | `buFormatDisk` | queues the format of a card, with its volume settings and the time; -1 when the card is busy |
| `0x0C1508F6` | `buReadFile` | queues the read of a file's blocks; -1 when the card is busy |
| `0x0C1631F4` | `vmsfs_c_fiber6` | the fiber of card 6: calls `vmsfs_c_dispatch(6)` |
| `0x0C162E08`, `0x0C162EDC`, `0x0C162FB4` | `vmsfs_mediainfo_retry`, `vmsfs_read_retry`, `vmsfs_write_retry` | ask the card's layout, read a block or write one, trying again up to the count at `0x0C2EC554` (-1: for ever), and report the progress |
| `0x0C16396E` | `vmsfs_resetwork` | clears a card's work entry |
| `0x0C1639B8` | `vmsfs_setwork` | gives a card its work memory, split in parts for the system block, the file table and the folder; -0x100 when it is too small |
| `0x0C163C66` | `vmsfs_connect` | checks a card that was just plugged in and returns how many blocks of work it needs: 15, 33, 65 or 122 by its size class |
| `0x0C1651CC` | `vmsfs_findnext` | the next file name in the folder, 12 letters; -0xFB at the end |
| `0x0C1655EC` | `vmsfs_fdelete` | deletes a file: frees its blocks, then writes the folder and the block table |
| `0x0C165A16`, `0x0C165B10` | `vmsfs_fgettime`, `vmsfs_fsetattr` | read a file's date; change its attribute byte and header position |
| `0x0C166EDA` | `vmsfs_write_disk_image` | writes a whole card from memory, block by block |
| `0x0C1670F8`, `0x0C1672FC` | `vmsfs_save_file_verify`, `vmsfs_save_exec_file_verify` | save a file, or a card program, then read it back and compare; -0xF0 when it differs |
| `0x0C165F76`, `0x0C166BA8`, `0x0C170268` | `vmsfs_stat`, `check_isopen`, `vmsio_exit` | do nothing here: the first two return 0, the third just returns |
| `0x0C164216` | `search_fat_dir` | finds a free block for the folder, searching back from its area first and then through the card |
| `0x0C166D3E` | `get_vmstime` | turns a card's date (8 bytes, two decimal digits each) into the clock's form |
| `0x0C172A16` | `buFbrEndFiber` | marks the running fiber as finished and gives the turn to the next |

## Clock and settings


| Address | Function | What it does |
|---|---|---|
| `0x0C14FAD0` | `syRtcDateToCount` | turns a date and time into seconds since 1 January 1950 |
| `0x0C167814` | `syBtCfgSet` | loads the console's settings from its flash memory or, given a mask, changes the marked fields and writes them back |

## Interrupts and errors


| Address | Function | What it does |
|---|---|---|
| `0x0C16E030` | `syIntMasterHandler` | the entry of every interrupt: saves all registers on a stack of its own, calls the handler for the event from the table after the vectors, and restores them; nested ones are counted |
| `0x0C16DEC4` | `syIntExpMasterHandler` | the same for exceptions, on the current stack |
| `0x0C16DE34` | `syIntBrkHandler` | an entry that takes the event number from `0xFF000028` and goes on to `syIntExpMasterHandler` |
| `0x0C16DE90` | `syIntBrkRteRte` | returns from the exception at once |
| `0x0C16DD08` | `syIntExpHandler` | the handler for an exception nobody took: prints the registers with `syIntChkDump`, restores them and leaves through `0xAC000010` |
| `0x0C1745B0` | `syIntAdrChk_init` | sets up the serial port that `syIntChkDump` prints to, picking one of the two the processor has |

## Data listed as functions

`functions.txt` lists these because the split found a piece there; they hold data.


| Address | Function | What it does |
|---|---|---|
| `0x0C038D04` | `data_0c038d04` | the last 8 words of constants of `setObjHitBreakOff` |
| `0x0C057342` | `data_0c057342` | two filler bytes and a constant (a library address) of `Put_ReverseDriving` |
| `0x0C087FAA` | `data_0c087faa` | half of a constant (infinity) and the address of a table, inside the constants of `_fmtout` |
| `0x0C159594` | `data_0c159594` | two of the constants of a video library function, both addresses |
| `0x0C0D5C64` | `psgRideMotionList` | 11 motion addresses that `psgEnterState3` copies: a customer's movements at the cab |
| `0x0C0C4EA0` | `blockRangeRecord` | three 12-byte records of a table (a flag word, then four numbers); the list around `0x0C0C6ED0` gives each record a start and an end address |
| `0x0C098CA2`, `0x0C09A26A`, `0x0C09A35E` | `meshNormalIndexBlock`, `meshVertexIndexBlock`, `meshFloatTailBlock` | pieces of mesh tables: 24-byte records, a unit normal and six 16-bit numbers |
