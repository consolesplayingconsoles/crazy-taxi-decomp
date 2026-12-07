/* Straight-line functions with calls and guards (batch gen_hq): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int CheckNameEntryPad(float, float);
float nlFastSin(int);
int pfAddNumber(int, int);
int pfCleanString(void);
int pfLocate(float, float);
int pfPuts(int);
float ExecNameEntryScroll(float f4, float f5);

float ExecNameEntryScroll(float f4, float f5)
{
    int t1;
    float u14;
    float u15;
    float t17;
    float u18;
    float u19;
    int t25;
    float u21;

    CheckNameEntryPad(f4, f5);
    t1 = *(int *)0xC2864C4;
    *(unsigned int *)0xC2864C4 = (t1 - 1);
    if ((int)(t1 - 1) <= 0) {
        *(unsigned int *)0xC2864C4 = 0x0;
        *(unsigned int *)0xC2864B4 = 0x0;
        *(unsigned int *)0xC2864B0 = 0x0;
    }
    pfLocate(5.6e+02f, 4.2e+02f);
    pfCleanString();
    pfAddNumber(((int)((int)(*(int *)0xC2864C4) / (int)0x3C)), 0x0);
    pfPuts((*(int *)0xC08D678));
    u14 = 0.9f;
    u15 = *(float *)0xC2864D4;
    *(float *)0xC2864D4 = (u15 * u14);
    if (1.0f > (u15 * u14)) {
        t17 = nlFastSin((((*(int *)0xC2864D8) << 8) << 2));
        u18 = 0.5f;
        u19 = 1.5f;
        *(float *)0xC2864D4 = ((-(t17 * u18)) + u19);
        u21 = ((-(t17 * u18)) + u19);
    }
    t25 = *(int *)0xC2864D8;
    *(unsigned int *)0xC2864D8 = (t25 + 0x1);
    if ((int)(t25 + 0x1) > (int)0x10) {
        *(unsigned int *)0xC2864D8 = 0x0;
        *(float *)0xC2864D4 = 1.0f;
        *(unsigned int *)0xC2864CC = 0xC039E58;
        *(unsigned int *)0xC2864B0 = 0x0;
    }
    return u21;
}

/* Straight-line functions with calls and guards (batch gen_agn): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

float getNearLineIndex(int, int, int, int, int, float);
float navi_GetRouteDataC(int a4, int a5, int a6, int a7, float f4);
struct o0_uint { unsigned int v; };
struct o4_uint { char p[0x4]; unsigned int v; };


float navi_GetRouteDataC(int a4, int a5, int a6, int a7, float f4)
{
    int t14;
    float t21;
    int stk[12];

    int R0;
    int R1;
    int R2;
    int R3;
    int R4;
    int R5;
    int R6;
    int R7;
    int R8;
    int R9;
    int R10;
    int R11;
    int R12;
    int R13;
    int R14;
    float F0;
    float F4;
    float F15;
    int T_;
    R4 = a4;
    R5 = a5;
    R6 = a6;
    R7 = a7;
    F4 = f4;
    L_C02B146:;
    { struct mv3 { int w[3]; }; *(struct mv3 *)(0xC1EE1EC) = *(struct mv3 *)(R4); }
    R10 = (R4);
    R11 = (R5);
    R12 = (0x8);
    R13 = (((*(int *)0xC2A6690) + 0xEF4));
    R14 = (0x0);
    R8 = (0xC1EE200);
    R9 = (0xC049CE6);
    F15 = (999999.875f);
    goto L_C02B17C;
    L_C02B17C:;
    if ((R11 == 44)) goto L_C02B18C;
    goto L_C02B184;
    L_C02B184:;
    if ((R11 != 55)) goto L_C02B198;
    goto L_C02B18C;
    L_C02B18C:;
    R0 = (R14);
    if ((R14 != 7)) goto L_C02B198;
    goto L_C02B194;
    L_C02B194:;
    R14 = ((R14 + 0x1));
    goto L_C02B1BE;
    L_C02B1BE:;
    t14 = (int)(R14 + 0x1) <= (int)R12;
    R13 = ((R13 + 0xC));
    R14 = ((R14 + 0x1));
    if (t14) goto L_C02B17C;
    goto L_C02B1C6;
    L_C02B1C6:;
    return F0;
    L_C02B198:;
    t21 = getNearLineIndex(0x0, (*(int *)((R13 + 0x0))), (*(int *)(((*(int *)((R13 + 0x4))) + 0x0))), (((int)stk + 4) + 0x4), (R10), F4);
    F0 = (t21);
    F4 = (t21);
    if ((!(F15 > t21))) goto L_C02B1BE;
    goto L_C02B1B0;
    L_C02B1B0:;
    *(float *)((R8 + 0x0)) = F4;
    (((struct o0_uint *)0xC1EE1F8)->v) = R14;
    (((struct o4_uint *)0xC1EE1F8)->v) = (*(int *)(((int)stk + 8)));
    F15 = (F4);
    goto L_C02B1BE;
}

