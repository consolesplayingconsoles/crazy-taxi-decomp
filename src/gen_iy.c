/* Straight-line functions with calls and guards (batch gen_iy): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int abs(int);

int courseStatusGet(int a4, int a5, int a6, int a7);

int courseStatusGet(int a4, int a5, int a6, int a7)
{
    int stk[5];
    register int t17;
    register int t65;
    register int t16;
    register int t19;
    register int t66;
    register int t5;
    register int t15;
    register int t64;
    register int t18;
    register int t1;
    register int t3;
    register int t25;
    register int t32;
    register int t36;
    register int t72;
    register int t79;
    register int t14;
    register int t34;
    register int t81;

    *(unsigned int *)(((int)stk + 0)) = a5;
    *(unsigned int *)(((int)stk + 16)) = a7;
    *(unsigned int *)(((int)stk + 8)) = 0x0;
    t1 = *(int *)((((a4 << 2) << 1) + 0xC2A3A40));
    t3 = abs((*(int *)(((int)stk + 16))));
    *(unsigned int *)(((int)stk + 4)) = t3;
    *(unsigned int *)(((int)stk + 12)) = ((int)t3 >> 5);
    t5 = *(int *)0xC2A6690;
    if ((int)(*(int *)(((int)stk + 16))) >= 0) {
        t14 = *(int *)(((*(int *)((((((a4 << 1) + a4) << 2) + t5) + 0x4))) + 0x0));
        if ((int)(*(int *)(((int)stk + 4))) >= 0) {
            t15 = 0x0;
            t16 = t14;
            t17 = a4;
            t18 = a6;
            t19 = t1;
            for (;;) {
                if (((*(int *)((t19 + (((int)(*(int *)(((int)stk + 0))) >> 5) << 2)))) & ((int)0x1 << (int)((*(int *)(((int)stk + 0))) & 0x1F))) != 0) {
                    t25 = t15;
                    if (t15 != 0) {
                        t25 = (((int)(t15 - 1) << (int)(-(*(int *)(((int)stk + 12))))) + 0x1);
                    }
                    *(unsigned int *)(((int)stk + 8)) = ((*(int *)(((int)stk + 8))) | ((int)0x1 << (int)t25));
                }
                t32 = *(int *)(((int)stk + 0));
                *(unsigned int *)(((int)stk + 0)) = (t32 + 0x1);
                if ((int)(t32 + 0x1) >= (int)t16) {
                    t34 = ((t17 << 1) + t17);
                    t36 = t17;
                    t17 = t18;
                    t17 = (t17 << 1);
                    t17 = (t17 + ((*(int *)((((t34 << 2) + t5) + 0x8))) + 0x4));
                    t17 = (*(short *)((t17 + 0x0)));
                    t17 = (unsigned short)t17;
                    if (t17 == 0) {
                        t18 = (t18 + 0x1);
                        t17 = t18;
                        t17 = (t17 & 0x1);
                        t17 = (t17 << 1);
                        t17 = (t17 + ((*(int *)((((((t36 << 1) + t36) << 2) + t5) + 0x8))) + 0x4));
                        t17 = (*(short *)((t17 + 0x0)));
                        t17 = (unsigned short)t17;
                    }
                    t16 = t17;
                    t16 = (t16 << 1);
                    t16 = (t16 + t17);
                    t19 = t17;
                    t16 = (t16 << 2);
                    t19 = (t19 << 2);
                    t16 = (t16 + t5);
                    t19 = (t19 << 1);
                    t16 = (*(int *)((t16 + 0x4)));
                    t16 = (*(int *)((t16 + 0x0)));
                    *(unsigned int *)(((int)stk + 0)) = 0x0;
                    t19 = (*(int *)((t19 + 0xC2A3A40)));
                    if (t19 != 0) {
                    } else {
                        return (*(int *)(((int)stk + 8)));
                    }
                }
                t15 = (t15 + 0x1);
                if ((int)t15 > (int)(*(int *)(((int)stk + 4)))) {
                    break;
                }
            }
        }
    } else {
        if ((int)(*(int *)(((int)stk + 4))) >= 0) {
            t64 = 0x0;
            t65 = a4;
            t66 = t1;
            for (;;) {
                if (((*(int *)((t66 + (((int)(*(int *)(((int)stk + 0))) >> 5) << 2)))) & ((int)0x1 << (int)((*(int *)(((int)stk + 0))) & 0x1F))) != 0) {
                    t72 = t64;
                    if (t64 != 0) {
                        t72 = (((int)(t64 - 1) << (int)(-(*(int *)(((int)stk + 12))))) + 0x1);
                    }
                    *(unsigned int *)(((int)stk + 8)) = ((*(int *)(((int)stk + 8))) | ((int)0x1 << (int)t72));
                }
                t79 = *(int *)(((int)stk + 0));
                *(unsigned int *)(((int)stk + 0)) = (t79 - 1);
                if ((int)(t79 - 1) < 0) {
                    t81 = t65;
                    t65 = (t65 << 1);
                    t65 = (t65 + t81);
                    t65 = (t65 << 2);
                    t65 = (t65 + t5);
                    t65 = (*(int *)((t65 + 0x8)));
                    t65 = (unsigned short)(*(short *)((t65 + 0x8)));
                    t66 = t65;
                    t66 = (t66 << 2);
                    t66 = (t66 << 1);
                    *(unsigned int *)(((int)stk + 0)) = ((*(int *)(((*(int *)((((((t65 << 1) + t65) << 2) + t5) + 0x4))) + 0x0))) - 1);
                    t66 = (*(int *)((t66 + 0xC2A3A40)));
                    if (t66 != 0) {
                    } else {
                        break;
                    }
                }
                t64 = (t64 + 0x1);
                if ((int)t64 > (int)(*(int *)(((int)stk + 4)))) {
                    break;
                }
            }
        }
    }
    return (*(int *)(((int)stk + 8)));
}
