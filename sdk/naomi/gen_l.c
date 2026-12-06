/* Straight-line functions with calls and guards (batch gen_l): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_int { int v; };
struct o0_uint { unsigned int v; };
struct o10_float { char p[0x10]; float v; };
struct o14_float { char p[0x14]; float v; };
struct o34_int { char p[0x34]; int v; };
struct o4_float { char p[0x4]; float v; };
struct o4_int { char p[0x4]; int v; };
struct o8_float { char p[0x8]; float v; };
struct oC_float { char p[0xC]; float v; };
int kmSetSystemConfiguration(int, int, int, int);
int nlLoadDummyTexture(void);
int nlCreateVertexBuffer_clx22(int a4, int a5, int a6, int a7);
int nlIntrSetVectorFunction(int a4, int a5);


struct o0_float { float v; };
struct o0_short { short v; };
struct o0_ushort { unsigned short v; };
struct o18_float { char p[0x18]; float v; };
struct o1C_float { char p[0x1C]; float v; };
struct o2_short { char p[0x2]; short v; };
struct o2_ushort { char p[0x2]; unsigned short v; };
struct o20_float { char p[0x20]; float v; };
struct o24_float { char p[0x24]; float v; };
struct o28_float { char p[0x28]; float v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o8_int { char p[0x8]; int v; };
struct o8_uint { char p[0x8]; unsigned int v; };
struct oC_uint { char p[0xC]; unsigned int v; };
int kmChangeDisplayFilterMode(int, int, int, int);
int kmRenderTexture(int, int, int, int);
int kmSetCheapShadowMode(int);
int kmSetEORCallback(int, int);
int kmSetTexOverflowCallback(int, int);
int nlCalcPoint(int, int);
int nlCalcPoint4(int, int);
int nlCalcVector(int, int);
int nlIntrSetHSynchLine(int);
int nlInvertMatrix(int);
int nlMakeFastModelProjectMatrix(void);
int nlMatrixMode(int);
int nlMvLoadFlatMatrix(void);
int nlMvObjPutSub(int, int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlSetBackColor(int, int, int);
int nlSetIntrFunction(int, int);
int nlSetIntrPriority(int, int);
int nlSetWindowSize(float, float, float, float);
int nlSynchFunction(int);
int nlTransposeMatrix(void);
int nl_set_cnv_proj_pers(void);
int syChainAddHandler(int, int, int, int);
int nlMvObjPut(int a4, int a5);
int nlInitInterrupt0(int a4);
void nlRenderTextureEnd(int a4, int a5, int a6, int a7);
float nlSprPutPosSet(int a4, int a5, int a6, float f4, float f5, float f6, float f7, float f8, float f9, float f10);
int nlProjectScreen(int a4, int a5);
int nlSetDisplayConfig(int a4, int a5, int a6, int a7);

void nlRenderTextureEnd(int a4, int a5, int a6, int a7)
{
    register int t0;
    register int t1;
    register int t2;
    register int t3;

    t0 = (((struct o8_int *)0xC2B31BC)->v);
    t1 = (((struct o0_int *)0xC2B31BC)->v);
    if ((int)t0 >= 0) {
        t2 = *(int *)0xC2B29C0;
        t3 = *(int *)(((t1 + ((t0 << 2) << 2)) + 0x4));
        if ((*(int *)((((t3 * 0x3C) + t2) + 0x28))) == 0) {
            kmRenderTexture(((t3 * 0x3C) + t2), a5, a6, a7);
        }
        *(volatile unsigned int *)0xA05F8068 = (((*(short *)(((t1 + ((t0 << 2) << 2)) + 0xC))) - 1) << 16);
        *(volatile unsigned int *)0xA05F806C = (((*(short *)(((t1 + ((t0 << 2) << 2)) + 0xE))) - 1) << 16);
        (((struct o8_uint *)0xC2B31BC)->v) = 0xFFFFFFFF;
        nlSetWindowSize(((((struct oC_float *)0xC2B31BC)->v)), ((((struct o10_float *)0xC2B31BC)->v)), ((((struct o14_float *)0xC2B31BC)->v)), ((((struct o18_float *)0xC2B31BC)->v)));
        t0 = *(signed char *)0xC2B31D8;
        nlMatrixMode(0x3);
        nl_set_cnv_proj_pers();
        nlMatrixMode(t0);
    return;
    }
}
