/* Straight-line functions with calls and guards (batch gen_cu): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_int { int v; };
struct o0_uint { unsigned int v; };
struct o10_uint { char p[0x10]; unsigned int v; };
struct o14_int { char p[0x14]; int v; };
struct o14_uint { char p[0x14]; unsigned int v; };
struct o18_uint { char p[0x18]; unsigned int v; };
struct o1C_int { char p[0x1C]; int v; };
struct o1C_uint { char p[0x1C]; unsigned int v; };
struct o20_uint { char p[0x20]; unsigned int v; };
struct o24_uint { char p[0x24]; unsigned int v; };
struct o28_int { char p[0x28]; int v; };
struct o28_uint { char p[0x28]; unsigned int v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o8_int { char p[0x8]; int v; };
struct o8_uint { char p[0x8]; unsigned int v; };
struct oC_uint { char p[0xC]; unsigned int v; };
int VQAllocEntry(void);
int VQDeQueueEntry(int, int);
int VQEnQueueTop(int, int);
int VQalloc(int, int, int);
int kmiFBfree(int);
extern int kmytex_FBDeQueueEntry();
int kmytex_FBEnQueueEntry(int, int, int);
int kmytex_FBFreeEntry(int);
int kmytex_GetSmallVQprofile(int, int);
int kmytex_VQFreeEntry(int);
int kmiVQalloc(int a4);
int kmiVQFBfree(int a4);
int FBSortQueue(int a4, int a5, float f4, float f5, float f6, float f7);
int kmiFBreset(void);
int kmiFBgetfreememEx(int a4, int a5);

int kmiVQalloc(int a4)
{
    int stk[7];
    register int t30;
    register int t3;
    register int t5;
    register int t23;
    register int t2;
    register int t7;
    register int t31;
    register int t9;
    register int t57;
    register int t1;
    register int t35;
    register int t40;
    register int t22;
    register int t45;
    register int t8;
    register int t4;
    int t12;
    register int t6;
    register int t67;

    kmytex_GetSmallVQprofile((((int)stk + 0) + 0x8), a4);
    t1 = *(int *)0xC177FE4;
    t23 = 0x0;
    if (t1 != 0) {
        t3 = t1;
        t5 = t4;
        t7 = t6;
        t9 = 0x0;
        for (;;) {
            if ((((unsigned short)(*(short *)((t3 + 0x0))) & 0xF000) == (*(int *)(((int)stk + 8)))) && (t12 = *(int *)(((int)stk + 24)), t7 = t12, t5 = 0x0, (unsigned int)0x0 < (unsigned int)t7)) {
                for (;;) {
                    t2 = t5;
                    t2 = (t2 << 2);
                    t2 = (t2 + (t3 + 0xC));
                    if ((*(int *)((t2 + 0x0))) == 0) {
                        t8 = t5;
                        t9 = t3;
                        t3 = 0x0;
                        t5 = t7;
                    }
                    t5 = (t5 + 0x1);
                    if ((unsigned int)t5 >= (unsigned int)t7) {
                        break;
                    }
                }
            }
            if (t9 == 0) {
                t3 = (*(int *)((t3 + 0x4)));
            }
            if (t3 == 0) {
                break;
            }
        }
        t22 = t8;
        t23 = t9;
    }
    if (t23 == 0) {
        t30 = VQAllocEntry();
        t57 = 0x3;
        if (t30 != 0) {
            t31 = (t30 + 0xC);
            for (;;) {
                *(unsigned int *)((t31 + 0x0)) = 0x0;
                t31 = (t31 + 0x4);
                if ((unsigned int)t31 >= (unsigned int)(t30 + 0x4C)) {
                    break;
                }
            }
            VQEnQueueTop(0xC177FE4, t30);
            *(unsigned short *)((t30 + 0x0)) = ((*(short *)((t30 + 0x0))) | (*(int *)(((int)stk + 8))));
            t35 = *(int *)(((int)stk + 20));
            if (((*(int *)0xC2EA684) & 4) != 0) {
                kmiFBgetfreememEx(((int)stk + 0), (((int)stk + 0) + 0x4));
                t40 = 0x0;
                if ((int)(*(int *)(((int)stk + 0))) < (int)(*(int *)(((int)stk + 4)))) {
                    t40 = 0x1;
                }
                t45 = (VQalloc(t40, t35, t30));
            } else {
                t45 = (VQalloc(0x1, t35, t30));
            }
            if (t45 != 0) {
                kmytex_VQFreeEntry(t30);
                t57 = 0x3;
            } else {
                *(unsigned int *)((a4 + 0x1C)) = (((0x0 * ((unsigned int)(*(int *)(((int)stk + 12))) >> 2)) << 2) + (*(int *)((t30 + 0x8))));
                *(unsigned int *)(((0x0 + (t30 + 0xC)) + 0x0)) = a4;
                *(unsigned short *)((t30 + 0x0)) = ((*(short *)((t30 + 0x0))) | 0x2);
                t57 = 0x0;
            }
        }
        return t57;
    } else {
        *(unsigned int *)((a4 + 0x1C)) = (((t22 * ((unsigned int)(*(int *)(((int)stk + 12))) >> 2)) << 2) + (*(int *)((t23 + 0x8))));
        *(unsigned int *)((((t22 << 2) + (t23 + 0xC)) + 0x0)) = a4;
        *(unsigned short *)((t23 + 0x0)) = ((*(short *)((t23 + 0x0))) | 0x2);
        return 0x0;
    }
    return t67;
}

int kmiVQFBfree(int a4)
{
    int stk[5];
    register int t8;
    register int t4;
    register int t29;
    register int t3;
    int t6;
    register int t35;
    register int t2;
    register int t9;
    register int t61;
    register int t1;
    register int t34;
    register int t41;
    register int t36;
    register int t46;
    register int t37;
    register int t27;
    register int t7;
    register int t5;

    kmytex_GetSmallVQprofile(((int)stk + 0), a4);
    t1 = *(int *)0xC177FE4;
    t2 = *(int *)(((int)stk + 16));
    t29 = 0x0;
    if (t1 != 0) {
        t4 = t1;
        t6 = t5;
        t9 = 0x0;
        for (;;) {
            if ((((unsigned short)(*(short *)((t4 + 0x0))) & 0xF000) == (*(int *)(((int)stk + 0)))) && (t6 = 0x0, (unsigned int)0x0 < (unsigned int)t2)) {
                for (;;) {
                    t3 = t6;
                    t3 = (t3 << 2);
                    t3 = (t3 + (t4 + 0xC));
                    if ((*(int *)((t3 + 0x0))) != 0) {
                        t8 = (*(int *)(((int)stk + 4)));
                        t8 = ((unsigned int)t8 >> 2);
                        t8 = (t6 * t8);
                        t8 = (t8 << 2);
                        t8 = (t8 + (*(int *)((t4 + 0x8))));
                        if (t8 == (*(int *)((a4 + 0x1C)))) {
                            t7 = t6;
                            t9 = t4;
                            t4 = 0x0;
                            t6 = t2;
                        }
                    }
                    t6 = (t6 + 0x1);
                    if ((unsigned int)t6 >= (unsigned int)t2) {
                        break;
                    }
                }
            }
            if (t9 == 0) {
                t4 = (*(int *)((t4 + 0x4)));
            }
            if (t4 == 0) {
                break;
            }
        }
        t27 = t7;
        t29 = t9;
    }
    t61 = 0x7;
    if (t29 != 0) {
        *(unsigned int *)((((t27 << 2) + (t29 + 0xC)) + 0x0)) = 0x0;
        t34 = *(int *)(((int)stk + 16));
        t41 = 0x0;
        if ((unsigned int)0x0 < (unsigned int)t34) {
            t35 = 0x0;
            t36 = 0x0;
            for (;;) {
                t37 = *(int *)((((t35 << 2) + (t29 + 0xC)) + 0x0));
                t35 = (t35 + 0x1);
                if (t37 != 0) {
                    t36 = 0x1;
                }
                if ((unsigned int)t35 >= (unsigned int)t34) {
                    break;
                }
            }
            t41 = t36;
        }
        t61 = 0x0;
        if (t41 == 0) {
            t46 = kmiFBfree((*(int *)((t29 + 0x8))));
            t61 = t46;
            if (t46 != 0) {
            } else {
                VQDeQueueEntry(0xC177FE4, t29);
                kmytex_VQFreeEntry(t29);
                return 0x0;
            }
        }
    }
    return t61;
}

int FBSortQueue(int a4, int a5, float f4, float f5, float f6, float f7)
{
    int stk[1];
    register int t25;
    register int t3;
    register int t4;
    register int t26;
    register int t2;
    register int t31;
    register int t24;
    register int t27;
    register int t28;
    register int t36;
    register int t22;
    register int t37;
    register int t29;
    register int t30;
    register int t6;
    register int t11;
    register int t48;
    register int t23;
    register int t15;
    register int t16;
    register int t17;
    register int t18;
    register int t20;
    register int t41;
    register int t42;
    register int t45;
    register int t12;
    register int t67;

    if ((*(int *)((a4 + 0x0))) != 0) {
        t4 = *(int *)((a4 + 0x0));
        t2 = t4;
        t3 = 0x0;
        for (;;) {
            t6 = *(int *)((t4 + 0xC));
            if ((int)(*(int *)((t2 + 0xC))) > (int)t6) {
                t4 = t2;
            }
            t2 = (*(int *)((t2 + 0x8)));
            t3 = (t3 + 0x1);
            if (t2 == 0) {
                break;
            }
        }
        if ((int)t3 > (int)0x1) {
            t11 = *(int *)((a5 + 0x0));
            if (t11 != t4) {
                t12 = ((int (*)(int, int, int, float, float, float, float))(kmytex_FBDeQueueEntry))(a4, a5, t4, f4, f5, f6, f7);
                t15 = (kmytex_FBEnQueueEntry(a5, t4, (*(int *)((a5 + 0x0)))));
            } else {
                t16 = t11;
                t17 = 0x1;
                t18 = t6;
                t20 = a5;
            }
            *(unsigned int *)(((int)stk + 0)) = 0x0;
            t48 = t15;
            if ((int)(t3 - 2) > 0) {
                t22 = t15;
                t23 = t16;
                t24 = t17;
                t25 = t18;
                t26 = t20;
                t27 = (t3 - 2);
                for (;;) {
                    t28 = *(int *)((a4 + 0x0));
                    t36 = t28;
                    t37 = t28;
                    if ((int)t27 > 0) {
                        t29 = 0x0;
                        t30 = t28;
                        t31 = t28;
                        for (;;) {
                            t31 = (*(int *)((t31 + 0x8)));
                            t25 = (*(int *)((t30 + 0xC)));
                            t24 = (*(int *)((t31 + 0xC)));
                            t29 = (t29 + 0x1);
                            if ((int)t24 > (int)t25) {
                                t30 = t31;
                            }
                            if ((int)t29 >= (int)t27) {
                                break;
                            }
                        }
                        t36 = t30;
                        t37 = t31;
                    }
                    if (t37 != t36) {
                        t26 = a5;
                        t22 = (((int (*)(int, int, int))(kmytex_FBDeQueueEntry))(a4, t26, t36));
                        t26 = t36;
                        t22 = (kmytex_FBEnQueueEntry(a5, t26, t37));
                    } else {
                        t41 = t23;
                        t42 = t24;
                        t45 = t26;
                    }
                    t23 = t41;
                    t24 = t42;
                    t25 = (*(int *)(((int)stk + 0)));
                    t26 = t45;
                    t27 = (t27 - 1);
                    t25 = (t25 + 0x1);
                    *(unsigned int *)(((int)stk + 0)) = t25;
                    if ((int)t25 >= (int)(t3 - 2)) {
                        break;
                    }
                }
                t48 = t22;
            }
            return t48;
        }
    }
    return t67;
}
