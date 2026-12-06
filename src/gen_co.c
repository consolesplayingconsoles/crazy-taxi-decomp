/* Straight-line functions with calls and guards (batch gen_co): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_float { float v; };
struct o0_int { int v; };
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
struct o4_int { char p[0x4]; int v; };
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
int nlAddVector(int, int);
float nlFastSin(int);
int nlGetAverageVector(int, int, int, float, float);
int nlGetTranslate(int);
float nlLength(int, int);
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

int ExecNameEntryScroll(int a4, int a5, int a6, int a7, float f4, float f5, float f6)
{
    register int t0;
    register float u0;
    register int t1;
    register float u1;

    CheckNameEntryPad(a4, a5, a6, a7, f4, f5, f6);
    t0 = (((struct o14_int *)0xC2864B0)->v);
    (((struct o14_uint *)0xC2864B0)->v) = (t0 - 1);
    if ((int)(t0 - 1) <= 0) {
        (((struct o14_uint *)0xC2864B0)->v) = 0x0;
        (((struct o4_uint *)0xC2864B0)->v) = 0x0;
        (((struct o0_uint *)0xC2864B0)->v) = 0x0;
    }
    pfLocate(((((struct o4_float *)0xC03A164)->v)), ((((struct o0_float *)0xC03A164)->v)));
    pfCleanString();
    pfAddNumber(((int)((int)((((struct o14_int *)0xC2864B0)->v)) / (int)0x3C)), 0x0);
    pfPuts((*(int *)0xC08D678));
    u0 = (((struct o24_float *)0xC03A164)->v);
    u1 = (((struct o24_float *)0xC2864B0)->v);
    (((struct o24_float *)0xC2864B0)->v) = (u1 * u0);
    t0 = 0xC03A188;
    if (1.0f > (u1 * u0)) {
        u0 = (-((nlFastSin(((((((struct o28_int *)0xC2864B0)->v)) << 8) << 2))) * ((((struct o30_float *)0xC03A164)->v))));
        (((struct o24_float *)0xC2864B0)->v) = (u0 + ((((struct o34_float *)0xC03A164)->v)));
        t0 = 0xC03A198;
    }
    t1 = (((struct o28_int *)0xC2864B0)->v);
    (((struct o28_uint *)0xC2864B0)->v) = (t1 + 0x1);
    if ((int)(t1 + 0x1) > (int)0x10) {
        (((struct o28_uint *)0xC2864B0)->v) = 0x0;
        (((struct o24_float *)0xC2864B0)->v) = 1.0f;
        (((struct o1C_uint *)0xC2864B0)->v) = 0xC039E58;
        (((struct o0_uint *)0xC2864B0)->v) = 0x0;
    }
    return t0;
}

float navi_GetRouteDataC(int a4, int a5, float f4)
{
    int stk[2];
    register int t7;
    register int t1;
    register int t2;
    register int t3;
    register int t4;
    register int t5;
    register int t6;
    register float u9;
    register float u10;
    register float u8;
    register int t22;
    register int t23;
    register int t24;
    register int t25;
    register int t26;

    { struct mv3 { int w[3]; }; *(struct mv3 *)(0xC1EE1EC) = *(struct mv3 *)(a4); }
    t1 = 0xC1EE1EC;
    t2 = 0xC2A6690;
    t3 = 0xEF4;
    t4 = a4;
    t5 = a5;
    t6 = ((*(int *)0xC2A6690) + 0xEF4);
    t7 = 0x0;
    u9 = f4;
    u10 = 999999.875f;
    for (;;) {
        if (((a5 != 44) && (a5 != 55)) || (t7 != 7)) {
            *(int *)((int)stk + 0) = a4;
            t5 = (*(int *)((t6 + 0x0)));
            t4 = 0x0;
            u8 = (getNearLineIndex(t4, t5, (*(int *)(((*(int *)((t6 + 0x4))) + 0x0))), (((int)stk + 0) + 0x4), a4, u9));
            u9 = u8;
            if (u10 > u9) {
                t1 = 0xC1EE1FC;
                t2 = 0xC1EE1F8;
                u10 = u9;
                *(float *)0xC1EE200 = u10;
                *(unsigned int *)((t2 + 0x0)) = t7;
                t3 = (*(int *)(((int)stk + 4)));
                *(unsigned int *)((t1 + 0x0)) = t3;
                t22 = t1;
                t23 = t2;
                t24 = t3;
            }
        } else {
            t7 = (t7 + 0x1);
            t22 = t1;
            t23 = t2;
            t24 = t3;
            t25 = t4;
            t26 = t5;
        }
        t1 = t22;
        t7 = (t7 + 0x1);
        t2 = t23;
        t3 = t24;
        t4 = t25;
        t5 = t26;
        t6 = (t6 + 0xC);
        if ((int)t7 > (int)0x8) {
            break;
        }
    }
    return u8;
}
