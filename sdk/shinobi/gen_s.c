/* Straight-line functions with calls and guards (batch gen_s): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

extern int _builtin_get_imask(void);
extern void _builtin_set_imask(int);
#pragma inline_asm(iaOcbp)
#pragma inline_asm(iaOcbwb)
void syCacheOCBP(int a4, int a5, int a6, int a7);
void syCacheOCWB(int a4, int a5, int a6, int a7);

void syCacheOCBP(int a4, int a5, int a6, int a7)
{
    int stk[6];
    register int t13;
    register int t4;
    register int t9;
    register int t12;
    register int t3;
    register int t8;
    register int t1;
    register int t23;
    register int t24;
    register int t14;

    if (a5 != 0) {
        if ((unsigned int)a5 >= (unsigned int)0x10000) {
            *(unsigned short *)(((int)stk + 16)) = (_builtin_get_imask());
            _builtin_set_imask(0xF);
            t1 = *(volatile int *)0xFF00001C;
            *(unsigned int *)(((int)stk + 20)) = (((unsigned int)t1 >> 7) & 0x1);
            t3 = 0x0;
            t4 = 0xFFFFFFF9;
            for (;;) {
                if ((unsigned int)0x2000 <= (unsigned int)t3) {
                    break;
                }
                t4 = t3;
                t4 = (t4 | 0xF4000000);
                t4 = (*(int *)((t4 + 0x0)));
                t4 = (t4 & 0x1FFFFC00);
                t4 = (t4 | t3);
                if (((unsigned int)((0x9FFFFFE0 & a4) & (~(0x80000000 & (0x9FFFFFE0 & a4)))) <= (unsigned int)t4) && ((unsigned int)t4 <= (unsigned int)(((a4 + a5) - 1) & 0x1FFFFFE0))) {
                    t4 = (t4 | (~(~(0x80000000 & (0x9FFFFFE0 & a4)))));
                    iaOcbp((void *)t4);
                }
                if (((((unsigned int)((unsigned int)((unsigned int)t1 >> 2) >> 2) >> 1) & 0x1) != 0) && (0xFE0 == t3)) {
                    break;
                }
                t3 = (t3 + 0x20);
            }
            if ((*(int *)(((int)stk + 20))) == 0) {
                *(int *)((int)stk + 8) = 0x1FFF;
                *(int *)((int)stk + 4) = 0x1FFFFC00;
                *(int *)((int)stk + 0) = 0xF4000000;
                t8 = 0x2000;
                t9 = t4;
                for (;;) {
                    if ((unsigned int)0x4000 <= (unsigned int)t8) {
                        break;
                    }
                    t9 = t8;
                    t9 = (t9 | 0xF4000000);
                    t9 = (*(int *)((t9 + 0x0)));
                    t9 = (t9 & 0x1FFFFC00);
                    t9 = (t9 | t8);
                    if (((unsigned int)((0x9FFFFFE0 & a4) & (~(0x80000000 & (0x9FFFFFE0 & a4)))) <= (unsigned int)t9) && ((unsigned int)t9 <= (unsigned int)(((a4 + a5) - 1) & 0x1FFFFFE0))) {
                        t9 = (t9 | (~(~(0x80000000 & (0x9FFFFFE0 & a4)))));
                        iaOcbp((void *)t9);
                    }
                    if (((((unsigned int)((unsigned int)((unsigned int)t1 >> 2) >> 2) >> 1) & 0x1) != 0) && (0x2FE0 == t8)) {
                        break;
                    }
                    t8 = (t8 + 0x20);
                }
            } else {
                *(int *)((int)stk + 8) = 0x1FFF;
                *(int *)((int)stk + 4) = 0x1FFFFC00;
                *(int *)((int)stk + 0) = 0xF4000000;
                t12 = 0x2000;
                t13 = t4;
                for (;;) {
                    if ((unsigned int)0x4000 <= (unsigned int)t12) {
                        break;
                    }
                    t13 = t12;
                    t13 = (t13 | 0xF4000000);
                    t13 = (*(int *)((t13 + 0x0)));
                    t13 = (t13 & 0x1FFFFC00);
                    t13 = (t13 | t12);
                    t14 = t12;
                    t14 = (t14 & 0x1FFF);
                    t13 = (t13 | t14);
                    t13 = (t13 | (((a4 + a5) - 1) & 0x1FFFFFE0));
                    if (((unsigned int)((0x9FFFFFE0 & a4) & (~(0x80000000 & (0x9FFFFFE0 & a4)))) <= (unsigned int)t13) && ((unsigned int)t13 <= (unsigned int)(((a4 + a5) - 1) & 0x1FFFFFE0))) {
                        t13 = (t13 | (~(~(0x80000000 & (0x9FFFFFE0 & a4)))));
                        iaOcbp((void *)t13);
                    }
                    if (((((unsigned int)((unsigned int)((unsigned int)t1 >> 2) >> 2) >> 1) & 0x1) != 0) && (0x2FE0 == t12)) {
                        break;
                    }
                    t12 = (t12 + 0x20);
                }
            }
            _builtin_set_imask((unsigned short)(*(short *)(((int)stk + 16))));
        } else {
            t23 = (0x9FFFFFE0 & a4);
            t24 = ((unsigned int)((unsigned int)((unsigned int)(((0x1F & a4) + a5) + 0x1F) >> 2) >> 2) >> 1);
            for (;;) {
                iaOcbp((void *)t23);
                t24 = (t24 - 0x1);
                t23 = (t23 + 0x20);
                if (t24 == 0) {
                    break;
                }
            }
        }
    }
}

void syCacheOCWB(int a4, int a5, int a6, int a7)
{
    int stk[6];
    register int t13;
    register int t4;
    register int t9;
    register int t12;
    register int t3;
    register int t8;
    register int t1;
    register int t23;
    register int t24;
    register int t14;

    if (a5 != 0) {
        if ((unsigned int)a5 >= (unsigned int)0x10000) {
            *(unsigned short *)(((int)stk + 16)) = (_builtin_get_imask());
            _builtin_set_imask(0xF);
            t1 = *(volatile int *)0xFF00001C;
            *(unsigned int *)(((int)stk + 20)) = (((unsigned int)t1 >> 7) & 0x1);
            t3 = 0x0;
            t4 = 0xFFFFFFF9;
            for (;;) {
                if ((unsigned int)0x2000 <= (unsigned int)t3) {
                    break;
                }
                t4 = t3;
                t4 = (t4 | 0xF4000000);
                t4 = (*(int *)((t4 + 0x0)));
                t4 = (t4 & 0x1FFFFC00);
                t4 = (t4 | t3);
                if (((unsigned int)((0x9FFFFFE0 & a4) & (~(0x80000000 & (0x9FFFFFE0 & a4)))) <= (unsigned int)t4) && ((unsigned int)t4 <= (unsigned int)(((a4 + a5) - 1) & 0x1FFFFFE0))) {
                    t4 = (t4 | (~(~(0x80000000 & (0x9FFFFFE0 & a4)))));
                    iaOcbwb((void *)t4);
                }
                if (((((unsigned int)((unsigned int)((unsigned int)t1 >> 2) >> 2) >> 1) & 0x1) != 0) && (0xFE0 == t3)) {
                    break;
                }
                t3 = (t3 + 0x20);
            }
            if ((*(int *)(((int)stk + 20))) == 0) {
                *(int *)((int)stk + 8) = 0x1FFF;
                *(int *)((int)stk + 4) = 0x1FFFFC00;
                *(int *)((int)stk + 0) = 0xF4000000;
                t8 = 0x2000;
                t9 = t4;
                for (;;) {
                    if ((unsigned int)0x4000 <= (unsigned int)t8) {
                        break;
                    }
                    t9 = t8;
                    t9 = (t9 | 0xF4000000);
                    t9 = (*(int *)((t9 + 0x0)));
                    t9 = (t9 & 0x1FFFFC00);
                    t9 = (t9 | t8);
                    if (((unsigned int)((0x9FFFFFE0 & a4) & (~(0x80000000 & (0x9FFFFFE0 & a4)))) <= (unsigned int)t9) && ((unsigned int)t9 <= (unsigned int)(((a4 + a5) - 1) & 0x1FFFFFE0))) {
                        t9 = (t9 | (~(~(0x80000000 & (0x9FFFFFE0 & a4)))));
                        iaOcbwb((void *)t9);
                    }
                    if (((((unsigned int)((unsigned int)((unsigned int)t1 >> 2) >> 2) >> 1) & 0x1) != 0) && (0x2FE0 == t8)) {
                        break;
                    }
                    t8 = (t8 + 0x20);
                }
            } else {
                *(int *)((int)stk + 8) = 0x1FFF;
                *(int *)((int)stk + 4) = 0x1FFFFC00;
                *(int *)((int)stk + 0) = 0xF4000000;
                t12 = 0x2000;
                t13 = t4;
                for (;;) {
                    if ((unsigned int)0x4000 <= (unsigned int)t12) {
                        break;
                    }
                    t13 = t12;
                    t13 = (t13 | 0xF4000000);
                    t13 = (*(int *)((t13 + 0x0)));
                    t13 = (t13 & 0x1FFFFC00);
                    t13 = (t13 | t12);
                    t14 = t12;
                    t14 = (t14 & 0x1FFF);
                    t13 = (t13 | t14);
                    t13 = (t13 | (((a4 + a5) - 1) & 0x1FFFFFE0));
                    if (((unsigned int)((0x9FFFFFE0 & a4) & (~(0x80000000 & (0x9FFFFFE0 & a4)))) <= (unsigned int)t13) && ((unsigned int)t13 <= (unsigned int)(((a4 + a5) - 1) & 0x1FFFFFE0))) {
                        t13 = (t13 | (~(~(0x80000000 & (0x9FFFFFE0 & a4)))));
                        iaOcbwb((void *)t13);
                    }
                    if (((((unsigned int)((unsigned int)((unsigned int)t1 >> 2) >> 2) >> 1) & 0x1) != 0) && (0x2FE0 == t12)) {
                        break;
                    }
                    t12 = (t12 + 0x20);
                }
            }
            _builtin_set_imask((unsigned short)(*(short *)(((int)stk + 16))));
        } else {
            t23 = (0x9FFFFFE0 & a4);
            t24 = ((unsigned int)((unsigned int)((unsigned int)(((0x1F & a4) + a5) + 0x1F) >> 2) >> 2) >> 1);
            for (;;) {
                iaOcbwb((void *)t23);
                t24 = (t24 - 0x1);
                t23 = (t23 + 0x20);
                if (t24 == 0) {
                    break;
                }
            }
        }
    }
}
