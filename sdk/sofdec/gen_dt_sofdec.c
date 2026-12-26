/* Straight-line functions with calls and guards (batch gen_dt): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int CheckColliWallBox(int, int, float);
int GetLightVector(int);
int ChangeObjGroup(int, int);
int Result_Money_Digit_Put(void);
int nlMvSetWorkBuffer(int, int);
int nlMvCalcEdgeA(int, int);
int nlMvCalcEdgeB(int, int, int);
int nlMvPutPolygon(int, int, int, int);
int nlMvPutStrip(int, int);
int nlMvEndList(void);
int nlMvSetShadowObjPutPol(int);
int nlMvNotShadowObjPutPol(int);
int nlsndSeqRequest(void);
int Sound_Request(int, int);
extern float getNearLineIndex();
int kmiCopyFromFrameBuffer(int, int, int);
int kmtex_GetTextureLevel(int, int);
float nlLength(int, int);
int nlObjPutSetFadeColor(float, float, float);
int nlObjPutSetVtxColorMode(int);
int nlSprPut(int);
int kmtex_ConvertSmallVQFromMem(int a4, int a5, int a6, int a7);
int lcdSetData(int a4, int a5, int a6, int a7, int a8);
int nd_StartWait_PutMessage(void);
int menuCursor(int a4, int a5, int a6);
int nlMvObjPutSub(int a4, int a5);
int Result_Money_Put(void);
int menuCursorBox(int a4, int a5, int a6);
int InitMV(void);
int kmiFBgetfreemem(int a4, int a5, int a6, int a7);
float navi_GetRouteTbl(int a4, int a5, int a6);
float ExecColliObj(int a4, int a5, float f4);
void navi_GetRouteYa(int a4);
struct o0_int { int v; };
struct o1C_float { char p[0x1C]; float v; };
struct o20_float { char p[0x20]; float v; };
struct o24_float { char p[0x24]; float v; };
struct o4_int { char p[0x4]; int v; };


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

int ADXF_GetFileRange(int a4, int a5, int a6, int a7)
{
    register int t3;
    register int t7;
    register int t2;
    register int t0;
    register int t1;
    register int t5;
    register int t6;
    register int t4;

    t1 = adxf_ChkPrmGfr(a4, a5);
    if ((int)t1 >= 0) {
        t2 = (*(int *)(((a4 << 2) + 0xC2B9F38)));
        t3 = t0;
        for (;;) {
            if ((*(int *)((t2 + 0x0))) == 0) {
                t3 = t2;
                t3 = (t3 + 0x14);
                t0 = *(short *)((t3 + 0x0));
                t4 = t3;
                t3 = 0x0;
                if ((int)a5 > 0) {
                    t5 = (0x0 + (t4 + 0x2));
                    t6 = (unsigned short)t0;
                    for (;;) {
                        t7 = *(short *)((t5 + 0x0));
                        t5 = (t5 + 0x2);
                        t3 = (t3 + 0x1);
                        t7 = (unsigned short)t7;
                        t6 = (t6 + t7);
                        if ((int)t3 >= (int)a5) {
                            break;
                        }
                    }
                    t7 = (*(int *)((t2 + 0x8)));
                    *(unsigned int *)((a6 + 0x0)) = (t6 + t7);
                } else {
                    t7 = (*(int *)((t2 + 0x8)));
                    *(unsigned int *)((a6 + 0x0)) = ((unsigned short)t0 + t7);
                }
                t7 = (*(short *)(((t4 + 0x2) + (a5 << 1))));
                t7 = (unsigned short)t7;
                *(unsigned int *)((a7 + 0x0)) = t7;
                return t1;
            }
            t0 = 0x0;
            for (;;) {
                if ((int)t0 >= (int)(unsigned short)(*(short *)((t2 + 0x10)))) {
                    break;
                }
                t3 = t0;
                t3 = (t3 << 2);
                t3 = (t3 << 1);
                t3 = (t3 + (t2 + 0x14));
                t7 = (*(short *)((t3 + 0x0)));
                t7 = (unsigned short)t7;
                if (t7 == a5) {
                    t7 = (*(int *)((t3 + 0x4)));
                    *(unsigned int *)((a6 + 0x0)) = ((*(int *)((t2 + 0x8))) + t7);
                    *(unsigned int *)((a7 + 0x0)) = (unsigned short)(*(short *)((t3 + 0x2)));
                    return t1;
                }
                t0 = (t0 + 0x1);
            }
            t2 = (*(int *)((t2 + 0x0)));
        }
    }
    *(unsigned int *)((a6 + 0x0)) = 0xFFFFFFFF;
    *(unsigned int *)((a7 + 0x0)) = 0xFFFFFFFF;
    return t1;
}


