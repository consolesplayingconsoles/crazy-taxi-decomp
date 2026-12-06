/* Straight-line functions with calls and guards (batch gen_m): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_uint { unsigned int v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o8_uint { char p[0x8]; unsigned int v; };
struct oC_uint { char p[0xC]; unsigned int v; };
int kmSetEORCallback(int, int);
int kmSetTexOverflowCallback(int, int);
int nlIntrSetHSynchLine(int);
int nlSetIntrFunction(int, int);
int nlSetIntrPriority(int, int);
int nlSynchFunction(int);
int syChainAddHandler(int, int, int, int);

struct o0_float { float v; };
struct o0_int { int v; };
struct o0_short { short v; };
struct o0_ushort { unsigned short v; };
struct o10_float { char p[0x10]; float v; };
struct o14_float { char p[0x14]; float v; };
struct o18_float { char p[0x18]; float v; };
struct o1C_float { char p[0x1C]; float v; };
struct o2_short { char p[0x2]; short v; };
struct o2_ushort { char p[0x2]; unsigned short v; };
struct o20_float { char p[0x20]; float v; };
struct o24_float { char p[0x24]; float v; };
struct o28_float { char p[0x28]; float v; };
struct o4_float { char p[0x4]; float v; };
struct o4_int { char p[0x4]; int v; };
struct o8_float { char p[0x8]; float v; };
struct o8_int { char p[0x8]; int v; };
struct oC_float { char p[0xC]; float v; };
int kmChangeDisplayFilterMode(int, int, int, int);
int kmRenderTexture(int, int, int, int);
int kmSetCheapShadowMode(int);
int nlCalcPoint(int, int);
int nlCalcPoint4(int, int);
int nlCalcVector(int, int);
int nlInvertMatrix(int);
int nlMakeFastModelProjectMatrix(void);
int nlMatrixMode(int);
int nlMvLoadFlatMatrix(void);
int nlMvObjPutSub(int, int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlSetBackColor(int, int, int);
int nlSetWindowSize(float, float, float, float);
int nlTransposeMatrix(void);
int nl_set_cnv_proj_pers(void);
int nlMvObjPut(int a4, int a5);
int nlInitInterrupt0(int a4);
void nlRenderTextureEnd(int a4, int a5, int a6, int a7);
float nlSprPutPosSet(int a4, int a5, int a6, float f4, float f5, float f6, float f7, float f8, float f9, float f10);
int nlProjectScreen(int a4, int a5);
int nlSetDisplayConfig(int a4, int a5, int a6, int a7);

int nlInitInterrupt0(int a4)
{
    register int t1;
    register int t2;
    register int t0;

    t0 = _builtin_get_cr();
    _builtin_set_cr((_builtin_get_cr() & 0xFFFFFFFF) | 0x10000000);
    t1 = 0x0;
    for (;;) {
        *(unsigned int *)((0xC2B75B8 + t1)) = 0x0;
        *(unsigned int *)((0xC2B75EC + t1)) = 0xFFFFFFFF;
        t1 = (t1 + 0x4);
        if ((unsigned int)t1 >= (unsigned int)0x34) {
            break;
        }
    }
    t1 = 0x0;
    t2 = 0xC0D67EA;
    for (;;) {
        nlSetIntrPriority((*(short *)((t2 + 0x0))), (*(short *)((t2 + 0x2))));
        t1 = (t1 + 0x1);
        t2 = (t2 + 0x4);
        if ((int)t1 >= (int)0xC) {
            break;
        }
    }
    t1 = 0x0;
    for (;;) {
        nlSetIntrFunction(t1, 0x0);
        t1 = (t1 + 0x1);
        if ((int)t1 >= (int)0xD) {
            break;
        }
    }
    nlSynchFunction(0x0);
    kmSetEORCallback(0xC07B460, 0x0);
    (((struct o0_uint *)0xC2B75F0)->v) = (syChainAddHandler(0x900, 0xC07B480, 0x58, 0x0));
    (((struct o4_uint *)0xC2B75F0)->v) = (syChainAddHandler(0x920, 0xC07B4A0, 0x0, 0x0));
    if (a4 != 0) {
        (((struct o8_uint *)0xC2B75F0)->v) = (syChainAddHandler(0xA40, 0xC07B4C0, 0x0, 0x0));
        (((struct oC_uint *)0xC2B75F0)->v) = (syChainAddHandler(0xB00, 0xC07B4F0, 0x0, 0x0));
    }
    kmSetTexOverflowCallback(0xC07B520, 0x0);
    t1 = nlIntrSetHSynchLine(0x0);
    _builtin_set_cr((t0 & 0xFFFFFFFF));
    return t1;
}
