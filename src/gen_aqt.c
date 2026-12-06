/* Straight-line functions with calls and guards (batch gen_aqt): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int nlAddVector(int, int);
float nlLength(int, int);
struct o0_int { int v; };
struct o4_int { char p[0x4]; int v; };


struct o0_float { float v; };
struct o0_uint { unsigned int v; };
struct o14_int { char p[0x14]; int v; };
struct o14_uint { char p[0x14]; unsigned int v; };
struct o1C_uint { char p[0x1C]; unsigned int v; };
struct o24_float { char p[0x24]; float v; };
struct o24_short { char p[0x24]; short v; };
struct o28_int { char p[0x28]; int v; };
struct o28_uint { char p[0x28]; unsigned int v; };
struct o2A_short { char p[0x2A]; short v; };
struct o30_float { char p[0x30]; float v; };
struct o30_short { char p[0x30]; short v; };
struct o34_float { char p[0x34]; float v; };
struct o36_short { char p[0x36]; short v; };
struct o3C_short { char p[0x3C]; short v; };
struct o4_float { char p[0x4]; float v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o42_short { char p[0x42]; short v; };
struct o48_short { char p[0x48]; short v; };
struct o4E_short { char p[0x4E]; short v; };
struct o54_short { char p[0x54]; short v; };
struct o5A_short { char p[0x5A]; short v; };
struct o8_float { char p[0x8]; float v; };
struct o8_int { char p[0x8]; int v; };
int CheckNameEntryPad(int, int, int, int, float, float, float);
int GetAverageAngle(int, int, float);
float fcvHermite(int, int, float);
int fcvHermiteAngle(int, int, float);
float getNearLineIndex(int, int, int, int, int, float);
float nlFastSin(int);
int nlGetAverageVector(int, int, int, float, float);
int nlGetTranslate(int);
int nlObjPutUseViewMatrix(int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlTranslate(float, float, float);
int nlTranslateV(int);
int pfAddNumber(int, int);
int pfCleanString(void);
int pfLocate(float, float);
int pfPuts(int);
int sklRotate(int);
int SklIpPlay(int a4, int a5, int a6, int a7, int a8, int a9, float f4);
int GetStopPosCenter(int a4, int a5, int a6);
int fcvCalcAngle(int a4, int a5, int a6, float f4);
float fcvCalcPosition(int a4, int a5, int a6, float f4);
int ExecNameEntryScroll(int a4, int a5, int a6, int a7, float f4, float f5, float f6);
float navi_GetRouteDataC(int a4, int a5, float f4);

int GetStopPosCenter(int a4, int a5, int a6)
{
    int stk[5];
    register int t6;
    register int t7;
    register int t8;
    register int t27;
    register int t28;
    register float u29;
    register int t4;
    register float u18;
    register float u19;
    register float u20;
    register float u41;
    register float t30;
    register int t5;
    register int t26;

    *(unsigned int *)(((int)stk + 0)) = a6;
    t4 = *(int *)(((((((struct o4_int *)0xC1EE210)->v)) << 2) + (*(int *)((0xC0ED974 + (((((struct o0_int *)0xC1EE210)->v)) << 2))))));
    *(unsigned int *)(((int)stk + 4)) = ((a4 << 2) << 1);
    t5 = *(int *)(((t4 + ((a4 << 2) << 1)) + 0x4));
    t6 = *(int *)(((t4 + ((a4 << 2) << 1)) + 0x0));
    { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 0) + 0x8)) = *(struct mv3 *)(0xC08AD94); }
    if ((int)t6 > 0) {
        t7 = 0x0;
        t8 = t5;
        for (;;) {
            nlAddVector((((int)stk + 0) + 0x8), t8);
            t7 = (t7 + 0x1);
            t8 = (t8 + 0xC);
            if ((int)t7 >= (int)t6) {
                break;
            }
        }
    }
    u18 = *(float *)(((int)stk + 8));
    *(float *)(((int)stk + 8)) = (u18 * (1.0f / (float)t6));
    *(float *)((a5 + 0x0)) = (u18 * (1.0f / (float)t6));
    u19 = *(float *)(((int)stk + 12));
    *(float *)(((int)stk + 12)) = (u19 * (1.0f / (float)t6));
    (((struct o4_float *)(a5))->v) = (u19 * (1.0f / (float)t6));
    u20 = *(float *)(((int)stk + 16));
    *(float *)(((int)stk + 16)) = (u20 * (1.0f / (float)t6));
    (((struct o8_float *)(a5))->v) = (u20 * (1.0f / (float)t6));
    t26 = *(int *)((((*(int *)(((((((struct o4_int *)0xC1EE210)->v)) << 2) + (*(int *)((0xC0ED974 + (((((struct o0_int *)0xC1EE210)->v)) << 2))))))) + (*(int *)(((int)stk + 4)))) + 0x4));
    u41 = 0.0f;
    if ((int)t6 > 0) {
        t27 = 0x0;
        t28 = t26;
        u29 = 0.0f;
        for (;;) {
            t30 = nlLength(a5, t28);
            t28 = (t28 + 0xC);
            if (t30 > u29) {
                u29 = t30;
            }
            t27 = (t27 + 0x1);
            if ((int)t27 >= (int)t6) {
                break;
            }
        }
        u41 = u29;
    }
    *(float *)(((*(int *)(((int)stk + 0))) + 0x0)) = (u41 * 1.19999993f);
    return 0xC025B2C;
}
