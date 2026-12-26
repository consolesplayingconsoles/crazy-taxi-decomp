/* Straight-line functions with calls and guards (batch gen_e): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int ADXB_GetBlkSmpl(int);
int ADXB_GetFormat(int);
int ADXB_GetLpEndOfst(int);
int ADXB_GetLpEndPos(int);
int ADXB_GetLpStartOfst(int);
int ADXB_GetLpStartPos(int);
int ADXB_GetNumChan(int);
int ADXB_GetNumLoop(int);
int ADXB_GetOutBps(int);
int ADXB_GetSfreq(int);
int ADXB_GetTotalNumSmpl(int);
int ADXB_Stop(int);
int ADXF_Init(void);
int ADXPD_Destroy(int);
int ADXPD_Reset(int);
int ADXSJD_Init(void);
int ADXSTM_Init(void);
int ADXSTM_SetBufSize(int, int, int);
int ADXSTM_SetEos(int, int);
int ADXSTM_Start(int);
int CalcShadow2Matrix(int);
int ConvertSwitch(int);
int ConvertSwitch2(void);
int TitleWaitSet(int);
int gdc_SetStreamAFS(void);
int gdc_InitStreamSongDisk(void);
int gdc_FileLoadStop(void);
int gdc_FileLoadInit(void);
int pfCleanString(void);
int SetWindow(int);
int Init_RankDrum(void);
int Init_TimeUp(void);
int Put_Remain_Time(void);
int Put_Remain_Time_Mode2(void);
int Put_TotalDrum_Update(void);
int Init_Result(int);
int Result_SetFog(void);
int KeepYourBreath(void);
int AreYouBreathing(void);
int Voice_Clear(void);
int BigOneResetState(void);
int BigOneSwims(void);
int nldispstripSub(int, int, int);
int ADXT_Create(int, int, int);
int ADXT_SetReloadSct(int, int);
int ADXT_SetAutoRcvr(int, int);
int gdFsStrcmp_tail_0c15fa1c(void);
int ADXCRS_Init(void);
int ADXERR_Init(void);
int adxf_purge_all(void);
int kmiErrorRecover(int);
int fmMngSncmp_tail_0c170880(void);
int fmMngMcpy_tail_0c1708b2(void);
int mwlSbGetStreamParam(int, int, int);
int FcvPlay(int, int, float);
int GetMenuMode(int);
int GetRotVec(int);
int Init_Standard(void);
int MainLoop(void);
int Put_GearBox(void);
int SJMEM_Init(void);
int SJRBF_Init(void);
int SJUNI_Init(void);
int ShallWeHaveSomeRelaxation(float);
int Sound_Init(void);
int Voice_Request(int, int, int, int);
int Voice_ShutUp(int);
int adxt_start_sj(int, int);
int buFbrDestroyServer(int);
int buFbrEndFiber(void);
int buFbrExecFiberServer(int);
int buFbrSleepVFiber(void);
int buUnmount(void);
int camSetAngles(int, int, int, int);
int camSetEye(int, int);
int camSetMode(int);
int camSetTarget(int, int);
int gdc_StopStreamSongAll(void);
int gdc_StopStreamVoiceAll(void);
int kdSetHandler(int, int);
int kmSetFogTable(void);
int kmSetHSyncLine(void);
int kmiDiscardRenderPipeline(void);
int kmiResetBoard(void);
int kmiWriteRegister(void);
int game_memmove(int, int, int);
int game_memset(int, int, int);
int menuPutHelpBar(int, float, float);
int mwRnaCreate(void);
int mwRnaDiscardData(void);
int mwRnaExecServer(void);
int mwRnaFinish(void);
int mwRnaGetBitPerSmpl(void);
int mwRnaGetOutPan(void);
int mwRnaGetOutVol(void);
int mwRnaGetSfreq(void);
int mwRnaGetStat(void);
int mwRnaGetTime(void);
int mwRnaInit(void);
int mwRnaSetBitPerSmpl(void);
int mwRnaSetNumChan(void);
int mwRnaSetOutPan(void);
int mwRnaSetOutVol(void);
int mwRnaSetSfreq(void);
int mwRnaSetStartSmpl(void);
int mwRnaSetTransSw(void);
int mwRnaStart(void);
int mwRnaStop(void);
int ADXERR_EntryErrFunc(void);
int nlArcTan2(float);
int nlCloseEvent(void);
int nlInitEvent(void);
int nlInnerProduct(int, int);
int nlObjPutLoadTexture(int, int);
int nlObjPutSetGlobalAmbience(float);
int nlObjPutSetLightDirectionV(int);
int nlObjPutUseViewMatrix(int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlPushUnitMatrix(void);
int nlRotateAX(int);
int nlRotateAY(int);
int nlRotateAZ(int);
int nlSprPut(int);
int nlTranslate(float, float, float);
int nlTranslateV(int);
int nlsndSystemControl(int, int, int);
int nlstripSetVertexContext(int);
int padReadSlot(int);
int padToAnalog(void);
int pfColor(int, int, int, int);
int pfLength(int);
int pfLocate(float, float);
int pfPuts(int);
int pfSetFont(int);
int pfSize(float, float);
int rankingInsert(void);
int syCfgExit(void);
int syCfgInit(int);
int thunk_mwRnaErrEntryFunc(void);
int vmsfs_c_dispatch(int);
int vmsfs_c_exit(void);
int vmsfs_exit(void);
int carFlipTravelDir(int a4);
int padInitAnalog(void);
int getSwitch(void);
int thunk_MainLoop(void);
int TOANG2(int a4, float f4, float f5);
int gameState8(void);
int gameState10(void);
int gdc_StreamInit(void);
int SetLightAmbience(float f4);
int ResetLight(void);
int GetRotVec4Ang(int a4, int a5, int a6, int a7);
int CfgInit(void);
int thunk_syCfgExit(void);
int saveBufferInit(int a4);
int callPause(void);
int callTryAgain(void);
int SetSEvolume(void);
int GotoMenu(void);
int nd_StartWait_PutDriver(void);
int selectDrawBar(void);
int selectPutHelpBar(void);
int Start_Pass_Ranking(void);
int hudShowPickUpNag(void);
int Start_TimeUp(void);
int Put_Default_Sprite(void);
int thunk_nlCloseEvent(void);
int Put_Press_Start(void);
int Init_RS_Fog(void);
int thunk_callTryAgain(void);
int Put_PoleMarriageKiss(void);
int pfTextPut(int a4, int a5, int a6);
int RinAqua_Init(void);
int RinAqua_Execute(void);
int camRestore(void);
int drvAccelDot(void);
int psgPutShadow(int a4);
int LoadBigOne(int a4);
int thunk_BigOneResetState(void);
int thunk_kmSetFogTable(void);
int nlIntrSetHSynchLine(void);
int nlDispStripX(int a4, int a5, int a6);
int kmResetRenderer(void);
int buExitForce(void);
int buUnmountDisk(void);
int ADXT_Init(void);
int adxt_start_stm(int a4);
int thunk_ADXT_EntryErrFunc(void);
int thunk_kmiWriteRegister(void);
int gdFsStrcmp(void);
int vmsfs_c_synch(void);
int vmsfs_c_fiber0(void);
int vmsfs_c_fiber1(void);
int vmsfs_c_fiber2(void);
int vmsfs_c_fiber3(void);
int vmsfs_c_fiber4(void);
int vmsfs_c_fiber5(void);
int ADXRNA_Init(void);
int ADXRNA_Finish(void);
int thunk_ADXRNA_Create(void);
int ADXRNA_Start(void);
int ADXRNA_Stop(void);
int ADXRNA_SetTransSw(void);
int ADXRNA_GetTime(void);
int ADXRNA_GetStat(void);
int ADXRNA_ExecServer(void);
int ADXRNA_SetStartSmpl(void);
int ADXRNA_SetNumChan(void);
int ADXRNA_SetSfreq(void);
int ADXRNA_SetOutVol(void);
int ADXRNA_SetOutPan(void);
int ADXRNA_SetBitPerSmpl(void);
int ADXRNA_GetSfreq(void);
int ADXRNA_GetOutVol(void);
int ADXRNA_GetOutPan(void);
int ADXRNA_GetBitPerSmpl(void);
int ADXRNA_DiscardData(void);
int ADXSJD_Finish(void);
int ADXSJD_Stop(int a4);
int ADXSJD_GetFormat(int a4);
int ADXSJD_GetSfreq(int a4);
int ADXSJD_GetNumChan(int a4);
int ADXSJD_GetOutBps(int a4);
int ADXSJD_GetBlkSmpl(int a4);
int ADXSJD_GetTotalNumSmpl(int a4);
int ADXSJD_GetNumLoop(int a4);
int ADXSJD_GetLpStartPos(int a4);
int ADXSJD_GetLpStartOfst(int a4);
int ADXSJD_GetLpEndPos(int a4);
int ADXSJD_GetLpEndOfst(int a4);
int ADXF_InitCache_P2_(int a4);
int kmiErrorISR08(void);
int vmsfb_exec(void);
int vmsfb_exit(void);
int vmsfb_sleep(void);
int vmsfb_end(void);
int fmMngSncmp(void);
int fmMngMcpy(void);
void ADXB_Destroy(int a4);
int ADXB_Reset(int a4);
void mwlSbFreeWork(int a4);
int mwlSbGetFilter(int a4, int a5, int a6);
int buFbrInit(void);
int ADXPD_Init(void);
struct o15C_float { char p[0x15C]; float v; };
struct o160_float { char p[0x160]; float v; };
struct o3C_short { char p[0x3C]; short v; };
struct o3E_short { char p[0x3E]; short v; };
struct o58_short { char p[0x58]; short v; };
struct o58_ushort { char p[0x58]; unsigned short v; };
struct o5A_short { char p[0x5A]; short v; };
struct o5A_ushort { char p[0x5A]; unsigned short v; };
struct o86_short { char p[0x86]; short v; };
struct o9C_uint { char p[0x9C]; unsigned int v; };
struct oF4_short { char p[0xF4]; short v; };
struct oF4_ushort { char p[0xF4]; unsigned short v; };
struct o0_int { int v; };
struct o0_uint { unsigned int v; };
struct o34_int { char p[0x34]; int v; };
struct o4_int { char p[0x4]; int v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o8_uint { char p[0x8]; unsigned int v; };
struct oC_int { char p[0xC]; int v; };
struct oC_uint { char p[0xC]; unsigned int v; };


int adxt_start_stm(int a4)
{
    int t0;
    int t1;
    int t2;
    int t4;
    int t6;
    int t8;

    t0 = (((struct o3C_short *)(a4))->v);
    t1 = (((struct o3E_short *)(a4))->v);
    t2 = *(int *)((a4 + 0x8));
    ADXSTM_SetBufSize(t2, (((t1 << 8) << 2) << 1), (((t0 << 8) << 2) << 1));
    t4 = *(int *)((a4 + 0x8));
    ADXSTM_SetEos(t4, 0x19);
    t6 = *(int *)((a4 + 0x8));
    ADXSTM_Start(t6);
    t8 = *(int *)((a4 + 0x10));
    adxt_start_sj(a4, t8);
    *(unsigned char *)((a4 + 0x2)) = 0x0;
    return 0x0;
}


int ADXRNA_Init(void)
{
    return mwRnaInit();
}

int ADXRNA_Finish(void)
{
    return mwRnaFinish();
}


int ADXRNA_ExecServer(void)
{
    return mwRnaExecServer();
}


int ADXRNA_DiscardData(void)
{
    return mwRnaDiscardData();
}


int ADXSJD_Stop(int a4)
{
    int t0;

    t0 = *(int *)((a4 + 0x4));
    ADXB_Stop(t0);
    *(unsigned char *)((a4 + 0x1)) = 0x0;
    return 0x0;
}


int ADXF_InitCache_P2_(int a4)
{
    int t1;

    adxf_purge_all();
    *(unsigned int *)0xFF00001C = ((a4 & 0xFFFFF7FF) | 0x800);
    t1 = *(int *)0xFF00001C;
    *(unsigned int *)0xFF00001C = ((t1 & 0xFFFFFFF7) | 0x8);
    return ((t1 & 0xFFFFFFF7) | 0x8);
}


int ADXB_Reset(int a4)
{
    int t0;
    int t3;
    int t1;

    t0 = *(int *)((a4 + 0x4));
    t3 = t0;
    if (t0 == 3) {
        t1 = *(int *)((a4 + 0x8));
        ADXPD_Reset(t1);
        (((struct o9C_uint *)(a4))->v) = 0x0;
        *(unsigned int *)((a4 + 0x4)) = 0x0;
        t3 = 0x9C;
    }
    return t3;
}

void mwlSbFreeWork(int a4)
{
    int t0;

    if (a4 != 0) {
        t0 = *(int *)((a4 + 0x4));
        game_memset(t0, 0x0, 0x100);
        game_memset(a4, 0x0, 0x8);
        *(unsigned int *)((a4 + 0x0)) = 0x0;
    }
}

int mwlSbGetFilter(int a4, int a5, int a6)
{
    int t0;
    int t1;
    int t2;
    int t3;

    t0 = mwlSbGetStreamParam(a4, 0x9, 0x0);
    (((struct o58_ushort *)(a4))->v) = t0;
    t1 = mwlSbGetStreamParam(a4, 0xA, 0x0);
    (((struct o5A_ushort *)(a4))->v) = t1;
    t2 = (((struct o58_short *)(a4))->v);
    *(unsigned int *)((a5 + 0x0)) = t2;
    t3 = (((struct o5A_short *)(a4))->v);
    *(unsigned int *)((a6 + 0x0)) = t3;
    return 0x5A;
}


