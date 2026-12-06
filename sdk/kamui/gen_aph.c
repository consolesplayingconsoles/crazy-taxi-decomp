/* Straight-line functions with calls and guards (batch gen_aph): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */


struct o0_int { int v; };
struct o0_uint { unsigned int v; };
struct o10_int { char p[0x10]; int v; };
struct o14_int { char p[0x14]; int v; };
struct o18_int { char p[0x18]; int v; };
struct o18_uint { char p[0x18]; unsigned int v; };
struct o1C_int { char p[0x1C]; int v; };
struct o1C_uint { char p[0x1C]; unsigned int v; };
struct o20_int { char p[0x20]; int v; };
struct o24_int { char p[0x24]; int v; };
struct o28_int { char p[0x28]; int v; };
struct o28_uint { char p[0x28]; unsigned int v; };
struct o2C_int { char p[0x2C]; int v; };
struct o2C_uint { char p[0x2C]; unsigned int v; };
struct o30_int { char p[0x30]; int v; };
struct o34_int { char p[0x34]; int v; };
struct o38_int { char p[0x38]; int v; };
struct o3C_int { char p[0x3C]; int v; };
struct o4_int { char p[0x4]; int v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o40_uint { char p[0x40]; unsigned int v; };
struct o44_uint { char p[0x44]; unsigned int v; };
struct o48_uint { char p[0x48]; unsigned int v; };
struct o4C_uint { char p[0x4C]; unsigned int v; };
struct o50_uint { char p[0x50]; unsigned int v; };
struct o54_uint { char p[0x54]; unsigned int v; };
struct o58_uint { char p[0x58]; unsigned int v; };
struct o5C_uint { char p[0x5C]; unsigned int v; };
struct o60_uint { char p[0x60]; unsigned int v; };
struct o64_uint { char p[0x64]; unsigned int v; };
struct o68_uint { char p[0x68]; unsigned int v; };
struct o6C_uint { char p[0x6C]; unsigned int v; };
struct o70_uint { char p[0x70]; unsigned int v; };
struct o8_int { char p[0x8]; int v; };
struct oC_int { char p[0xC]; int v; };
int kmiWriteFBRegister(void);
int kmiFBgetfreemem(int a4, int a5, int a6, int a7);

int kmiFBgetfreemem(int a4, int a5, int a6, int a7)
{
    int stk[8];
    register int t103;
    register int t102;
    register int t73;
    register int t16;
    register int t52;
    register int t71;
    register int t1;
    register int t15;
    register int t36;
    register int t51;
    register int t72;
    register int t106;
    register int t8;
    register int t28;
    register int t105;
    register int t0;
    register int t7;
    register int t13;
    register int t34;
    register int t17;
    register int t35;
    register int t47;
    register int t43;
    register int t49;
    register int t50;
    register int t70;
    register int t128;
    register int t131;
    register int t14;
    register int t11;
    register int t31;

    *(unsigned int *)(((int)stk + 28)) = 0x0;
    *(unsigned int *)(((int)stk + 16)) = 0x0;
    *(unsigned int *)(((int)stk + 24)) = 0x0;
    *(unsigned int *)(((int)stk + 20)) = 0x0;
    *(unsigned int *)(((int)stk + 8)) = 0x0;
    *(unsigned int *)(((int)stk + 4)) = 0x0;
    *(unsigned int *)(((int)stk + 12)) = 0x0;
    t0 = (((struct o8_int *)0xC177FBC)->v);
    if (t0 != 0) {
        t1 = t0;
        for (;;) {
            if ((int)(*(int *)((t1 + 0x10))) > (int)(*(int *)(((int)stk + 4)))) {
                *(unsigned int *)(((int)stk + 4)) = (*(int *)((t1 + 0x10)));
            }
            t7 = *(int *)(((int)stk + 20));
            t8 = *(int *)((t1 + 0x10));
            *(unsigned int *)(((int)stk + 20)) = (t7 + t8);
            t1 = (*(int *)((t1 + 0x8)));
            if (t1 == 0) {
                break;
            }
        }
        t11 = (t7 + t8);
        t34 = t8;
    }
    t13 = (((struct o0_int *)0xC177FBC)->v);
    if (t13 != 0) {
        t15 = t11;
        t16 = t13;
        for (;;) {
            t17 = *(short *)((t16 + 0x0));
            t28 = (unsigned short)t17;
            if (((unsigned short)t17 & 0x4) == 0) {
                t15 = (*(int *)((t16 + 0x10)));
                t14 = (*(int *)(((int)stk + 4)));
                if ((int)t15 > (int)t14) {
                    *(unsigned int *)(((int)stk + 4)) = (*(int *)((t16 + 0x10)));
                }
                t15 = (*(int *)(((int)stk + 16)));
                t28 = *(int *)((t16 + 0x10));
                t15 = (t15 + t28);
                *(unsigned int *)(((int)stk + 16)) = t15;
            }
            t16 = (*(int *)((t16 + 0x8)));
            if (t16 == 0) {
                break;
            }
        }
        t31 = t14;
        t34 = t28;
    }
    *(unsigned int *)(((int)stk + 0)) = 0xC177FD0;
    t35 = (((struct o1C_int *)0xC177FBC)->v);
    t47 = t34;
    if (t35 != 0) {
        t36 = t35;
        for (;;) {
            if ((int)(*(int *)((t36 + 0x10))) > (int)(*(int *)(((int)stk + 8)))) {
                *(unsigned int *)(((int)stk + 8)) = (*(int *)((t36 + 0x10)));
            }
            t43 = *(int *)((t36 + 0x10));
            *(unsigned int *)(((int)stk + 24)) = ((*(int *)(((int)stk + 24))) + t43);
            t36 = (*(int *)((t36 + 0x8)));
            if (t36 == 0) {
                break;
            }
        }
        t47 = t43;
    }
    t49 = *(int *)(((*(int *)(((int)stk + 0))) + 0x0));
    if (t49 != 0) {
        t50 = t31;
        t51 = t47;
        t52 = t49;
        for (;;) {
            if (((unsigned short)(*(short *)((t52 + 0x0))) & 0x4) == 0) {
                t51 = (*(int *)((t52 + 0x10)));
                t50 = (*(int *)(((int)stk + 8)));
                if ((int)t51 > (int)t50) {
                    t51 = (*(int *)((t52 + 0x10)));
                    *(unsigned int *)(((int)stk + 8)) = t51;
                }
                t51 = (*(int *)((t52 + 0x10)));
                *(unsigned int *)(((int)stk + 28)) = ((*(int *)(((int)stk + 28))) + t51);
            }
            t52 = (*(int *)((t52 + 0x8)));
            if (t52 == 0) {
                break;
            }
        }
    }
    t70 = (((struct o28_int *)0xC177FBC)->v);
    if (t70 != 0) {
        t71 = 0xC177FE4;
        t72 = t70;
        for (;;) {
            t73 = *(short *)((t72 + 0x0));
            t102 = 0x90;
            t103 = 0x10;
            if (((unsigned short)t73 & 0xF000) != 0x1000) {
                t102 = 0xA0;
                t103 = 0x10;
                if (((unsigned short)t73 & 0xF000) != 0x2000) {
                    t102 = 0xC0;
                    t103 = 0x10;
                    if (((unsigned short)t73 & 0xF000) != 0x3000) {
                        t102 = 0xE0;
                        t103 = 0x10;
                        if (((unsigned short)t73 & 0xF000) != 0x4000) {
                            t102 = 0x200;
                            t103 = 0x8;
                            if (((unsigned short)t73 & 0xF000) != 0x5000) {
                                t102 = 0x360;
                                t103 = 0x4;
                                if (((unsigned short)t73 & 0xF000) != 0x6000) {
                                    t102 = 0x800;
                                    t103 = 0x2;
                                    if (((unsigned short)t73 & 0xF000) != 0x7000) {
                                        t102 = 0xD60;
                                        t103 = 0x1;
                                        if (((unsigned short)t73 & 0xF000) != 0x8000) {
                                            t102 = 0x0;
                                            t103 = 0x0;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            *(unsigned int *)(((int)stk + 0)) = 0x0;
            if ((int)t103 > 0) {
                t105 = (t72 + 0xC);
                t106 = 0xF000;
                for (;;) {
                    t71 = (*(int *)((t105 + 0x0)));
                    if (t71 == 0) {
                        t106 = (*(int *)(((int)stk + 12)));
                        t106 = (t106 + t102);
                        *(unsigned int *)(((int)stk + 12)) = t106;
                    }
                    t71 = (*(int *)(((int)stk + 0)));
                    t71 = (t71 + 0x1);
                    *(unsigned int *)(((int)stk + 0)) = t71;
                    t105 = (t105 + 0x4);
                    if ((int)t71 >= (int)t103) {
                        break;
                    }
                }
            }
            t72 = (*(int *)((t72 + 0x4)));
            if (t72 != 0) continue;
            break;
        }
    }
    *(unsigned int *)((a4 + 0x0)) = ((*(int *)(((int)stk + 20))) + (*(int *)(((int)stk + 16))));
    *(unsigned int *)((a5 + 0x0)) = ((*(int *)(((int)stk + 24))) + (*(int *)(((int)stk + 28))));
    *(unsigned int *)((a6 + 0x0)) = (*(int *)(((int)stk + 12)));
    t128 = *(int *)(((int)stk + 8));
    t131 = t128;
    if ((int)(*(int *)(((int)stk + 4))) < (int)t128) {
    } else {
        t131 = (*(int *)(((int)stk + 4)));
    }
    *(unsigned int *)((a7 + 0x0)) = t131;
    return 0x0;
}
