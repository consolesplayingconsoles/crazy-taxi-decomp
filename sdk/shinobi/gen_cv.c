/* Straight-line functions with calls and guards (batch gen_cv): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_int { int v; };
struct o10_int { char p[0x10]; int v; };
struct o14_int { char p[0x14]; int v; };
struct o38_ushort { char p[0x38]; unsigned short v; };
struct o3A_short { char p[0x3A]; short v; };
struct o3A_ushort { char p[0x3A]; unsigned short v; };
struct o4_int { char p[0x4]; int v; };
struct o40_int { char p[0x40]; int v; };
struct o40_uint { char p[0x40]; unsigned int v; };
struct o48_ushort { char p[0x48]; unsigned short v; };
struct o50_ushort { char p[0x50]; unsigned short v; };
struct o8_int { char p[0x8]; int v; };
struct oC_int { char p[0xC]; int v; };
extern int _builtin_get_imask(void);
extern void _builtin_set_imask(int);
int buIsFormat(int);
int gdFsClose(int);
int gdFsCreateHnG(int, int, int, int);
int gdFsInitSub(void);
int gdFsReopenHn(int, int, int, int);
int get_fat(int, int);
int kdGetDevice(int);
int kdGetDeviceInfo(int);
int kdIsChanged(int);
int kdSetGetMediaInfoEx(int, int, int, int);
int kdSetSetCondition(int, int, int, int);
int pdVibIsReady(int);
int pdVibSetUnitInfo(int, int, int, int, int, int);
int search_fat_dir(int, int);
int set_fat(int, int);
int vmsfs_read_retry(int, int, int);
int vmsfs_unmount(int);
int vmsfs_write_retry(int, int, int);
int vmsio_isready(int);
int write_fat(int);
int write_sys(int);
int write_dir(int a4, int a5, int a6, int a7);
int gdFsDaReleaseG(int a4, int a5, int a6, int a7);
int vmsfs_xwrite1(int a4, int a5);
int vmsfs_fread1(int a4, int a5);
int gdFsReinitG(int a4, int a5, int a6, int a7);
int pdVibStart(int a4, int a5, int a6);
int gdFsDaGetInfoG(int a4, int a5, int a6, int a7);
int pdVibEnumUnitCallback(int a4, int a5, int a6, int a7);
int vmsio_ismount(int a4);

int write_dir(int a4, int a5, int a6, int a7)
{
    int stk[11];
    register int t7;
    register int t4;
    register int t5;
    register int t6;
    register int t18;
    register int t3;
    register int t0;
    register int t12;
    register int t13;
    register int t2;
    register int t30;
    register int t26;

    t0 = *(int *)((((a4 * 0x148) + 0xC2EE990) + 0x1C));
    t2 = *(int *)((t0 + 0x14));
    *(unsigned int *)(((int)stk + 4)) = (*(int *)((t0 + 0x18)));
    *(unsigned int *)(((int)stk + 8)) = 0x0;
    t4 = 0x0;
    t7 = (unsigned short)t2;
    for (;;) {
        if ((int)t4 >= (int)(*(int *)(((int)stk + 4)))) {
            if ((*(int *)(((int)stk + 8))) != 0) {
                t12 = write_fat(a4);
                if ((int)t12 >= 0) {
                    t13 = write_sys(a4);
                    if ((int)t13 < 0) {
                        return t13;
                    }
                    return 0x0;
                }
                return t12;
            }
            return 0x0;
        }
        if ((*(signed char *)((((((a4 * 0x148) + 0xC2EE990) + 0x48) + t4) + 0x0))) != 0) {
            *(unsigned int *)(((int)stk + 0)) = ((t4 << 8) << 1);
            for (;;) {
                t18 = vmsfs_write_retry(a4, t7, ((*(int *)((((a4 * 0x148) + 0xC2EE990) + 0x28))) + (*(int *)(((int)stk + 0)))));
                if (t18 == 0) {
                    break;
                }
                if (t18 != 0xFFFFFF01) {
                    *(unsigned int *)(((int)stk + 8)) = 0x1;
                    t5 = (unsigned short)(get_fat(a4, t7));
                    set_fat(a4, t7);
                    t6 = (search_fat_dir(a4, 0xFFFC));
                    if ((int)t6 < 0) {
                        return 0xFFFFFF04;
                    }
                    set_fat(a4, t6);
                    if (t4 == 0) {
                        t26 = ((int (*)(int, int, int, int, int, int, int, int, int, int, int))((*(int *)(((*(int *)0xC2EE98C) + 0x10)))))((*(int *)((((a4 * 0x148) + 0xC2EE990) + 0x20))), 0x4A, t6, a7, *(int *)((int)stk + 0), *(int *)((int)stk + 0 + 4), *(int *)((int)stk + 0 + 8), *(int *)((int)stk + 0 + 12), *(int *)((int)stk + 0 + 16), *(int *)((int)stk + 0 + 20), *(int *)((int)stk + 0 + 24));
                    } else {
                        set_fat(a4, t3);
                    }
                    t3 = t7;
                    t7 = t6;
                    continue;
                }
                return t18;
            }
            t30 = get_fat(a4, t7);
            t3 = t7;
            *(unsigned char *)((((((a4 * 0x148) + 0xC2EE990) + 0x48) + t4) + 0x0)) = 0x0;
            t5 = (unsigned short)t30;
            t7 = t5;
            t4 = (t4 + 0x1);
            continue;
        }
        t3 = t7;
        t5 = (unsigned short)(get_fat(a4, t7));
        t7 = t5;
        t4 = (t4 + 0x1);
    }
}

int gdFsDaReleaseG(int a4, int a5, int a6, int a7)
{
    register int t3;
    int t2;
    register int t4;
    register int t1;
    register int t6;
    register int t8;
    register int t7;
    register int t5;

    t3 = gdFsReopenHn((*(int *)(((*(int *)0xC177A8C) + 0x14))), 0x0, 0x0, 0x0);
    t4 = 0xFFFFFFF3;
    if (t3 != 0) {
        t5 = _builtin_get_imask();
        _builtin_set_imask(0xF);
        t6 = *(int *)0xC177A8C;
        if ((((((struct o3A_short *)(t6))->v)) != 0) && (t4 = (((struct o10_int *)0xC2B8D84)->v), t1 = (((struct o14_int *)0xC2B8D84)->v), t4 != t1)) {
            (((struct o3A_ushort *)(t6))->v) = 0x0;
        }
        t4 = *(int *)0xC177A8C;
        if ((((((struct o3A_short *)(t4))->v)) != 0) && (t2 = *(int *)((t4 + 0x2C)), (int)t2 >= (int)0x10001)) {
            t1 = (((struct o8_int *)0xC2B8D84)->v);
            t2 = (((struct oC_int *)0xC2B8D84)->v);
            t6 = (((struct o4_int *)0xC2B8D84)->v);
            if (((((struct o0_int *)0xC2B8D84)->v)) == 1) {
                t7 = (*(int *)(((*(int *)((t4 + 0xC))) + 0x28)));
            } else {
                t7 = (*(int *)(((*(int *)((t4 + 0xC))) + 0x2C)));
            }
            t8 = ((int (*)(int, int, int, int))(t7))(t6, t1, t2, a7);
            if (t8 != 0) {
                *(unsigned int *)((t3 + 0x3C)) = t8;
                (((struct o50_ushort *)(t3))->v) = 0x4;
                *(unsigned int *)((t3 + 0x4)) = 0xC2B8D94;
                (((struct o48_ushort *)(t3))->v) = 0x8;
                *(unsigned int *)(((*(int *)((t3 + 0x0))) + 0x1C)) = t3;
                t1 = ((int (*)(void))(((((struct o40_int *)((*(int *)(((*(int *)0xC177A8C) + 0xC)))))->v))))();
            }
            t1 = t8;
        } else {
            t2 = ((int (*)(int, int, int, int))((*(int *)(((*(int *)((t4 + 0xC))) + 0x34)))))(a4, a5, a6, a7);
            if (t2 != 0) {
                *(unsigned int *)((t3 + 0x3C)) = t2;
                (((struct o50_ushort *)(t3))->v) = 0x4;
                (((struct o48_ushort *)(t3))->v) = 0x6;
                *(unsigned int *)(((*(int *)((t3 + 0x0))) + 0x1C)) = t3;
                t4 = ((int (*)(void))(((((struct o40_int *)((*(int *)(((*(int *)0xC177A8C) + 0xC)))))->v))))();
            }
            t1 = t2;
        }
        _builtin_set_imask(t5);
        t4 = 0x0;
        if (t1 == 0) {
            return 0xFFFFFFF3;
        }
    }
    return t4;
}

int vmsfs_xwrite1(int a4, int a5)
{
    int t0;
    register int t7;
    register int t5;
    register int t1;
    register int t9;
    register int t4;
    register int t3;
    register int t2;
    register int t10;

    t3 = *(int *)((a4 + 0x28));
    t4 = vmsio_isready(t3);
    if (t4 == 0) {
        vmsfs_unmount((*(int *)((a4 + 0x28))));
        return 0xFFFFFF01;
    } else {
        t5 = vmsio_ismount((*(int *)((a4 + 0x28))));
        t4 = 0xFFFFFF01;
        if (t5 != 0) {
            t5 = 0xFFFFFF01;
            if ((*(signed char *)((((*(int *)((a4 + 0x28))) * 0x148) + 0xC2EE998))) == 0) {
            } else {
                t7 = buIsFormat((*(int *)((a4 + 0x28))));
                t5 = 0xFFFFFF03;
                if ((int)t7 < 0) {
                } else {
                    t7 = *(int *)((a4 + 0x30));
                    t9 = *(int *)((a4 + 0x28));
                    t10 = get_fat(t9, t7);
                    t5 = 0xFFFFFF04;
                    if (((unsigned short)t10 == 0xFFFC) && (t0 = *(int *)((a4 + 0x30)), t1 = *(int *)((((t3 * 0x148) + 0xC2EE990) + 0x1C)), t2 = *(int *)((t1 + 0x38)), (int)t0 < (int)t2)) {
                        t0 = vmsfs_write_retry(t9, t7, a5);
                        t1 = t0;
                        if ((int)t0 < 0) {
                        } else {
                            set_fat(t9, t7);
                            if ((*(int *)((a4 + 0x38))) == 0xFFFF) {
                                *(unsigned int *)((a4 + 0x38)) = (short)t7;
                            } else {
                                set_fat(t9, (*(int *)((a4 + 0x3C))));
                            }
                            *(unsigned int *)((a4 + 0x3C)) = (short)t7;
                            *(unsigned int *)((a4 + 0x30)) = ((*(int *)((a4 + 0x30))) + 0x1);
                            t1 = 0x0;
                        }
                        t5 = t1;
                    }
                }
            }
            return t5;
        }
    }
    return t4;
}

int pdVibStart(int a4, int a5, int a6)
{
    int stk[17];
    register int t1;
    register int t3;
    register int t12;
    register int t2;
    register int t6;
    int t5;
    register int t7;
    register int t18;
    register int t41;
    register int t25;
    register int t0;
    register int t22;
    register int t38;

    *(unsigned int *)(((int)stk + 0)) = a4;
    t0 = pdVibIsReady(a4);
    t41 = 0xFFFFFFFE;
    if (t0 == 0) {
    } else {
        if ((unsigned int)0x0 < (unsigned int)a6) {
            t1 = (((int)stk + 0) + 0x4);
            t2 = 0x0;
            t3 = a5;
            for (;;) {
                t5 = *(signed char *)((t3 + 0x1));
                *(unsigned char *)((t1 + 0x0)) = ((((unsigned char)(*(signed char *)((t3 + 0x0))) << 2) << 2) | (0x1 & t5));
                t6 = *(signed char *)((t3 + 0x2));
                t1 = (t1 + 0x1);
                t12 = t6;
                if (((unsigned char)t5 & 0x88) == 0) {
                    t7 = t6;
                    if ((signed char)t6 == 1) {
                        t7 = 0x2;
                    }
                    t12 = t7;
                    if ((signed char)t7 == -1) {
                        t12 = 0xFFFFFFFE;
                    }
                }
                t18 = (0x70 & (((signed char)t12 << 2) << 2));
                if ((int)(signed char)t12 > 0) {
                } else {
                    t18 = 0x0;
                    if ((int)(signed char)t12 < 0) {
                        t18 = (0x7 & (-(signed char)t12));
                    }
                }
                *(unsigned char *)((t1 + 0x0)) = (t18 | (0x88 & t5));
                t1 = (t1 + 0x1);
                *(unsigned char *)((t1 + 0x0)) = (*(signed char *)((t3 + 0x3)));
                t1 = (t1 + 0x1);
                t22 = t1;
                t1 = (t1 + 0x1);
                t25 = 0x0;
                if (((unsigned char)t5 & 0x88) != 0) {
                    t25 = (unsigned char)(*(signed char *)((t3 + 0x4)));
                }
                t2 = (t2 + 0x1);
                *(unsigned char *)((t22 + 0x0)) = t25;
                t3 = (t3 + 0x8);
                if ((unsigned int)t2 >= (unsigned int)a6) {
                    break;
                }
            }
        }
        t38 = kdSetSetCondition((*(int *)(((int)stk + 0))), 0x100, (((int)stk + 0) + 0x4), a6);
        t41 = 0x0;
        if ((int)t38 < 0) {
            return 0xFFFFFFFF;
        }
    }
    return t41;
}
