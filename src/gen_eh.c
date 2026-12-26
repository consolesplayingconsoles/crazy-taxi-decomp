/* Straight-line functions with calls and guards (batch gen_eh): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int pfSetFilterMode(int);
int windowOpenStep(void);
int windowEnterStep(void);
int GetNowLanguage(int);
int nd_SprPut(int, int, float, float);
int sys_init(void);
int nlSysInitStripContextVtx(int);
int nlSysInitStripContextBG(int);
int nl_system_config_init(int);
int nlSetFatalErrorMode(int);
int nlSetWindowSize(float, float, float, float);
int game_memcmp(int, int, int);
int PutVM_Message(int, int, int, float, float);
int ResetFadeColor(void);
extern void _builtin_set_imask(int);
int kmInitDevice(void);
int kmSetCullingRegister(float);
int kmSetDisplayMode(int, int, int, int);
int kmSetPALEXTCallback(int);
int kmSetWaitVsyncCount(int);
int game_memmove(int, int, int);
int menuCursor(int, int, int);
int nlObjPutSetFadeColor(float, float, float);
int pfColor(int, int, int, int);
float pfLength(int);
int pfLocate(float, float);
int pfPuts(int);
int pfSetFont(int);
int pfSetZ(float);
int pfSize(float, float);
int putLevelCTFontAssist(int, int, int, int, int);
int putMenuValue(int a4, int a5, int a6, int a7);
void nlInitLibrary0(int a4, int a5, int a6);
int Put_Remain_Icon(void);
int windowNameConfirm(void);


