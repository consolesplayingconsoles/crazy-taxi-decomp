/* Straight-line functions with calls and guards (batch gen_afg): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

float fcvHermite(int, int, float);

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

float fcvCalcPosition(int a4, int a5, int a6, float f4)
{
    register int t3;
    register int t6;
    register int t0;
    register int t4;
    register int t1;
    register int t2;
    register int t5;
    register float u1;
    register float u0;

    t0 = 0x0;
    t1 = (0x0 + a5);
    t2 = (0x0 + a5);
    t3 = a4;
    for (;;) {
        t4 = 0x0;
        t5 = a5;
        t6 = a6;
        for (;;) {
            if ((int)t4 >= (int)((*(int *)((t3 + 0x0))) - 1)) {
                t0 = (t0 + 0x1);
                t2 = (t2 + 0x4);
                t3 = ((((*(int *)((t3 + 0x0))) << 2) << 2) + t3);
                t3 = (t3 + 0x4);
                t1 = (t1 + 0x4);
                if ((int)t0 >= (int)0x3) {
                    return u0;
                }
                t4 = 0x0;
                continue;
            }
            t6 = t4;
            t5 = t3;
            t6 = (t6 << 2);
            t5 = (t5 + 0x4);
            t6 = (t6 << 2);
            t5 = (t5 + t6);
            u1 = (float)(*(int *)((t5 + 0x0)));
            if (!(u1 > f4)) {
                u1 = (float)(*(int *)((t5 + 0x10)));
                if (u1 > f4) {
                    break;
                }
            }
            u1 = (float)((*(int *)((((t3 + 0x4) + t6) + 0x10))));
            if (u1 == f4) {
                t6 = (t6 + (t3 + 0x4));
                u1 = (*(float *)((t6 + (0x14))));
                *(float *)((t2 + 0x0)) = u1;
                t0 = (t0 + 0x1);
                t2 = (t2 + 0x4);
                t3 = ((((*(int *)((t3 + 0x0))) << 2) << 2) + t3);
                t3 = (t3 + 0x4);
                t1 = (t1 + 0x4);
                if ((int)t0 >= (int)0x3) {
                    return u0;
                }
                t4 = 0x0;
                continue;
            }
            t4 = (t4 + 0x1);
        }
        t4 = *(int *)((((t3 + 0x4) + t6) + 0x0));
        u0 = (fcvHermite(((t3 + 0x4) + t6), (((t3 + 0x4) + t6) + 0x10), ((f4 - (float)t4) / (float)((*(int *)(((((t3 + 0x4) + t6) + 0x10) + 0x0))) - t4))));
        *(float *)((t1 + 0x0)) = u0;
        t0 = (t0 + 0x1);
        t2 = (t2 + 0x4);
        t3 = ((((*(int *)((t3 + 0x0))) << 2) << 2) + t3);
        t3 = (t3 + 0x4);
        t1 = (t1 + 0x4);
        if ((int)t0 >= (int)0x3) {
            break;
        }
    }
    return u0;
}
