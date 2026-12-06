/* Straight-line functions with calls and guards (batch gen_cc): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

typedef struct { int w[12]; } Stk12;
struct o44_int { char p[0x44]; int v; };
int buIsFormat(int);
int gdFsGetLE4(int);
int gdFsGetTokenSize(int, int, int);
int gdFsMemcpy(int, int, int);
int gdFsReadWG(int, int, int);
int gdFsStrncmpi(int, int, int);
int kdGetDevice(int);
int kdGetStatus(int, int);
int kdIsChanged(int);
int kdSetBlockRead(int, int, int, int, int);
int search_fat(int, int);
int search_fat_free_xross(int);
int set_fat(int, int);
int syRtcMakeAgeOfMoon(int);
extern int syRtcMakeDayOfWeek();
int vmsfb_sleep(void);
int vmsfs_memcpyl(int, int, int);
int vmsfs_unmount(int);
int vmsfs_write_retry(int, int, int);
int vmsio_ismount(int);
int vmsio_isready(int);
int syRtcCountToDate(int a4, int a5);
int gdFsSearchPath_dds(int a4, int a5, int a6, int a7, int a8);
int vmsio_block_read(int a4, int a5, int a6);
int vmsfs_fwrite1(int a4, int a5);

int vmsio_block_read(int a4, int a5, int a6)
{
    int stk[3];
    register int t2;
    register int t5;
    register int t6;
    register int t25;
    register int t13;
    register int t0;
    register int t10;
    register int t12;
    register int t15;
    register int t18;
    register int t26;

    *(unsigned int *)(((int)stk + 8)) = a5;
    *(unsigned int *)(((int)stk + 0)) = a6;
    t0 = vmsio_ismount(a4);
    if (t0 != 0) {
        t2 = *(int *)(((a4 << 2) + 0xC176948));
        kdGetDevice(t2);
        t5 = *(int *)(((int)stk + 0));
        *(unsigned int *)(((int)stk + 0)) = 0x0;
        t6 = 0x0;
        for (;;) {
            if ((int)(*(int *)(((int)stk + 0))) >= (int)(*(int *)(((*(int *)((((a4 * 0x148) + 0xC2EE990) + 0x1C))) + 0x3C)))) {
                return 0x0;
            }
            for (;;) {
                t10 = kdIsChanged(t2);
                if (t10 == 0) {
                    t12 = (*(int *)(((int)stk + 8)));
                    t13 = kdSetBlockRead(t2, 0x2, 0x0, t6, t12);
                    if ((int)t13 < 0) {
                        vmsfb_sleep();
                        continue;
                    }
                    for (;;) {
                        t15 = kdGetStatus(t2, t13);
                        if (t15 == 0) {
                            vmsfb_sleep();
                            continue;
                        }
                        break;
                    }
                    *(unsigned int *)(((int)stk + 4)) = (kdGetDevice(t2));
                    t18 = kdIsChanged(t2);
                    if (t18 != 0) {
                        return 0xFFFFFF30;
                    }
                    t25 = *(signed char *)(((*(int *)(((int)stk + 4))) + 0x4));
                    t26 = *(int *)(((*(int *)(((int)stk + 4))) + 0x8));
                    if ((unsigned char)t25 != 8) {
                        if ((unsigned char)t25 != 0xFC) {
                            if ((unsigned char)t25 == 0xFB) {
                                return 0xFFFF0000;
                            }
                            return 0xFFFFFF01;
                        }
                        continue;
                    }
                    break;
                }
                return 0xFFFFFF30;
            }
            vmsfs_memcpyl(t5, (t26 + 0xC), ((((struct o44_int *)((*(int *)((((a4 * 0x148) + 0xC2EE990) + 0x1C)))))->v)));
            t6 = (t6 + 0x1);
            t5 = (t5 + ((((struct o44_int *)((*(int *)((((a4 * 0x148) + 0xC2EE990) + 0x1C)))))->v)));
            *(unsigned int *)(((int)stk + 0)) = ((*(int *)(((int)stk + 0))) + 0x1);
        }
    }
    vmsfb_sleep();
    return 0xFFFFFF01;
}

int vmsfs_fwrite1(int a4, int a5)
{
    register int t7;
    register int t3;
    register int t5;
    register int t1;
    register int t0;
    register int t2;
    register int t4;
    register int t6;
    register int t8;
    register int t9;

    t0 = vmsio_isready((*(int *)((a4 + 0x28))));
    if (t0 == 0) {
        vmsfs_unmount((*(int *)((a4 + 0x28))));
        return 0xFFFFFF01;
    } else {
        t1 = vmsio_ismount((*(int *)((a4 + 0x28))));
        t2 = 0xFFFFFF01;
        if (t1 != 0) {
            t1 = 0xFFFFFF01;
            if ((*(signed char *)((((*(int *)((a4 + 0x28))) * 0x148) + 0xC2EE998))) == 0) {
            } else {
                t3 = buIsFormat((*(int *)((a4 + 0x28))));
                t4 = 0xFFFFFF03;
                if ((int)t3 < 0) {
                } else {
                    t3 = *(int *)((a4 + 0x28));
                    t5 = search_fat_free_xross(t3);
                    t6 = 0xFFFFFF04;
                    if ((int)t5 >= 0) {
                        t7 = vmsfs_write_retry(t3, t5, a5);
                        if ((int)t7 < 0) {
                            t8 = t7;
                            if (t7 == 0xFFFFFF01) {
                            } else {
                                t7 = t5;
                                for (;;) {
                                    set_fat(t3, t7);
                                    t7 = (search_fat(t3, 0xFFFC));
                                    if ((int)t7 < 0) {
                                        break;
                                    }
                                    t9 = vmsfs_write_retry(t3, t7, a5);
                                    if (t9 == 0) {
                                        set_fat(t3, t7);
                                        if ((*(int *)((a4 + 0x38))) == 0xFFFF) {
                                            *(unsigned int *)((a4 + 0x38)) = (short)t7;
                                        } else {
                                            set_fat(t3, (*(int *)((a4 + 0x3C))));
                                        }
                                        *(unsigned int *)((a4 + 0x3C)) = (short)t7;
                                        *(unsigned int *)((a4 + 0x30)) = ((*(int *)((a4 + 0x30))) + 0x1);
                                        return 0x0;
                                    }
                                }
                                t8 = 0xFFFFFF04;
                            }
                            t7 = t8;
                        } else {
                            set_fat(t3, t5);
                            if ((*(int *)((a4 + 0x38))) == 0xFFFF) {
                                *(unsigned int *)((a4 + 0x38)) = (short)t5;
                            } else {
                                set_fat(t3, (*(int *)((a4 + 0x3C))));
                            }
                            *(unsigned int *)((a4 + 0x3C)) = (short)t5;
                            *(unsigned int *)((a4 + 0x30)) = ((*(int *)((a4 + 0x30))) + 0x1);
                            t7 = 0x0;
                        }
                        t6 = t7;
                    }
                    t4 = t6;
                }
                t1 = t4;
            }
            t2 = t1;
        }
        return t2;
    }
    return t0;
}
