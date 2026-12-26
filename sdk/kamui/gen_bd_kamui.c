/* Straight-line functions with calls and guards (batch gen_bd): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int ADXB_DecodeHeader(int, int, int);
int ADXB_GetFormat(int);
int ADXERR_CallErrFunc(void);
int ADXF_Close(int);
int ADXF_Open(int, int);
int ADXSTM_GetFad(int, int);
int ADXSTM_GetFsizeByte(int, int);
int ADXSTM_GetFsizeSct(int, int);
int ADX_DecodeInfoAiff(int, int, int, int);
int ADX_DecodeInfoAu(int, int, int, int);
int ADX_DecodeInfoSpsd(int, int, int, int);
int ADX_DecodeInfoWav(int, int, int, int);
int SetCameraPosVelocity(int);
int TOANG2(int, float, float);
int gdc_FadeManStreamSong(void);
int gdc_CourseStartLoadReq(void);
int pfCleanString(void);
int pfAddNumber(int);
int nd_StartWait_InitSprite(void);
int nd_StartWait_SetLight(void);
int nd_StartWait_SetFog(void);
int nd_CarSelExec(void);
int Money_Array(int, int, int);
int psgFaceBoyFriend(int);
int psgUpdatePartTracks(int);
int psgPutMarker(int, int);
float nlTanfReduce(int);
int nlCalcPoint(int, int);
int nlCalcVector(int, int);
int nlLookAtUp(int, int, int);
int nlMatrixMode(int);
int nlPushMultiViewMatrix(void);
int nlAddVector3op(int, int, int);
int nlsndStreamSetHdInfo(int, int);
int SearchUsed(int, int);
int FBfree(int, int);
int kmiPurgeCache(int);
int mwRnaLockCs(int);
int FcvPlay(int, int, float);
int GetAverageAngle(int, int, float);
int GetCollision2D(int, float);
int GetCollisionFirst(int, int);
int IsBoyFriend(int, int);
int MakeKyakuTakeArea(int, int, int, float);
int Psg_SetPosPtr(int, int);
int RailroadAreaCheck(int, int);
int SJ_SplitChunk(int, int, int);
int SetCameraMode(int);
int SetCameraPosRatio(float, float);
int MultiRot4Vec(int);
extern int _builtin_get_imask(void);
extern void _builtin_set_imask(int);
extern float _builtin_sqrtf(float);
int adxf_ChkPrmPt(int);
int adxf_LoadData(int, int, int);
int camSetEye(int, int);
int camSetMode(int);
int camSetTarget(int, int);
int check_file_correct(int);
int gdDecSubcode(int, int);
int gdFsGetDrvStatG(void);
int gdc_StopStreamSongAll(void);
int getGoiToolFlag(int);
int getNearLineIndex(int, int, int, int, int, float);
int humanDraw(int, int, int, int);
int kmiCopyFromFrameBuffer(int, int, int);
int kmiCopyToFrameBuffer(int, int, int);
int kmtex_GetTextureLevel(int, int);
int game_memmove(int, int, int);
int game_memset(int, int, int);
int mwRnaErrCallFunc(int, ...);
int mwRnaGetTransSw(int);
int mwRnaSetPlaySw(int, int);
int mwRnaSetTransSw(int, int);
int mwRnaStop(int);
int mwRnaUnlockCs(int);
int mwlRnaAddFlshPos(int);
int mwlRnaAddWrPos(int);
int nlArcTan2(float, float);
int nlCloseEvent(int);
int nlGetAverageVector(int, int, int, float, float);
int nlGetMatrix(int);
int nlGetPushedMatrix(int);
int nlGetTranslate(int);
float nlInnerProduct(int, int);
float nlLength(int, int);
int nlLoadMatrix(int);
int nlObjPut(int);
int nlObjPutMvInit(void);
int nlPerspective(int, float, float, float);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlPushUnitMatrix(void);
int nlRand(void);
int nlRotateAX(int);
int nlRotateAY(int);
int nlScale(float, float, float);
int nlScaleUnitVector(int, int, float);
int nlScaleVector(int, int, float);
float nlScalor(int);
int nlSetScaleFactor(float);
int nlSprPut(int, int, int);
int nlSubVector(int, int);
int nlSubVector3op(int, int, int);
int nlTranslateV(int);
int nlUnitMatrix(void);
int nlUnitVector(int);
int nlVoidUnitVector(int);
int nlsndStreamGetHdInfo(int, int);
int ovGetLibTbl(int);
int ovLockCs(int);
int ovSearchLibByUuid(int);
int ovUnlockCs(int);
int parkingControl(int, int);
int pedSpawn(int, int);
int pedUpdate(int);
int pfColor(int, int, int, int);
int pfLocate(float, float);
int pfPuts(int);
int pfSetFont(int);
int pfSize(float, float);
int psgEnterState1(int, int);
int psgPlayBlend(int, int);
int psgPutShadow(int);
float psgRunToPoint(int);
int psgSetState(int, int, int, int);
int trafficLevelControl(int);
int trafficSectionControl(int, int, float);
int vmsfs_fgetinfo(int, int, int);
int vmsfs_write_retry(int, int, int);
int ovLibOpen(int a4);
int mwlSbSetDrctLvl(int a4, int a5);
int CalcShadow2Matrix(int a4);
int mwRnaSetPitch(int a4, int a5, int a6);
int Put2DObjUp(int a4, float f4, float f5, float f6);
int mwRnaContinue(int a4);
float nlTanf(void);
int mwRnaDestroy(int a4);
int mwRnaStart(int a4);
int gameStateCarSelExec(void);
void syG2DmaEndIntrruptHandler(int a4);
int kmiFBfree(int a4);
int adxf_SetFileInfo(int a4, int a5);
int mwRnaAdjustBuf(int a4);
float Drv_FacePsgFrame(int a4);
int psgFaceTaxi(int a4);
int SetStartCamera(void);
int Init_Time_Spark(int a4, int a5);
int vmsfs_rewrite_exec_file(int a4, int a5, int a6, int a7, int a8);
int carBodyTilt(int a4);
int ADXB_DecodeHeaderSpsd(int a4, int a5, int a6);
int ADXB_DecodeHeaderWav(int a4, int a5, int a6);
int adxsjd_decode_prep(int a4);
int ADXB_DecodeHeaderAu(int a4, int a5, int a6);
int Init_nd_StartWait(void);
int ADXB_DecodeHeaderAiff(int a4, int a5, int a6);
int Drv_CheckSideClear(int a4, int a5);
int crowdTask(int a4);
int breathMove(int a4, int a5);
int Put_Time_Count(int a4);
float colliBoxShapeInit(int a4, int a5);
int kmtex_ReloadVQMM(int a4, int a5, int a6);
int kmtex_ReloadPalettized4MM(int a4, int a5, int a6);
int ADXF_LoadPartition(int a4, int a5, int a6, int a7);
int trafficControl(int a4);
int gdFsGetStatG(void);
int psgFrameState1(int a4);
struct o40_uint { char p[0x40]; unsigned int v; };
struct o44_int { char p[0x44]; int v; };
struct o48_int { char p[0x48]; int v; };
struct o50_int { char p[0x50]; int v; };
struct o50_uint { char p[0x50]; unsigned int v; };
struct o54_int { char p[0x54]; int v; };
struct o64_uint { char p[0x64]; unsigned int v; };
struct o74_uint { char p[0x74]; unsigned int v; };
struct o78_uint { char p[0x78]; unsigned int v; };
struct o88_int { char p[0x88]; int v; };
struct o0_int { int v; };
struct o8_int { char p[0x8]; int v; };


int kmiFBfree(int a4)
{
    int t0;
    int t21;
    int t1;
    int t2;
    int t3;
    int t4;
    int t5;
    int t6;
    int t8;
    int t9;
    int t10;
    int t12;
    int t17;
    int stk[6] = {0};

    t0 = SearchUsed(a4, ((int)stk + 4));
    t21 = 0x7;
    if (t0 != 0) {
        t1 = *(short *)((t0 + 0x0));
        if (((unsigned short)t1 & 2) != 0) {
            t2 = *(short *)(((int)stk + 4));
            t3 = *(int *)0xC177FB0;
            t4 = (a4 - t3);
            if (t2 == 0) {
                t4 = (t3 + a4);
            }
            t5 = SearchUsed(t4, (((int)stk + 4) + 0x4));
            if (t5 == 0) {
                t6 = *(short *)(((int)stk + 4));
                FBfree(t6, t0);
                t21 = 0x0;
            } else {
                t8 = *(short *)((t5 + 0x0));
                if (((unsigned short)t8 & 4) != 0) {
                    t9 = *(short *)((t0 + 0x0));
                    *(unsigned short *)((t0 + 0x0)) = (t9 & 0xFFFB);
                    t21 = 0x0;
                } else {
                    t10 = *(short *)(((int)stk + 4));
                    FBfree(t10, t0);
                    t12 = *(short *)(((int)stk + 8));
                    t21 = FBfree(t12, t5);
                }
            }
        } else {
            t17 = *(short *)(((int)stk + 4));
            t21 = FBfree(t17, t0);
        }
    }
    return t21;
}


