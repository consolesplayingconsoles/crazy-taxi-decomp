/* Straight-line functions with calls and guards (batch gen_auc): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o4C_uint { char p[0x4C]; unsigned int v; };
struct o71_uchar { char p[0x71]; unsigned char v; };
int ADXSJD_SetInSj(int, int);
int ADXSJD_Start(int);
int buIsFormat(int);
int get_fat(int, int);
int vmsfs_unmount(int);
int vmsio_ismount(int);
int vmsio_isready(int);
int vmsfs_sysdiskfree(int a4);


int ADXCRS_Lock(void);
int ADXCRS_Unlock(void);
int ADXERR_CallErrFunc(int, int, int, int, int);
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

int adxt_start_sj(int a4, int a5, int a6, int a7)
{
    register int t0;
    register int t1;
    register int t6;

    t1 = 0x0;
    for (;;) {
        if ((int)t1 >= (int)(*(signed char *)((a4 + 0x3)))) {
            break;
        }
        t0 = t1;
        t0 = (t0 << 2);
        t0 = (t0 + (a4 + 0x18));
        t0 = (*(int *)((t0 + 0x0)));
        t6 = ((int (*)(int, int, int, int))((*(int *)(((*(int *)((t0 + 0x0))) + 0x14)))))(t0, a5, a6, a7);
        t1 = (t1 + 0x1);
    }
    ADXSJD_SetInSj((*(int *)((a4 + 0x4))), a5);
    *(unsigned int *)((a4 + 0x14)) = a5;
    ADXSJD_Start((*(int *)((a4 + 0x4))));
    *(unsigned char *)((a4 + 0x1)) = 0x1;
    (((struct o4C_uint *)(a4))->v) = 0x0;
    (((struct o71_uchar *)(a4))->v) = 0x0;
    return 0x71;
}
