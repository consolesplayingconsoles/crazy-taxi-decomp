/* Straight-line functions with calls and guards (batch gen_bu): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int ADXB_GetCof(int);
int ADXB_GetLpInsNsmpl(int);
int ADXCRS_Lock(void);
int ADXCRS_Unlock(void);
int ADXERR_CallErrFunc(int, ...);
int ADXPD_ExecHndl(int);
int ADXRNA_SetPlaySw(void);
int ADXSJD_GetStat(int);
int ADXSTM_OpenFname(int, int);
int ADXT_GetStat(int);
int ADXT_GetTime(int, int, int);
int ADXT_Stop(void);
int ADX_DecodeInfo(int, int);
int Advtise(void);
int CheckKyakuArea(int, int);
int Drv_StartAction(int, int, int);
int ExecKyakuArea(void);
int AdvNextCourseMode(void);
int req_load(void);
int Chk_DispCredit(void);
int gdc_VolStreamSong(int);
int gdc_PlayStreamSong(int);
int gdc_FadeStopStreamSong(int, int);
int gdc_FadeManStreamSong(void);
int gdc_StopStreamSongDisk(void);
int gdc_FileLoadStop(void);
int gdc_FileLoadInit(void);
int InitAdvLogoSprite(void);
int PutAdvLogoSprite(void);
int pfSetAspectRatio(float);
int pfOffsetOff(void);
int pfCleanString(void);
int pfAddNumber(int);
int pfSetFilterMode(int);
int PutCollisionPoly(int);
int PutGridPoly(int, int, float, float, float);
int MotionBlurOn(void);
int PutRenderTexture(int);
int num2char(int);
int CheckXWord(int);
int CheckNameEntryPad(void);
int BupSave(int, int, int, int);
int menuSpriteAttrInit(int);
int SetScreen(int);
int NextWindow(int);
int SetWindow(int);
int menuReadPad(int);
int windowOpenStep(void);
int windowEnterStep(void);
int CheckSetDrive(int, int);
int EditEntryName(int);
int AnnounceSecretFlag(int);
int SetMenuClass(int);
int setReplayType(int);
int nd_StartWait_MoveCar(void);
int nd_StartWait_PutCar(void);
int nd_StartWait_PutKyaku(void);
int nd_StartWait_PutMessage(void);
int nd_StartWait_Camera(void);
int nd_StartWait_Stub(void);
int nd_StartWait_SetLight(void);
int nd_StartWait_SetFog(void);
int Put_Time_Spark(int);
int Init_Adv_Sprite(void);
int Init_SEGA_LOGO(void);
int Start_Ranking(void);
int Start_Adv_Title_LOGO(int, int);
int End_Adv_Title_LOGO(void);
int Init_Window_Sprite(int);
int ndGetPeripheral(void);
int Put_ProposalWalker(int);
int Move_ProposalWalker(int);
int lcdSync(int);
int lcdFillData(int, int);
int lcdSetData(int, ...);
int Drv_StartGetOn(void);
int Drv_StartGetOff(void);
int Drv_SetMotion(int, float);
float Drv_DriveFrame(void);
float Drv_ReverseFrame(void);
float Drv_FacePsgFrame(int);
int Drv_ExecBlend(void);
int drvUpdatePartTracks(void);
int camGetOnMid(void);
int fcvCalcPosition(int, int, float);
int fcvCalcAngle(int, int, float);
int PatchMotion(void);
int EndPsg_Kill(int);
int EndPsg_CrushReact(int);
int Voice_Clear(void);
int Voice_Execute(void);
void nlSetBackColor(int, int, int);
int nlSysMetricsReadTimer(void);
int nlSysMetricsScaleTime(int);
int nlSysMetricsDiffTime(int, int);
int nlRenderTextureEnd(void);
int nlCalcPoint(int, int);
int nlCalcVector(int, int);
int nlCopyMatrix(int, int);
int nlGetMatrix8(int);
int nlLoadMatrix8(int);
int nlLUDecomp(int, int);
int nlMultiMatrixRevOrder8(int);
int nlMultiPushedMatrix(void);
int nl_set_cnv_proj_pers(void);
int nlMvSendTriangle(int, int, int);
int nlMvSendQuad(int, int, int, int);
int nlsndBlockMove(int, int, int);
int nlsndBlockMoveStatus(void);
int nlsndCheckPackLoadError(int, int);
int nlsndPackLoadInit(int, int, int, int);
int nlsndPackFreeInit(int, int, int);
int nlsndSeqRequest(void);
int nlsndStreamGetBufInfo(int);
int nlsndStreamGetFreq(int);
int nlsndStreamGetBitSize(int);
int nlsndStreamGetPlayPos(int);
int nlsndStreamOpen(int);
int nlsndStreamClose(int);
int nlsndStreamStop(int);
int nlsndG2DmaRequest(int);
int nlsndG2DmaGetStatus(int);
int game_strcpy(int, int);
int syCachePurgeAll(void);
int ADXT_ExecServer(void);
int SearchUsed(int, int);
int kmiMemCopy8(int, int, int);
int gdGdcReqCmd(void);
int gdGdcGetDrvStat(void);
int ADXSJD_GetDecNumSmpl(int);
int ADXSJD_SetDecPos(int, int);
int ADXSJD_SetTrapNumSmpl(int, int);
int ADXSJD_SetTrapCnt(int, int);
int ADXSJD_SetTrapDtLen(int, int);
int ADXSJD_GetLpStartPos(int);
int ADXSJD_GetLpStartOfst(int);
int ADXSJD_GetLpEndPos(int);
int ADXSJD_GetLpEndOfst(int);
int ADXSTM_GetStat(int);
int mwlSbAllocWork(int);
int mwlSbGetStreamParam(int, int, int);
int mwlSbTrnsDat(int, int, int, int);
int FcvStoreBuffer(int, int, float);
int GetMenuMode(int);
int replayChangeControl(int);
int Initialize_Replay(void);
int KillColliObj(int);
int LightEffect(int);
int Put2DObjUp(int, float, float);
int PutKyakuStopArea(int, int);
int PutVM_Message(int, int, int, float, float);
int Put_SEGA_LOGO2(void);
int ResetFadeColor(void);
int SJMEM_Create(void);
int SetColliObj(int, int);
int SetFadeColorBaseMulti(float, float, float);
int Sound_Init(void);
int Sound_Request(int, int);
int Voice_Request(int, int, int, int);
int Voice_ShutUp(int);
extern void _builtin_ftrv(float *, float *);
extern int _builtin_get_imask(void);
extern void _builtin_prefetch(void *);
extern void _builtin_set_imask(int);
int adxStartAfs2(int, int);
int adxt_RcvrReplay(void);
int adxt_start_sj(int, int);
int adxt_start_stm(int);
int buCalcBackupFileSize(int, int);
int buGetDiskInfo(int, int);
int buMakeBackupFileImage(int, int);
int buStat(void);
int camRestore(void);
int exec_loop_Replay(void);
int extRand(void);
int gdFsExecServerG(void);
int gdFsGetDrvStat(void);
int gdFsGetDrvStatG(void);
int gdFsReopenHn(int);
int gdFsReqDrvStat(void);
int gdFsReqDrvStatG(void);
int gdc_FileLoad(int, int, int);
int gdc_SpriteSetAdv(void);
int gdc_SpriteSetMenu(void);
int gdc_StopStreamSongAll(void);
int gdc_StopStreamVoice(int);
int gdc_StopStreamVoiceAll(void);
int kdGetDeviceInfo(void);
int kdSetGetMediaInfoEx(int, int, int, int);
int kmGetCurrentScanline(int);
int kmGetFreeTextureMem(int, int);
int kmProcessVertexRenderState(int);
int kmSetColorClampValue(int, ...);
int kmfSetTimeOutCount(int, int);
int kmiQueryFinishDMA(int);
int kmiReadRegister(int);
int kmiWriteRegister(int, int);
int game_memmove(int, int, int);
int game_memset(int, int, int);
int menuCursor(int, int, int);
int mwRnaAdjustBuf(int);
int mwRnaErrCallFunc(int, ...);
int mwlSbAlloc(void);
int nlAddVector(int, int);
int nlArcTan2(float, float);
int nlCloseEvent(int);
float nlFloor(float);
int nlFogDensityF(float);
int nlFogTableColor(int);
int nlFree(int);
int nlGetMatrix(int);
int nlInitEvent(void);
int nlInitHeapMemory(int, int);
float nlInnerProduct(int, int);
float nlInvertSqrt(float);
float nlLength(int, int);
int nlLoadMatrix(int);
int nlLocate(int, int);
int nlMalloc(int);
int nlMultiMatrix(int);
int nlObjPutLoadTextureOnce_Sub(int, ...);
int nlObjPutSetFadeColorBase(float, float, float);
int nlOuterProduct(int, int, int);
int nlPopMatrix(int);
int nlPrintf(int, ...);
int nlPushMatrix(int);
int nlPushUnitMatrix(void);
int nlScaleVector(int, int, float);
int nlSetDummyTextureParameter(int);
int nlSetTextureParameter(int, int);
int nlSubVector3op(int, int, int);
int nlTranslateV(int);
int nlsndCheckPackFreeError(int);
int nlsndG2DmaHandleClose(int);
int nlsndG2DmaHandleOpen(void);
int nlsndStreamGenerateHdInfo(int);
int pdExecPeripheralServer(void);
int pdGetPeripheral(int);
int pdVibGetInfo(int, int);
int pfColor(int, int, int, int);
int pfLocate(float, float);
int pfPutSEGALogo(void);
int pfPuts(int);
int pfSize(float, float);
int psgFrame(int);
int psgSetState(int, int, int, int);
int putLevelCTFontAssist(int, int, int, int);
int rinRandomSeed(int);
int saveBufferInit(int);
int set_event(int, int);
int game_strlen(int);
int game_strncmp(int, int, int);
int thunk_nlCloseEvent(void);
int camGetOnFar(void);
void SetCameraLookPtr(int a4);
void SetCameraLookAnglePtr(int a4);
void SetCameraLookRotVecPtr(int a4);
int nlEventNumber(void);
int nlWorkNumber(void);
float GetLightAmbience(void);
int ReturnBreakSBoardNum(void);
void Add_Sec(int a4);
void nlCommonTextureSetLoadCallBack(int a4);
void nlSysCreatePunchBuffer(int a4);
int nlSysMetricsGetVertexTimeOutCount(void);
int nlSysMetricsGetRenderTimeOutCount(void);
void nlObjPutSetPaletteHeaderAddress(int a4);
int nlObjPutMvGetClosingMode(void);
int nlsndDriverMidiReqNum(void);
int nlsndDriverStatus(void);
int nlsndGetG2TransMode(void);
void nlDispStripCoordMode(int a4);
void ADXF_SetOcbiSw(int a4);
void _kmyiDefaultPALEXTCallbackFunc(int a4);
void vmsfs_setword_little(int a4, int a5, int a6);
void DO_NOT_LCDAccess(void);
void nl_pPalExtCallback(int a4);
void nlIntrSetTexOverflowFunction(int a4, int a5);
int vmsfs_getword_little(int a4, int a5);
void usr_adx_err_func(void);
void NextGame(void);
int gdGdcReadAbort(int a4, int a5);
int gdGdcG1DmaEnd(int a4, int a5);
int gdGdcReset(int a4, int a5);
int ADXSJD_GetCof(int a4);
int ADXSJD_GetLpInsNsmpl(int a4);
int nlSysMetricsCpuPowerStart(void);
int nlSysSetTimeOutCount(int a4, int a5);
int gdFsHdlExecServer(int a4);
int mwSbGetPlayPos(int a4);
int nlObjPutLoadTextureOnce(void);
int nlObjPutLoadTextureOnceGI(void);
int camGetOffEnd(void);
int nlChangeFastProjectMatrix(void);
int syBtCheckDisc(void);
void adxb_DefAddWr(int a4, int a5, int a6);
void mwlSbClearTrnsReq(int a4, int a5, int a6);
int nlGetCurrentScanLine(void);
int nlSysMetricsCpuPowerEnd(void);
int mwSbGetSfreq(int a4);
int mwSbGetBitPerSmpl(int a4);
int nlCommonTextureGetFreeBlock(void);
int nlClearMatrix(void);
int adxini_rnaerr_cbfn(int a4, int a5);
int End_TimeUp(void);
int nlSetColorClampValue(int a4, int a5);
void gdDcfGetDrvStat_(void);
int gdDcfGetToc_(int a4, int a5);
void nlIntrHandlerEOR(void);
void nlIntrHandlerEvent900(void);
void nlIntrHandlerEvent920(void);
void nlIntrHandlerTexOverflow(void);
int gdDcfDaRelease_(int a4);
int gdDcfGetVer_(int a4);
int adxb_DefGetWr(int a4, int a5, int a6, int a7);
int gdDcfReqStat_(int a4, int a5, int a6, int a7);
int nlDetMatrix(int a4);
int gdDcfDaPlay_(int a4, int a5, int a6);
int gdDcfDaPlay2_(int a4, int a5, int a6);
int gdDcfGetScd_(int a4, int a5, int a6);
void ADXAMP_Init(void);
void mwSbStop(int a4);
int AdvExecState(void);
int Pause_ExecRenderTexture2nd(void);
void Drv_StartBikeGuest(void);
float nlRotateXSC_L(float f4, float f5);
float nlRotateYSC_L(float f4, float f5);
float nlRotateZSC(float f4, float f5);
float nlRotateZSC_L(float f4, float f5);
void nlIntrHandlerEventA40(void);
void nlIntrHandlerEventB00(void);
void kmQueryFinishLastTextureDMA(void);
int syTmrInt1Handler(void);
int syTmrInt2Handler(void);
int mwSbInit(void);
int mwSbFinish(void);
void Drv_StartBikeReady(void);
int nlObjPutWorldMatrixMode(void);
int nlMakeModelViewProjectMatrix(void);
void kmiWaitAccurate(float f4);
int ADXPD_ExecServer(void);
int gdc_GetStreamStat(int a4, int a5);
int Exec_Time_Spark(int a4);
void Drv_StartReverse(void);
int nlMvSendFace1(int a4, int a5);
void kmGetGunTriggerPos(int a4, int a5);
int AdvStateStart(void);
void Drv_StartDrive(void);
int gdc_StreamPlayF(int a4, int a5, int a6);
int mwSbGetBufSize(int a4);
int gdc_GetStreamSongPlayTime(int a4);
int nlMvSendFace3(int a4, int a5, int a6, int a7);
int callWarnning(int a4);
int syCachePREF(int a4, int a5);
void ADXT_GetNumSctIbuf(int a4);
void Voice_CancelToNext(int a4);
int nlMvSendFace5(int a4, int a5, int a6, int a7);
int nlMvSendFace7(int a4, int a5, int a6, int a7);
void gdFsEntryErrFuncAllG(int a4, int a5);
void gdFsIsTrayOpenG(void);
int syTmrCountToMicro(int a4);
void nlCalcPoints(int a4, int a5, int a6);
void nlCalcVectors(int a4, int a5, int a6);
int mwSbGetPan(int a4, int a5);
int AdvStateTitle2(void);
void kmSetAlphaThreshold(int a4);
int Exec_nd_StartWait(void);
int nlMvSendFace4(int a4, int a5, int a6, int a7);
int nlMvSendFace2(int a4, int a5, int a6, int a7);
int windowGoMenu(void);
float camGetOnSelect(void);
int nlMvSendFace6(int a4, int a5, int a6, int a7);
void ADXT_IsIbufSafety(int a4);
float setObjHitBeach(int a4);
int nlLineFog(int a4);
int mwSbGetTrnsStat(int a4, int a5);
void AdvStateReplay2Init(void);
int nlsndGdControl(int a4, int a5);
int mwRnaSetFilter(int a4, int a5, int a6);
int ndCurrentPeriCheck(void);
int ADXT_StartFname(int a4, int a5);
int Exec_ProposalWalker(int a4);
int mwSbTrns(int a4, int a5, int a6, int a7, int a8);
void Drv_StartSeated(void);
int nlsndPackLoadLockBG(int a4, int a5, int a6);
void TggleObjShadow(int a4);
int Drv_ExecSeated(void);
int Drv_ExecPickUp(void);
int Drv_ExecChoin(void);
int Drv_ExecPsgReact(void);
int syTmrGenCountToMicro(int a4, int a5);
int AdvStateTitle2Init(void);
float screenOutCheck(int a4);
int nlsndPackFreeBG(int a4);
int pdVibEnumerateUnit(int a4, int a5, int a6);
void AdvStateReplayInit(void);
int nlsndControlChange(int a4, int a5, int a6, int a7);
int nlsndDriverSongStatus(int a4);
int bootRecvHeader(int a4, int a5);
int ndCheckButtonFrame(void);
int pdVibGetDirection(int a4);
int Drv_ExecBikeReady(void);
int nlSetVertexMode(int a4);
int syTmrGenMicroToCount(int a4, int a5);
int mwSbGetVol(int a4);
int init_Title2(void);
int search(int a4, int a5);
void ADXT_IsHeader(int a4, int a5, int a6);
int Drv_ExecBikeGuest(void);
int mwlSbTrnsEx(int a4, int a5, int a6, int a7);
void TaxiBlankInterrupt(void);
int windowNameErase(void);
float nlUnitNormalVectorCCW(int a4, int a5, int a6, int a7);
float nlUnitNormalVectorCW(int a4, int a5, int a6, int a7);
int ADXT_Pause(int a4, int a5);
void BupCompleteCallback(int a4, int a5, int a6);
void syMalloc_default_free(int a4, int a5, int a6);
int SaveVMSicon(int a4);
int lcdResetData(int a4, int a5);
int nlsndFxControl(int a4, int a5, int a6);
int gdFsDaStopG(void);
int kmiMIPallocSub2(int a4, int a5, int a6);
int nlFrustum_L(float f4, float f5, float f6, float f7, float f8, float f9);
void setObjHitBreakOff(int a4);
int nlFrustum(float f4, float f5, float f6, float f7, float f8, float f9);
int windowNameEntry(void);
int PutCollisionObj(int a4, int a5);
int gdFsDaPauseG(void);
int Drv_StartPsgReact(void);
int FcvStorePartsBuffer(int a4, int a5, int a6, float f4);
int ADXT_StartMemIdx(int a4, int a5, int a6);
void adxt_trap_entry(int a4);
int camGetOffSelect(void);
int nlObjPutSetGarbagedTexture_Sub(int a4, int a5, int a6);
int MakeBackupHeadInfo(int a4, int a5, int a6, int a7);
int ExecNameEntryDecide(void);
int Exec_LCDLogoDemo(void);
void setObjHitBreakSide(int a4);
void setObjHitSplitSleep(int a4);
int windowTryAgain(void);
int AdvStateReplay2(void);
int nlsndGetMidiChInfo(int a4, int a5, int a6);
int AdvStateReplay(void);
int nldispstripTexSub(int a4, int a5);
int AdvStateLogo(void);
int nldispstripTexOfsSub(int a4, int a5);
int nlsndPackLoadStatus(void);
int Drv_ExecGetOff(void);
int Drv_ExecGetOn(void);
int ADXT_ExecErrChk(int a4);
int menuModeInit(void);
int EndPsg_Execute(int a4);
void ndPeriCheck(void);
int ExecEffectSmoke(int a4);
int mwSbOpenPort(int a4);
int ExecEndRoll(void);
int ndPeriCheck2(int a4, int a5);
int ExecNameEntrySelect(void);




















































































































































































































