/* Straight-line functions with calls and guards (batch gen_et): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int CheckKyakuArea(int, int);
int CheckNumRideon(void);
int nlSpriteSetGarbagedTextureOnce_Sub(int, int, int);
int kmytex_FBFreeEntry(int);
int kmytex_VQFreeEntry(int);
int kmiResetBoard(void);
int kmiWriteRegister(int, int);
int kmytex_FBEnQueueEntry(int, int, int);
int mwRnaErrCallFunc(int, ...);
int mwlRnaIsCopyEnd(int);
int nlObjPutLoadTextureOnce_Sub(int, int, int, int, int);
int kyakuInDestArea(int a4);
int kmiDiscardRenderPipeline(void);
int kmStopDisplayFrameBuffer(void);
int mwlRnaWaitTransEnd(int a4);
int nlSpriteSetGarbagedTexture(int a4);
int nlSpriteSetGarbagedTextureGI(int a4);
int nlObjPutLoadTextureGI(int a4, int a5);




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
int kmytex_GetSmallVQprofile(int, int);
int kmiVQalloc(int a4);
int kmiVQFBfree(int a4);
int FBSortQueue(int a4, int a5, float f4, float f5, float f6, float f7);
int kmiFBreset(void);
int kmiFBgetfreememEx(int a4, int a5);

int kmiDiscardRenderPipeline(void)
{
    int t0;
    int t1;
    int t2;
    int t3;
    int t4;
    int t5;
    int t13;
    int t26;
    int t14;
    int t22;
    int t15;
    int t16;
    int t17;
    int t18;
    int t19;
    int t20;
    int t21;

    *(unsigned int *)0xC2EA9CC = 0x0;
    *(unsigned int *)0xC2EA9D0 = 0xFFFFFFFF;
    *(unsigned int *)0xC2EA9D4 = 0xFFFFFFFF;
    *(unsigned int *)0xC2EA9D8 = 0xFFFFFFFF;
    *(unsigned int *)0xC2EA9DC = 0x0;
    *(unsigned int *)0xC2EA9E0 = 0x0;
    *(unsigned int *)0xC2EA9E4 = 0x0;
    *(unsigned int *)0xC2EA9F0 = 0x0;
    t0 = *(int *)0xC2EA888;
    if (t0 != 0) {
        for (;;) {
            t1 = *(int *)0xC2EA8E8;
            t2 = *(int *)0xC2EA8EC;
            t3 = ((int (*)(int))(t1))(t2);
            t4 = *(int *)0xC2EA9F0;
            if ((unsigned int)t4 <= (unsigned int)0xA) {
                t5 = *(int *)0xC2EA888;
                
                continue;
            }
        }
    }
    t13 = *(int *)0xC2EA9C4;
    t26 = 0xC2EA9C4;
    if (t13 == 0) {
        *(unsigned int *)0xC2EA9F0 = 0x0;
        t14 = *(int *)0xC2EA88C;
        t22 = 0xC2EA9C4;
        if (t14 != 0) {
            for (;;) {
                t15 = *(int *)0xC2EA8E8;
                t16 = *(int *)0xC2EA8EC;
                t17 = ((int (*)(int))(t15))(t16);
                t18 = *(int *)0xC2EA9F0;
                if ((unsigned int)t18 <= (unsigned int)0xA) {
                    t19 = *(int *)0xC2EA88C;
                    if (t19 == 0) {
                        t20 = 0xC2EA88C; t21 = t19; break;
                    }
                    continue;
                }
                t20 = t17; break;
            }
            t22 = t20;
        }
        t26 = t22;
    }
    *(unsigned int *)0xC2EA88C = 0x0;
    *(unsigned int *)0xC2EA888 = 0x0;
    return t26;
}


int kmStopDisplayFrameBuffer(void)
{
    int t0;
    int t2;
    int t6;
    int t8;
    int t10;
    int t11;

    t0 = *(int *)0xC2EA948;
    kmiWriteRegister(0x44, (t0 & 0xFFFFFFFE));
    t2 = *(int *)0xC2EA984;
    kmiWriteRegister(0xE8, (t2 | 0x8));
    kmiDiscardRenderPipeline();
    kmiResetBoard();
    t6 = *(int *)0xC2EA948;
    kmiWriteRegister(0x44, (t6 & 0xFFFFFFFE));
    t8 = *(int *)0xC2EA984;
    kmiWriteRegister(0xE8, (t8 | 0x8));
    t10 = *(int *)0xC2EA9F0;
    for (;;) {
        t11 = *(int *)0xC2EA9F0;
        if (t10 != t11) {
            break;
        }
    }
    *(unsigned int *)0xC2EA928 = 0x1;
    return 0x0;
}


int kmiFBreset(void)
{
    register int t0;
    register int t1;

    t0 = (((struct o8_int *)0xC177FBC)->v);
    if (t0 != 0) {
        t1 = t0;
        for (;;) {
            t0 = *(int *)((t1 + 0x8));
            kmytex_FBFreeEntry(t1);
            t1 = t0;
            if (t1 == 0) {
                break;
            }
        }
    }
    t0 = (((struct o0_int *)0xC177FBC)->v);
    if (t0 != 0) {
        t1 = t0;
        for (;;) {
            t0 = *(int *)((t1 + 0x8));
            kmytex_FBFreeEntry(t1);
            t1 = t0;
            if (t1 == 0) {
                break;
            }
        }
    }
    t0 = (((struct o1C_int *)0xC177FBC)->v);
    if (t0 != 0) {
        t1 = t0;
        for (;;) {
            t0 = *(int *)((t1 + 0x8));
            kmytex_FBFreeEntry(t1);
            t1 = t0;
            if (t1 == 0) {
                break;
            }
        }
    }
    t0 = (((struct o14_int *)0xC177FBC)->v);
    if (t0 != 0) {
        t1 = t0;
        for (;;) {
            t0 = *(int *)((t1 + 0x8));
            kmytex_FBFreeEntry(t1);
            t1 = t0;
            if (t1 == 0) {
                break;
            }
        }
    }
    t0 = 0xC2BF67C;
    for (;;) {
        *(unsigned short *)((t0 + 0x0)) = 0x0;
        t0 = (t0 + 0x18);
        if ((unsigned int)t0 >= (unsigned int)0xC2D767C) {
            break;
        }
    }
    (((struct o0_uint *)0xC177FBC)->v) = 0x0;
    (((struct o4_uint *)0xC177FBC)->v) = 0x0;
    (((struct o8_uint *)0xC177FBC)->v) = 0x0;
    (((struct oC_uint *)0xC177FBC)->v) = 0x0;
    (((struct o10_uint *)0xC177FBC)->v) = 0x0;
    (((struct o14_uint *)0xC177FBC)->v) = 0x0;
    (((struct o18_uint *)0xC177FBC)->v) = 0x0;
    (((struct o1C_uint *)0xC177FBC)->v) = 0x0;
    (((struct o20_uint *)0xC177FBC)->v) = 0x0;
    (((struct o24_uint *)0xC177FBC)->v) = 0x0;
    t0 = (((struct o28_int *)0xC177FBC)->v);
    if (t0 != 0) {
        t1 = t0;
        for (;;) {
            t0 = *(int *)((t1 + 0x4));
            kmytex_VQFreeEntry(t1);
            t1 = t0;
            if (t1 == 0) {
                break;
            }
        }
    }
    (((struct o28_uint *)0xC177FBC)->v) = 0x0;
    return 0x0;
}


int kmiFBgetfreememEx(int a4, int a5)
{
    int t0;
    register int t3;
    int t2;
    register int t1;
    register int t4;
    register int t6;
    register int t5;

    t3 = (((struct o8_int *)0xC177FBC)->v);
    t4 = 0x0;
    if (t3 != 0) {
        t5 = t3;
        t3 = 0x0;
        for (;;) {
            if ((int)(*(int *)((t5 + 0x10))) > (int)t3) {
                t3 = (*(int *)((t5 + 0x10)));
            }
            t5 = (*(int *)((t5 + 0x8)));
            if (t5 == 0) {
                break;
            }
        }
        t4 = t3;
    }
    t3 = (((struct o0_int *)0xC177FBC)->v);
    t5 = t4;
    if (t3 != 0) {
        t6 = t3;
        t3 = t4;
        for (;;) {
            if ((((unsigned short)(*(short *)((t6 + 0x0))) & 0x4) == 0) && (t0 = *(int *)((t6 + 0x10)), t1 = t0, (int)t1 > (int)t3)) {
                t3 = (*(int *)((t6 + 0x10)));
            }
            t6 = (*(int *)((t6 + 0x8)));
            if (t6 == 0) {
                break;
            }
        }
        t0 = t1;
        t5 = t3;
    }
    t1 = (((struct o1C_int *)0xC177FBC)->v);
    t3 = 0x0;
    if (t1 != 0) {
        t4 = t1;
        t1 = 0x0;
        for (;;) {
            if ((int)(*(int *)((t4 + 0x10))) > (int)t1) {
                t1 = (*(int *)((t4 + 0x10)));
            }
            t4 = (*(int *)((t4 + 0x8)));
            if (t4 == 0) {
                break;
            }
        }
        t3 = t1;
    }
    t1 = (((struct o14_int *)0xC177FBC)->v);
    t4 = t3;
    if (t1 != 0) {
        t6 = t0;
        t0 = t1;
        t1 = t3;
        for (;;) {
            if ((((unsigned short)(*(short *)((t0 + 0x0))) & 0x4) == 0) && (t2 = *(int *)((t0 + 0x10)), t6 = t2, (int)t6 > (int)t1)) {
                t1 = (*(int *)((t0 + 0x10)));
            }
            t0 = (*(int *)((t0 + 0x8)));
            if (t0 == 0) {
                break;
            }
        }
        t4 = t1;
    }
    *(unsigned int *)((a4 + 0x0)) = t5;
    *(unsigned int *)((a5 + 0x0)) = t4;
    return 0x0;
}
