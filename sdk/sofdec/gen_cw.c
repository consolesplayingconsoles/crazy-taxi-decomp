/* Straight-line functions with calls and guards (batch gen_cw): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o4C_uint { char p[0x4C]; unsigned int v; };
struct o71_uchar { char p[0x71]; unsigned char v; };
int ADXCRS_Lock(void);
int ADXCRS_Unlock(void);
int ADXERR_CallErrFunc(int, int, int, int, int);
int ADXSJD_SetInSj(int, int);
int ADXSJD_Start(int);
int ADXSTMF_Create(int, int, int, int);
int ADXSTM_Tell(int);
int ADXT_Stop(int);
int SJ_SplitChunk(int, int, int, int);
int adxf_ChkPrmGfr(int, int);
int gdFsOpenRange(int, int);
int gdFsSeek(int, int, int);
int game_memset(int, int, int);
int game_strncpy(int, int, int);
int ADX_DecodeInfo(int a4, int a5, int a6, int a7, int a8, int a9, int a10, int a11, int a12, int a13);
int ADXT_InsertSilence(int a4, int a5, int a6, int a7);
int ADXF_GetFileRange(int a4, int a5, int a6, int a7);
int ADXT_StartSj(int a4, int a5, int a6, int a7);
int adxt_start_sj(int a4, int a5, int a6, int a7);
int ADXSTM_OpenRange(int a4, int a5, int a6);
int ADXSTM_Seek(int a4, int a5);

int ADXT_StartSj(int a4, int a5, int a6, int a7)
{
    register int t2;
    register int t3;
    register int t8;

    ADXT_Stop(a4);
    ADXCRS_Lock();
    t3 = 0x0;
    for (;;) {
        if ((int)t3 >= (int)(*(signed char *)((a4 + 0x3)))) {
            break;
        }
        t2 = t3;
        t2 = (t2 << 2);
        t2 = (t2 + (a4 + 0x18));
        t2 = (*(int *)((t2 + 0x0)));
        t8 = ((int (*)(int, int, int, int))((*(int *)(((*(int *)((t2 + 0x0))) + 0x14)))))(t2, a5, a6, a7);
        t3 = (t3 + 0x1);
    }
    ADXSJD_SetInSj((*(int *)((a4 + 0x4))), a5);
    *(unsigned int *)((a4 + 0x14)) = a5;
    ADXSJD_Start((*(int *)((a4 + 0x4))));
    *(unsigned char *)((a4 + 0x1)) = 0x1;
    *(unsigned char *)((a4 + 0x2)) = 0x3;
    (((struct o4C_uint *)(a4))->v) = 0x0;
    return ADXCRS_Unlock();
}

int ADXSTM_OpenRange(int a4, int a5, int a6)
{
    register int t0;
    register int t3;

    t0 = gdFsOpenRange(a4, a5);
    if (t0 == 0) {
        ADXERR_CallErrFunc(t0, 0x0, 0x0, 0x0, 0xC1764B4);
        return 0x0;
    }
    t3 = ADXSTMF_Create(t0, 0x0, (((a5 << 8) << 2) << 1), a6);
    if (t3 != 0) {
        game_strncpy((t3 + 0x40), 0xC1764EC, 0x20);
    }
    return t3;
}

int ADXSTM_Seek(int a4, int a5)
{
    register int t0;
    register int t1;

    t0 = *(int *)((a4 + 0x14));
    t1 = (t0 + 0x7FF);
    if ((int)(t0 + 0x7FF) < 0) {
        t1 = ((t0 + 0x7FF) + 0x7FF);
    }
    t0 = ((int)t1 >> 11);
    if ((int)a5 <= (int)((int)t1 >> 11)) {
        t0 = a5;
    }
    gdFsSeek((*(int *)((a4 + 0x8))), ((*(int *)((a4 + 0x10))) + t0), 0x0);
    return ADXSTM_Tell(a4);
}
