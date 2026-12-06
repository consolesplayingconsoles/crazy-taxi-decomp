/* Straight-line functions with calls and guards (batch gen_cx): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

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

float nlSprPutPosSet(int a4, int a5, int a6, float f4, float f5, float f6, float f7, float f8, float f9, float f10)
{
    int stk[9];
    register int t13;
    register float u14;
    register float u15;
    register float u7;
    register int t0;
    register float u8;
    register int t10;
    register int t11;
    register int t12;
    register float u16;
    register float u22;
    register float u23;
    register float u21;
    register float u26;
    register float u28;
    register float u17;
    register float u18;
    register float u19;
    register float u29;
    register float u30;
    register float u20;
    register float u25;
    register float u27;

    { struct mv8 { int w[8]; }; *(struct mv8 *)((((int)stk + 0) + 0x4)) = *(struct mv8 *)(0xC0D68A0); }
    t0 = *(int *)((a4 + 0x34));
    u7 = 1.0f;
    u8 = 1.0f;
    if ((t0 & 15) == 0) {
    } else {
        *(unsigned int *)(((int)stk + 0)) = t0;
        u7 = (float)(t0 & 0x3);
        u8 = (float)((((*(int *)(((int)stk + 0))) >> 1) >> 1) & 0x3);
    }
    t10 = 0x4;
    t11 = a5;
    t12 = a6;
    t13 = (((int)stk + 0) + 0x4);
    for (;;) {
        u16 = *(float *)((t13 + 0x0));
        t13 = (t13 + 0x4);
        u17 = *(float *)((t13 + 0x0));
        t13 = (t13 + 0x4);
        u18 = (((struct o4_float *)(a4))->v);
        u19 = (((struct o8_float *)(a4))->v);
        u22 = u18;
        u23 = u19;
        if ((u16 - u7) != 0.0f) {
            u15 = (f4 * f6);
            u15 = (u15 * (u16 - u7));
            u14 = (u16 - u7);
            u20 = (f4 * f7);
            u21 = u18;
            u21 = u21 + u14 * u20;
            u15 = (-u15);
            u22 = u21;
            u23 = (u19 + u15);
        }
        u29 = u22;
        u30 = u23;
        if ((u17 - u8) != 0.0f) {
            u14 = (u17 - u8);
            u25 = (f5 * f7);
            u26 = u23;
            u26 = u26 + u14 * u25;
            u27 = (f5 * f6);
            u28 = u22;
            u28 = u28 + u14 * u27;
            u29 = u28;
            u30 = u26;
        }
        t10 = (t10 - 1);
        *(float *)((t11 + 0x0)) = u29;
        *(float *)((t12 + 0x0)) = u30;
        t12 = (t12 + 0x4);
        t11 = (t11 + 0x4);
        if (t10 == 0) {
            break;
        }
    }
    return u14;
}
