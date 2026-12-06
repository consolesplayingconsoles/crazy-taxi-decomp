/* Straight-line functions with calls and guards (batch gen_aea): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int GetAverageAngle(int, int, float);
int nlGetAverageVector(int, int, int, float, float);
int nlGetTranslate(int);
int nlObjPutUseViewMatrix(int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlTranslate(float, float, float);
int nlTranslateV(int);
int sklRotate(int);
struct o24_short { char p[0x24]; short v; };
struct o2A_short { char p[0x2A]; short v; };
struct o30_short { char p[0x30]; short v; };
struct o36_short { char p[0x36]; short v; };
struct o3C_short { char p[0x3C]; short v; };
struct o42_short { char p[0x42]; short v; };
struct o48_short { char p[0x48]; short v; };
struct o4E_short { char p[0x4E]; short v; };
struct o54_short { char p[0x54]; short v; };
struct o5A_short { char p[0x5A]; short v; };


struct o0_float { float v; };
struct o0_int { int v; };
struct o0_uint { unsigned int v; };
struct o14_int { char p[0x14]; int v; };
struct o14_uint { char p[0x14]; unsigned int v; };
struct o1C_uint { char p[0x1C]; unsigned int v; };
struct o24_float { char p[0x24]; float v; };
struct o28_int { char p[0x28]; int v; };
struct o28_uint { char p[0x28]; unsigned int v; };
struct o30_float { char p[0x30]; float v; };
struct o34_float { char p[0x34]; float v; };
struct o4_float { char p[0x4]; float v; };
struct o4_int { char p[0x4]; int v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o8_float { char p[0x8]; float v; };
struct o8_int { char p[0x8]; int v; };
int CheckNameEntryPad(int, int, int, int, float, float, float);
float fcvHermite(int, int, float);
int fcvHermiteAngle(int, int, float);
float getNearLineIndex(int, int, int, int, int, float);
int nlAddVector(int, int);
float nlFastSin(int);
float nlLength(int, int);
int pfAddNumber(int, int);
int pfCleanString(void);
int pfLocate(float, float);
int pfPuts(int);
int SklIpPlay(int a4, int a5, int a6, int a7, int a8, int a9, float f4);
int GetStopPosCenter(int a4, int a5, int a6);
int fcvCalcAngle(int a4, int a5, int a6, float f4);
float fcvCalcPosition(int a4, int a5, int a6, float f4);
int ExecNameEntryScroll(int a4, int a5, int a6, int a7, float f4, float f5, float f6);
float navi_GetRouteDataC(int a4, int a5, float f4);

int SklIpPlay(int a4, int a5, int a6, int a7, int a8, int a9, float f4)
{
    int stk[9];
    register int t16;
    register int t0;
    register int t10;
    register int t14;
    register int t15;
    register int t11;
    register int t12;
    register int t19;
    register int t22;
    register int t26;

    *(unsigned int *)(((int)stk + 4)) = a4;
    *(unsigned int *)(((int)stk + 8)) = a5;
    *(unsigned int *)(((int)stk + 0)) = a6;
    *(unsigned int *)(((int)stk + 12)) = a7;
    t0 = *(int *)(((a8 << 2) + 0xC1331B0));
    *(unsigned int *)(((int)stk + 8)) = (((int)((int)(*(int *)(((int)stk + 8))) % (int)((unsigned short)(*(short *)(((*(int *)(((int)stk + 4))) + 0x0))) - 1))) + 0x1);
    *(unsigned int *)(((int)stk + 12)) = (((int)((int)(*(int *)(((int)stk + 12))) % (int)((unsigned short)(*(short *)(((*(int *)(((int)stk + 0))) + 0x0))) - 1))) + 0x1);
    t10 = *(int *)(((int)stk + 8));
    t11 = *(int *)(((int)stk + 4));
    t12 = *(int *)(((*(int *)(((int)stk + 4))) + 0x8));
    t14 = *(int *)(((int)stk + 0));
    t15 = *(int *)((t14 + 0x8));
    t16 = *(int *)(((int)stk + 12));
    nlPushMatrix(0x0);
    t19 = *(int *)(((int)stk + 0));
    t22 = *(int *)(((int)stk + 12));
    t26 = *(int *)(((int)stk + 8));
    nlGetAverageVector((((*(int *)(((int)stk + 4))) - (*(int *)(((*(int *)(((int)stk + 4))) + 0x4)))) + (((t26 << 1) + t26) << 2)), ((t19 - (*(int *)((t19 + 0x4)))) + (((t22 << 1) + t22) << 2)), (((int)stk + 0) + 0x18), (1.0f - f4), f4);
    if (a9 == 0) {
        nlTranslateV((((int)stk + 0) + 0x18));
    } else {
        nlTranslate(0.0f, (*(float *)(((int)stk + 28))), 0.0f);
    }
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)((((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x0))), (*(short *)((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x0))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)((((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x2))), (*(short *)((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)((((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x4))), (*(short *)((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    nlPushMatrix(0x0);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x30);
    *(unsigned int *)(((int)stk + 4)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x30);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x0))), ((((struct o30_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x20);
    if ((*(int *)(((t0 + 0x20) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x20) + 0x0))));
    }
    switch (a8) {
    case 1:
        nlObjPutUseViewMatrix(0xC567178);
        break;
    case 3:
        nlObjPutUseViewMatrix(0xC495C20);
        break;
    case 12:
        nlObjPutUseViewMatrix(0xC5A0878);
        break;
    case 17:
        nlObjPutUseViewMatrix(0xC4A2C40);
        break;
    case 18:
        nlObjPutUseViewMatrix(0xC4A49E0);
        break;
    case 19:
        nlObjPutUseViewMatrix(0xC4A68B0);
        break;
    case 20:
        nlObjPutUseViewMatrix(0xC4A87C8);
        break;
    case 21:
        nlObjPutUseViewMatrix(0xC4AAA40);
        break;
    case 23:
        nlObjPutUseViewMatrix(0xC4B15B8);
        break;
    case 29:
        nlObjPutUseViewMatrix(0xC4D35A8);
        break;
    case 34:
        nlObjPutUseViewMatrix(0xC4EE460);
        break;
    case 37:
        nlObjPutUseViewMatrix(0xC5027E8);
        break;
    case 53:
        nlObjPutUseViewMatrix(0xC55C470);
        break;
    case 54:
        nlObjPutUseViewMatrix(0xC4D35A8);
        break;
    case 59:
        nlObjPutUseViewMatrix(0xC56E778);
        break;
    case 61:
        nlObjPutUseViewMatrix(0xC49AFA8);
        break;
    }
    nlPushMatrix(0x0);
    nlTranslateV(0xC0D5430);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x6);
    *(unsigned int *)(((int)stk + 4)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x6);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x0))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x6) + 0x0))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x4);
    if ((*(int *)(((t0 + 0x4) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x4) + 0x0))));
    }
    if ((unsigned int)(a8 - 1) < (unsigned int)0x3E) {
        switch (((a8 - 1) << 1)) {
            case 0:
            {
                nlObjPutUseViewMatrix(0xC5634F8);
                nlObjPutUseViewMatrix(0xC5638B8);
                nlObjPutUseViewMatrix(0xC563D68);
            }
                break;
            case 2:
            {
                nlObjPutUseViewMatrix(0xC572F28);
                nlObjPutUseViewMatrix(0xC572D08);
                nlObjPutUseViewMatrix(0xC573600);
            }
                break;
            case 4:
            {
                nlObjPutUseViewMatrix(0xC492DA0);
                nlObjPutUseViewMatrix(0xC493068);
            }
                break;
            case 6:
            {
                nlObjPutUseViewMatrix(0xC5849B0);
            }
                break;
            case 8:
            case 10:
            case 12:
            case 14:
            case 16:
            case 18:
            case 22:
            case 34:
            case 46:
            case 48:
            case 50:
            case 54:
            case 56:
            case 60:
            case 62:
            case 64:
            case 70:
            case 72:
            case 74:
            case 82:
            case 88:
            case 96:
            case 104:
            {
            }
                break;
            case 20:
            {
                nlObjPutUseViewMatrix(0xC59E200);
            }
                break;
            case 24:
            {
                nlObjPutUseViewMatrix(0xC5A1B78);
            }
                break;
            case 26:
            {
                nlObjPutUseViewMatrix(0xC5A3430);
                nlObjPutUseViewMatrix(0xC5A3788);
            }
                break;
            case 28:
            {
                nlObjPutUseViewMatrix(0xC5A5CD0);
                nlObjPutUseViewMatrix(0xC5A6028);
            }
                break;
            case 30:
            {
                nlObjPutUseViewMatrix(0xC5A8688);
            }
                break;
            case 32:
            {
                nlObjPutUseViewMatrix(0xC4A1DC0);
            }
                break;
            case 36:
            {
                nlObjPutUseViewMatrix(0xC4A5A30);
            }
                break;
            case 38:
            {
                nlObjPutUseViewMatrix(0xC4A7900);
            }
                break;
            case 40:
            {
                nlObjPutUseViewMatrix(0xC4A9818);
            }
                break;
            case 42:
            {
                nlObjPutUseViewMatrix(0xC4ABD18);
            }
                break;
            case 44:
            {
                nlObjPutUseViewMatrix(0xC4AF058);
            }
                break;
            case 52:
            {
                nlObjPutUseViewMatrix(0xC4C5B10);
                nlObjPutUseViewMatrix(0xC4C5CF8);
                nlObjPutUseViewMatrix(0xC4C5EF8);
            }
                break;
            case 58:
            {
                nlObjPutUseViewMatrix(0xC4D6B70);
                nlObjPutUseViewMatrix(0xC4D6D60);
            }
                break;
            case 66:
            {
                nlObjPutUseViewMatrix(0xC4EC4E8);
            }
                break;
            case 68:
            {
                nlObjPutUseViewMatrix(0xC4F6420);
            }
                break;
            case 76:
            {
                nlObjPutUseViewMatrix(0xC50B4E0);
            }
                break;
            case 78:
            {
                nlObjPutUseViewMatrix(0xC511448);
                nlObjPutUseViewMatrix(0xC5116E8);
            }
                break;
            case 80:
            {
                nlObjPutUseViewMatrix(0xC516FD0);
            }
                break;
            case 84:
            {
                nlObjPutUseViewMatrix(0xC5227D0);
            }
                break;
            case 86:
            {
                nlObjPutUseViewMatrix(0xC527BC8);
            }
                break;
            case 90:
            {
                nlObjPutUseViewMatrix(0xC532F58);
            }
                break;
            case 92:
            {
                nlObjPutUseViewMatrix(0xC5386F8);
            }
                break;
            case 94:
            {
                nlObjPutUseViewMatrix(0xC53E200);
            }
                break;
            case 98:
            {
                nlObjPutUseViewMatrix(0xC549570);
            }
                break;
            case 100:
            {
                nlObjPutUseViewMatrix(0xC54EB48);
            }
                break;
            case 102:
            {
                nlObjPutUseViewMatrix(0xC5548A0);
            }
                break;
            case 106:
            {
                nlObjPutUseViewMatrix(0xC4A9818);
            }
                break;
            case 108:
            {
                nlObjPutUseViewMatrix(0xC4A9818);
            }
                break;
            case 110:
            {
                nlObjPutUseViewMatrix(0xC5227D0);
                nlObjPutUseViewMatrix(0xC4A9818);
            }
                break;
            case 112:
            {
                nlObjPutUseViewMatrix(0xC4A9818);
            }
                break;
            case 114:
            {
                nlObjPutUseViewMatrix(0xC5548A0);
                nlObjPutUseViewMatrix(0xC4A9818);
            }
                break;
            case 116:
            {
                nlObjPutUseViewMatrix(0xC569030);
                nlObjPutUseViewMatrix(0xC5693F0);
                nlObjPutUseViewMatrix(0xC5698A0);
            }
                break;
            case 118:
            {
                nlObjPutUseViewMatrix(0xC579890);
                nlObjPutUseViewMatrix(0xC579670);
                nlObjPutUseViewMatrix(0xC5794F0);
            }
                break;
            case 120:
            {
                nlObjPutUseViewMatrix(0xC4970A0);
                nlObjPutUseViewMatrix(0xC497368);
            }
                break;
            default:
            {
                nlObjPutUseViewMatrix(0xC58B1E0);
            }
                break;
        }
    }
    if (((((struct o4_int *)0xC13ED98)->v)) != 0) {
        nlGetTranslate(0xC13EDA4);
    }
    nlPopMatrix(0x1);
    nlPushMatrix(0x0);
    nlTranslateV(0xC0D543C);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x18);
    *(unsigned int *)(((int)stk + 4)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x18);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x0))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x18) + 0x0))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x10);
    if ((*(int *)(((t0 + 0x10) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x10) + 0x0))));
    }
    switch (a8) {
    case 1:
        nlObjPutUseViewMatrix(0xC5654D8);
        break;
    case 2:
        nlObjPutUseViewMatrix(0xC574EA0);
        break;
    case 4:
        nlObjPutUseViewMatrix(0xC586508);
        break;
    case 25:
        nlObjPutUseViewMatrix(0xC4BB208);
        break;
    case 32:
        nlObjPutUseViewMatrix(0xC4E21F8);
        break;
    case 42:
        nlObjPutUseViewMatrix(0xC51D520);
        break;
    case 59:
        nlObjPutUseViewMatrix(0xC56C0E8);
        break;
    case 60:
        nlObjPutUseViewMatrix(0xC57CEC8);
        break;
    case 62:
        nlObjPutUseViewMatrix(0xC58DAC0);
        break;
    }
    nlTranslateV(0xC0D5448);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x12);
    *(unsigned int *)(((int)stk + 4)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x12);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x0))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x12) + 0x0))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0xC);
    if ((*(int *)(((t0 + 0xC) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0xC) + 0x0))));
    }
    switch (a8) {
    case 4:
        nlObjPutUseViewMatrix(0xC585FA0);
        break;
    case 5:
        nlObjPutUseViewMatrix(0xC594548);
        break;
    case 62:
        nlObjPutUseViewMatrix(0xC58C9E8);
        break;
    }
    nlTranslateV(0xC0D5454);
    *(unsigned int *)(((int)stk + 4)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0xC);
    *(unsigned int *)(((int)stk + 0)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0xC);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x0))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0xC) + 0x0))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x8);
    if ((*(int *)(((t0 + 0x8) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x8) + 0x0))));
    }
    if (((((struct o0_int *)0xC13ED98)->v)) != 0) {
        if (a8 != 33) {
            if (a8 != 36) {
            } else {
                nlObjPutUseViewMatrix(0xC4FDD38);
            }
        } else {
            nlObjPutUseViewMatrix(0xC4EA2A8);
        }
    }
    nlPopMatrix(0x1);
    nlPushMatrix(0x0);
    nlTranslateV(0xC0D5460);
    *(unsigned int *)(((int)stk + 4)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x2A);
    *(unsigned int *)(((int)stk + 0)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x2A);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x0))), ((((struct o2A_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x1C);
    if ((*(int *)(((t0 + 0x1C) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x1C) + 0x0))));
    }
    switch (a8) {
    case 1:
        nlObjPutUseViewMatrix(0xC566CB0);
        break;
    case 2:
        nlObjPutUseViewMatrix(0xC5768B8);
        break;
    case 4:
        nlObjPutUseViewMatrix(0xC587E40);
        break;
    case 25:
        nlObjPutUseViewMatrix(0xC4BB7A8);
        break;
    case 32:
        nlObjPutUseViewMatrix(0xC4E2720);
        break;
    case 42:
        nlObjPutUseViewMatrix(0xC51DA80);
        break;
    case 59:
        nlObjPutUseViewMatrix(0xC56DCC0);
        break;
    case 60:
        nlObjPutUseViewMatrix(0xC57F2C8);
        break;
    case 62:
        nlObjPutUseViewMatrix(0xC58FB18);
        break;
    }
    nlTranslateV(0xC0D546C);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x24);
    *(unsigned int *)(((int)stk + 4)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x24);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x0))), ((((struct o24_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x18);
    if ((*(int *)(((t0 + 0x18) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x18) + 0x0))));
    }
    nlTranslateV(0xC0D5478);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x1E);
    *(unsigned int *)(((int)stk + 4)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x1E);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x0))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x1E) + 0x0))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x14);
    if ((*(int *)(((t0 + 0x14) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x14) + 0x0))));
    }
    if ((((((struct o0_int *)0xC13ED98)->v)) != 0) && (a8 == 35)) {
        nlObjPutUseViewMatrix(0xC4FA698);
    }
    nlPopMatrix(0x1);
    nlPopMatrix(0x1);
    nlPushMatrix(0x0);
    *(unsigned int *)(((int)stk + 4)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x5A);
    *(unsigned int *)(((int)stk + 0)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x5A);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x0))), ((((struct o5A_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x3C);
    if ((*(int *)(((t0 + 0x3C) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x3C) + 0x0))));
    }
    switch (a8) {
    case 2:
        nlObjPutUseViewMatrix(0xC5786B8);
        break;
    case 3:
        nlObjPutUseViewMatrix(0xC4948E0);
        break;
    case 14:
        nlObjPutUseViewMatrix(0xC5A57E8);
        break;
    case 15:
        nlObjPutUseViewMatrix(0xC5A8088);
        break;
    case 29:
        nlObjPutUseViewMatrix(0xC4D2010);
        break;
    case 31:
        nlObjPutUseViewMatrix(0xC4DCDE0);
        break;
    case 35:
        nlObjPutUseViewMatrix(0xC4F7C78);
        break;
    case 37:
        nlObjPutUseViewMatrix(0xC501220);
        break;
    case 39:
        nlObjPutUseViewMatrix(0xC50C828);
        break;
    case 44:
        nlObjPutUseViewMatrix(0xC528C18);
        break;
    case 45:
        nlObjPutUseViewMatrix(0xC52E6C8);
        break;
    case 46:
        nlObjPutUseViewMatrix(0xC533FA8);
        break;
    case 51:
        nlObjPutUseViewMatrix(0xC550020);
        break;
    case 54:
        nlObjPutUseViewMatrix(0xC4D2010);
        break;
    case 55:
        nlObjPutUseViewMatrix(0xC4DCDE0);
        break;
    case 60:
        nlObjPutUseViewMatrix(0xC5836A0);
        break;
    case 61:
        nlObjPutUseViewMatrix(0xC499990);
        break;
    }
    if (((((struct o8_int *)0xC13ED98)->v)) != 0) {
        nlGetTranslate(0xC13EDB0);
    }
    nlPushMatrix(0x0);
    nlTranslateV(0xC0D5484);
    *(unsigned int *)(((int)stk + 4)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x42);
    *(unsigned int *)(((int)stk + 0)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x42);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x0))), ((((struct o42_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x2C);
    if ((*(int *)(((t0 + 0x2C) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x2C) + 0x0))));
    }
    switch (a8) {
    case 25:
        nlObjPutUseViewMatrix(0xC4BC440);
        break;
    case 35:
        nlObjPutUseViewMatrix(0xC4F8138);
        break;
    case 42:
        nlObjPutUseViewMatrix(0xC51E450);
        break;
    case 44:
        nlObjPutUseViewMatrix(0xC529218);
        break;
    }
    nlTranslateV(0xC0D5490);
    *(unsigned int *)(((int)stk + 4)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x3C);
    *(unsigned int *)(((int)stk + 0)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x3C);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x0))), ((((struct o3C_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x28);
    if ((*(int *)(((t0 + 0x28) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x28) + 0x0))));
    }
    nlTranslateV(0xC0D549C);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x36);
    *(unsigned int *)(((int)stk + 4)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x36);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x0))), ((((struct o36_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x24);
    if ((*(int *)(((t0 + 0x24) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x24) + 0x0))));
    }
    nlPopMatrix(0x1);
    nlPushMatrix(0x0);
    nlTranslateV(0xC0D54A8);
    *(unsigned int *)(((int)stk + 4)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x54);
    *(unsigned int *)(((int)stk + 0)) = (((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x54);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x0))), ((((struct o54_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x2))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 4))) + 0x4))), (*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    *(unsigned int *)(((int)stk + 0)) = (t0 + 0x38);
    if ((*(int *)(((t0 + 0x38) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x38) + 0x0))));
    }
    switch (a8) {
    case 25:
        nlObjPutUseViewMatrix(0xC4BC8C8);
        break;
    case 35:
        nlObjPutUseViewMatrix(0xC4F85A8);
        break;
    case 42:
        nlObjPutUseViewMatrix(0xC51E990);
        break;
    case 44:
        nlObjPutUseViewMatrix(0xC5296D8);
        break;
    }
    nlTranslateV(0xC0D54B4);
    *(unsigned int *)(((int)stk + 0)) = (((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x4E);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle(((((struct o4E_short *)(((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2)))))->v)), ((((struct o4E_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x2))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x4E) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((*(int *)(((int)stk + 0))) + 0x4))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x4E) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    if ((*(int *)(((t0 + 0x34) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x34) + 0x0))));
    }
    nlTranslateV(0xC0D54C0);
    *(unsigned short *)(((int)stk + 16)) = (GetAverageAngle(((((struct o48_short *)(((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2)))))->v)), ((((struct o48_short *)(((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2)))))->v)), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 18)) = (GetAverageAngle((*(short *)(((((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x48) + 0x2))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x48) + 0x2))), (1.0f - f4)));
    *(unsigned short *)(((int)stk + 20)) = (GetAverageAngle((*(short *)(((((t11 - t12) + ((((t10 << 2) << 2) << 1) + (((t10 << 2) << 2) << 2))) + 0x48) + 0x4))), (*(short *)(((((t14 - t15) + ((((t16 << 2) << 2) << 1) + (((t16 << 2) << 2) << 2))) + 0x48) + 0x4))), (1.0f - f4)));
    sklRotate((((int)stk + 0) + 0x10));
    if ((*(int *)(((t0 + 0x30) + 0x0))) != 0) {
        nlObjPutUseViewMatrix((*(int *)(((t0 + 0x30) + 0x0))));
    }
    nlPopMatrix(0x1);
    nlPopMatrix(0x1);
    return (nlPopMatrix(0x1));
}
