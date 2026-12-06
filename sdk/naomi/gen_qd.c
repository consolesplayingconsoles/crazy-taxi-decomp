/* Straight-line functions with calls and guards (batch gen_qd): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int nlCalcVector(int, int);
int nlTransposeMatrix(void);
int nlMakeFastModelProjectMatrix(void);
int nlMvLoadFlatMatrix(void);
int nlMvObjPutSub(int, int);
int kmSetCheapShadowMode(int);
int nlInvertMatrix(int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlCalcPoint(int, int);

struct o0_float { float v; };
struct o0_int { int v; };
struct o0_short { short v; };
struct o0_uint { unsigned int v; };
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
struct o4_uint { char p[0x4]; unsigned int v; };
struct o8_float { char p[0x8]; float v; };
struct o8_int { char p[0x8]; int v; };
struct o8_uint { char p[0x8]; unsigned int v; };
struct oC_float { char p[0xC]; float v; };
struct oC_uint { char p[0xC]; unsigned int v; };
int kmChangeDisplayFilterMode(int, int, int, int);
int kmRenderTexture(int, int, int, int);
int kmSetEORCallback(int, int);
int kmSetTexOverflowCallback(int, int);
int nlCalcPoint4(int, int);
int nlIntrSetHSynchLine(int);
int nlMatrixMode(int);
int nlSetBackColor(int, int, int);
int nlSetIntrFunction(int, int);
int nlSetIntrPriority(int, int);
int nlSetWindowSize(float, float, float, float);
int nlSynchFunction(int);
int nl_set_cnv_proj_pers(void);
int syChainAddHandler(int, int, int, int);
int nlMvObjPut(int a4, int a5);
int nlInitInterrupt0(int a4);
void nlRenderTextureEnd(int a4, int a5, int a6, int a7);
float nlSprPutPosSet(int a4, int a5, int a6, float f4, float f5, float f6, float f7, float f8, float f9, float f10);
int nlProjectScreen(int a4, int a5);
int nlSetDisplayConfig(int a4, int a5, int a6, int a7);

int nlMvObjPut(int a4, int a5)
{
    register int t28;
    register float u20;
    register int t30;

    nlPushMatrix(0x0);
    kmSetCheapShadowMode((*(int *)((a5 + 0x10))));
    (((struct o0_float *)0xC2B7678)->v) = ((((struct o18_float *)(a5))->v));
    (((struct o4_float *)0xC2B7678)->v) = ((((struct o1C_float *)(a5))->v));
    (((struct o8_float *)0xC2B7678)->v) = ((((struct o20_float *)(a5))->v));
    nlTransposeMatrix();
    nlCalcVector(0xC2B7678, 0xC2B7678);
    nlTransposeMatrix();
    if (((*(int *)((a5 + 0x0))) & 1) != 0) {
        nlPushMatrix(0x0);
        nlInvertMatrix(0x0);
        nlCalcPoint((a5 + 0x18), 0xC2B7688);
        nlPopMatrix(0x1);
    }
    nlMakeFastModelProjectMatrix();
    nlMvLoadFlatMatrix();
    if (((*(int *)((a5 + 0x0))) & 1) == 0) {
        u20 = (((struct o14_float *)(a5))->v);
        (((struct o20_float *)0xC2B7678)->v) = (((((struct o0_float *)0xC2B7678)->v)) * (-u20));
        (((struct o24_float *)0xC2B7678)->v) = (((((struct o4_float *)0xC2B7678)->v)) * (-u20));
        (((struct o28_float *)0xC2B7678)->v) = (((((struct o8_float *)0xC2B7678)->v)) * (-u20));
        nlCalcVector(0xC2B7698, 0xC2B7698);
    }
    t28 = a4;
    for (;;) {
        if ((*(int *)((t28 + 0x0))) == 0) {
            break;
        }
        (((struct oC_uint *)0xC2B7678)->v) = 0x0;
        t30 = *(int *)((t28 + 0x0));
        t28 = (t28 + 0x4);
        nlMvObjPutSub(t30, a5);
    }
    return nlPopMatrix(0x1);
}
