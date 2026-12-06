/* Straight-line functions with calls and guards (batch gen_bk): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_short { short v; };
struct o0_uint { unsigned int v; };
struct o10_float { char p[0x10]; float v; };
struct o104_float { char p[0x104]; float v; };
struct o108_short { char p[0x108]; short v; };
struct o10A_short { char p[0x10A]; short v; };
struct o10C_short { char p[0x10C]; short v; };
struct o11C_float { char p[0x11C]; float v; };
struct o12C_float { char p[0x12C]; float v; };
struct o14_float { char p[0x14]; float v; };
struct o168_float { char p[0x168]; float v; };
struct o16C_float { char p[0x16C]; float v; };
struct o18_float { char p[0x18]; float v; };
struct o18_int { char p[0x18]; int v; };
struct o1C_float { char p[0x1C]; float v; };
struct o2_short { char p[0x2]; short v; };
struct o20_uint { char p[0x20]; unsigned int v; };
struct o24_uint { char p[0x24]; unsigned int v; };
struct o2C_float { char p[0x2C]; float v; };
struct o30_float { char p[0x30]; float v; };
struct o30_int { char p[0x30]; int v; };
struct o4_float { char p[0x4]; float v; };
struct o4_int { char p[0x4]; int v; };
struct o4_short { char p[0x4]; short v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o54_int { char p[0x54]; int v; };
struct o58_int { char p[0x58]; int v; };
struct o58_uint { char p[0x58]; unsigned int v; };
struct o60_int { char p[0x60]; int v; };
struct o64_int { char p[0x64]; int v; };
struct o6C_int { char p[0x6C]; int v; };
struct o74_int { char p[0x74]; int v; };
struct o78_int { char p[0x78]; int v; };
struct o8_float { char p[0x8]; float v; };
struct o8_int { char p[0x8]; int v; };
struct o80_int { char p[0x80]; int v; };
struct o80_short { char p[0x80]; short v; };
struct o80_uint { char p[0x80]; unsigned int v; };
struct o82_short { char p[0x82]; short v; };
struct o82_ushort { char p[0x82]; unsigned short v; };
struct o84_short { char p[0x84]; short v; };
struct o86_short { char p[0x86]; short v; };
struct o88_int { char p[0x88]; int v; };
struct o88_short { char p[0x88]; short v; };
struct o88_uint { char p[0x88]; unsigned int v; };
struct o8C_float { char p[0x8C]; float v; };
struct o94_float { char p[0x94]; float v; };
struct oA4_short { char p[0xA4]; short v; };
struct oA6_short { char p[0xA6]; short v; };
struct oA8_short { char p[0xA8]; short v; };
struct oAA_short { char p[0xAA]; short v; };
struct oAC_short { char p[0xAC]; short v; };
struct oAE_short { char p[0xAE]; short v; };
struct oB0_short { char p[0xB0]; short v; };
struct oC_float { char p[0xC]; float v; };
struct oC0_int { char p[0xC0]; int v; };
struct oC0_uint { char p[0xC0]; unsigned int v; };
struct oC4_float { char p[0xC4]; float v; };
struct oC8_float { char p[0xC8]; float v; };
struct oCC_float { char p[0xCC]; float v; };
struct oD0_float { char p[0xD0]; float v; };
struct oD4_int { char p[0xD4]; int v; };
struct oD4_uint { char p[0xD4]; unsigned int v; };
struct oD80_int { char p[0xD80]; int v; };
struct oE0_float { char p[0xE0]; float v; };
struct oE4_float { char p[0xE4]; float v; };
struct oE8_float { char p[0xE8]; float v; };
struct oF8_float { char p[0xF8]; float v; };
struct oFC_float { char p[0xFC]; float v; };
int CheckColliWallBox(int, int, int, float);
int GetNowLanguage(int);
int GetRotVec(int);
int PutMVObj(int);
int PutVM_Message(int, int, int, float, float);
int Sound_Request(int, int);
int abs(int);
int convergeRotLimit(int, int, float, float);
int courseStatusEntry(int, int);
int courseStatusGet(int, int, int, int);
extern int getNearLineIndex();
int getSteering(int, int);
int getYXZrot(int);
int memcmp(int, int, int);
int memmove(int, int, int);
int menuCursor(int, int, int);
int nlAddVector(int, int);
extern int nlArcTan2();
int nlCalcPoint(int, int);
int nlCalcVector(int, int);
int nlGetMatrix(int);
float nlInnerProduct(int, int);
float nlLength(int, int);
int nlObjPutMvClosedVolumeUseViewMatrix(int);
int nlObjPutUseViewMatrix(int);
int nlObjPutUseViewMatrixTrnsl(int, float);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlPushUnitMatrix(void);
int nlRand(void);
float nlRandom(void);
int nlRotateAX(int);
int nlRotateAY(int);
int nlRotateAZ(int);
int nlScale(float, float, float);
int nlSetScaleFactor(float);
int nlSetTranslate(int);
int nlSubVector3op(int, int, int);
int nlTranslate(float, float, float);
int nlTranslateV(int);
int nlUnitMatrix(void);
int nlUnitVector(int);
int putLevelCTFontAssist(int, int, int, int, int);
int windowEnterStep(int);
int windowOpenStep(int);
float cableControlExec(int a4, float f4, float f5);
float ExecColliObj(int a4, int a5, int a6, int a7);
int putTrainModel(int a4, int a5);
int cableCarDrive(int a4);
int putPlayerCarByView(int a4);
int windowNameConfirm(void);

int putTrainModel(int a4, int a5)
{
    int stk[10];
    register int t0;
    register float u99;
    register int t38;
    int t3;
    register int t40;
    register float t74;
    register float u90;
    register float u91;
    register float u87;
    register float u88;
    register int t34;
    register float u82;
    register int t2;
    register float u75;
    register float t86;
    register int t169;
    register float u76;
    register int t85;
    register float u116;
    register float u117;
    int t24;
    register int t1;
    register int t23;
    register int t32;

    *(unsigned int *)(((int)stk + 0)) = a5;
    t0 = (((struct o78_int *)(a4))->v);
    t169 = t0;
    if ((t0 != 19) || (t1 = *(int *)0xC2A9D60, t1 != 0)) {
        t2 = *(int *)0xC2A1B30;
        *(unsigned int *)(((int)stk + 4)) = t2;
        t3 = (((struct o64_int *)(t2))->v);
        t38 = 0;
        if ((t3 != 56) && (t3 != 65)) {
            t38 = 1;
        } else {
            if ((((((struct o80_int *)(a4))->v)) == 0x13B) && ((t23 = (((struct oD4_int *)(a4))->v), (int)t23 > (int)0xFA) && (t24 = (((struct oD4_int *)(a4))->v), (int)t24 < (int)0x190))) {
                t34 = 0xD4;
            } else {
                if ((((((struct o80_int *)(a4))->v)) != 0x13C) || ((t32 = (((struct oD4_int *)(a4))->v), (int)t32 <= (int)0x1C2) || (t34 = (((struct oD4_int *)(a4))->v), (int)t34 >= (int)0x258))) {
                    t38 = 1;
                }
            }
        }
        if (t38) {
            nlPushMatrix(0x0);
            t40 = *(int *)(((int)stk + 0));
            if ((*(int *)((((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x8) + (t40 << 2)) + 0x0))) != 0) {
                nlPushUnitMatrix();
                nlTranslate(((((struct o8C_float *)(a4))->v)), ((((struct o104_float *)(a4))->v)), ((((struct o94_float *)(a4))->v)));
                nlRotateAY((unsigned short)((((struct o10A_short *)(a4))->v)));
                nlRotateAX((unsigned short)((((struct o108_short *)(a4))->v)));
                nlRotateAZ((unsigned short)((((struct o10C_short *)(a4))->v)));
                nlObjPutMvClosedVolumeUseViewMatrix((*(int *)((((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x8) + (t40 << 2)) + 0x0))));
                nlPopMatrix(0x1);
            }
            nlTranslate(0.0f, (((((struct oF8_float *)(a4))->v)) + ((((struct oFC_float *)(a4))->v))), 0.0f);
            nlRotateAX((unsigned short)((((struct oAA_short *)(a4))->v)));
            nlRotateAZ((unsigned short)((((struct oAE_short *)(a4))->v)));
            nlObjPutUseViewMatrix((*(int *)(((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + (t40 << 2)) + 0x0))));
            if ((*(int *)((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x1C))) == 0) {
            } else {
                { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 0) + 0x1C)) = *(struct mv3 *)(((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x70) + 0x18)); }
                *(float *)(((int)stk + 28)) = 0.0f;
                nlCalcPoint((((int)stk + 0) + 0x1C), (((int)stk + 0) + 0x1C));
                nlSubVector3op((((int)stk + 0) + 0x10), 0xC179840, (((int)stk + 0) + 0x1C));
                nlUnitVector((((int)stk + 0) + 0x10));
                *(float *)(((int)stk + 32)) = 0.0f;
                *(float *)(((int)stk + 28)) = 0.0f;
                *(float *)(((int)stk + 36)) = 1.0f;
                nlCalcVector((((int)stk + 0) + 0x1C), (((int)stk + 0) + 0x1C));
                t74 = nlInnerProduct((((int)stk + 0) + 0x1C), (((int)stk + 0) + 0x10));
                if (t74 > 0.0f) {
                    u75 = (t74 * t74);
                    u76 = (u75 * (1.0f + 1.0f));
                    *(unsigned int *)(((int)stk + 0)) = (int)(u76 * 32768.0f);
                    u82 = (u75 * (1.0f + 1.0f));
                } else {
                    *(unsigned int *)(((int)stk + 0)) = 0x0;
                    u82 = 0.0f;
                }
                t85 = nlRand();
                u90 = 1.0f;
                u91 = u82;
                if ((t85 & 7) == 0) {
                    t86 = nlRandom();
                    u87 = 0.799999952f;
                    u87 = u87 + t86 * 0.199999988f;
                    u88 = 0.5f;
                    u88 = u88 + t86 * 0.5f;
                    u90 = u88;
                    u91 = (u82 * u87);
                }
                u99 = u91;
                if ((*(int *)((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x3C))) == 0) {
                    u99 = (u91 * 1.5f);
                }
                nlPushMatrix(0x0);
                nlTranslateV(((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x70) + 0x18));
                nlRotateAZ((*(int *)(((int)stk + 0))));
                nlScale(u99, u99, u99);
                if (u99 > 1.0f) {
                    nlSetScaleFactor(u99);
                }
                nlObjPutUseViewMatrixTrnsl((*(int *)((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x1C))), u90);
                nlPopMatrix(0x1);
                if ((*(int *)((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x3C))) != 0) {
                    nlPushMatrix(0x0);
                    u116 = (((struct o18_float *)((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x70)))->v);
                    u117 = (((struct o4_float *)(((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x70) + 0x18)))->v);
                    nlTranslate((-u116), u117, ((((struct o8_float *)(((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x70) + 0x18)))->v)));
                    nlRotateAZ((*(int *)(((int)stk + 0))));
                    nlScale(u99, u99, u99);
                    if (u99 > 1.0f) {
                        nlSetScaleFactor(u99);
                    }
                    nlObjPutUseViewMatrixTrnsl((*(int *)((((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x3C))), u90);
                    nlPopMatrix(0x1);
                }
            }
            if (((((struct o58_int *)(((short)((short)t0 * (short)0xA8) + 0xC0A2628)))->v)) != 0) {
                *(unsigned int *)(((int)stk + 0)) = (((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x70);
                nlPushMatrix(0x0);
                nlTranslateV((*(int *)(((int)stk + 0))));
                nlRotateAY(((((struct oC0_int *)(a4))->v)));
                nlObjPutUseViewMatrix(((((struct o58_int *)(((short)((short)t0 * (short)0xA8) + 0xC0A2628)))->v)));
                nlPopMatrix(0x1);
            }
            if (((((struct o60_int *)(((short)((short)t0 * (short)0xA8) + 0xC0A2628)))->v)) != 0) {
                *(unsigned int *)(((int)stk + 0)) = (((short)((short)t0 * (short)0xA8) + 0xC0A2628) + 0x7C);
                nlPushMatrix(0x0);
                nlTranslateV((*(int *)(((int)stk + 0))));
                nlRotateAY((unsigned short)((((struct oAC_short *)(a4))->v)));
                nlObjPutUseViewMatrix(((((struct o60_int *)(((short)((short)t0 * (short)0xA8) + 0xC0A2628)))->v)));
                nlPopMatrix(0x1);
            }
            return (nlPopMatrix(0x1));
        } else {
            return t34;
        }
    }
    return t169;
}

int putPlayerCarByView(int a4)
{
    register int t1;
    register int t0;
    register int t3;
    register int t4;
    register int t2;
    register float u0;
    register int t20;
    register int t5;
    register int t6;
    register int t7;
    register int t8;
    register int t9;
    register int t10;
    register int t11;
    register int t12;
    register int t13;
    register int t14;
    register int t15;
    register int t16;
    register int t17;
    register int t18;
    register int t19;
    register float u1;

    t20 = 0x0;
    if ((((((struct o8_int *)0xC179858)->v)) == 0) && ((t0 = (((struct o2_short *)0xC179858)->v), t1 = (((struct o86_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), (int)(unsigned short)(t0 - t1) > (int)0x6800) && ((t2 = (((struct o86_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), t3 = (((struct o2_short *)0xC179858)->v), (int)(unsigned short)(t3 - t2) < (int)0x9800) && (((t4 = (((struct o0_short *)0xC179858)->v), t5 = (((struct o84_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), (int)(unsigned short)(t4 - t5) < (int)0x380) || (t6 = (((struct o84_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), t7 = (((struct o0_short *)0xC179858)->v), (int)(unsigned short)(t7 - t6) > (int)0xD000)) && ((t8 = (((struct o4_short *)0xC179858)->v), t9 = (((struct o88_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), (int)(unsigned short)(t8 - t9) < (int)0x1800) || (t10 = (((struct o88_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), t11 = (((struct o4_short *)0xC179858)->v), (int)(unsigned short)(t11 - t10) > (int)0xE800)))))) {
        t20 = 0x1;
    }
    t0 = 0x0;
    if ((((((struct o8_int *)0xC179858)->v)) == 0) && ((t12 = (((struct o2_short *)0xC179858)->v), t13 = (((struct o86_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), (int)(unsigned short)(t12 - t13) > (int)0x6800) && ((t14 = (((struct o86_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), t15 = (((struct o2_short *)0xC179858)->v), (int)(unsigned short)(t15 - t14) < (int)0x9800) && ((t16 = (((struct o4_short *)0xC179858)->v), t17 = (((struct o88_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), (int)(unsigned short)(t16 - t17) < (int)0x2000) || (t18 = (((struct o88_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v), t19 = (((struct o4_short *)0xC179858)->v), (int)(unsigned short)(t19 - t18) > (int)0xE000))))) {
        t0 = 0x1;
    }
    nlPushMatrix(0x0);
    nlSetTranslate((((short)((short)a4 * (short)0x3BC) + 0xC1790CC) + 0x78));
    nlRotateAY((unsigned short)((((struct o86_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)));
    nlRotateAX((unsigned short)((((struct o84_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)));
    nlRotateAZ((unsigned short)((((struct o88_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)));
    nlPushMatrix(0x0);
    nlRotateAX((unsigned short)((((struct oAC_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)));
    nlRotateAZ((unsigned short)((((struct oB0_short *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)));
    nlTranslate(0.0f, -2.29999995f, 0.0f);
    nlGetMatrix((0xB4 + ((short)((short)a4 * (short)0x3BC) + 0xC1790CC)));
    if (t20 == 1) {
        t1 = (*(int *)((((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) + 0x34)));
    } else {
        t1 = (*(int *)((((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) + 0x10)));
    }
    nlObjPutUseViewMatrix(t1);
    if (((((struct o11C_float *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) == 0.0f) {
        t1 = (*(int *)((((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) + 0x14)));
    } else {
        t1 = (*(int *)((((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) + 0x18)));
    }
    nlObjPutUseViewMatrix(t1);
    if (((((struct o58_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) == 0) {
        t1 = (*(int *)((((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) + 0x20)));
    } else {
        t1 = (*(int *)((((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) + 0x1C)));
    }
    nlObjPutUseViewMatrix(t1);
    PutMVObj((*(int *)0xC179488));
    GetRotVec((((short)((short)a4 * (short)0x3BC) + 0xC1790CC) + 0x30));
    nlPopMatrix(0x1);
    t1 = (((struct o6C_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v);
    if (t0 == 1) {
        t0 = (((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v)) + 0x24);
    } else {
        t0 = ((((struct o74_int *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v));
    }
    t2 = t0;
    t0 = t1;
    t1 = 0x0;
    t3 = (0x1A0 + ((short)((short)a4 * (short)0x3BC) + 0xC1790CC));
    for (;;) {
        if ((int)t1 < (int)0x2) {
            u0 = (((struct o168_float *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v);
            t4 = (((((struct o82_short *)(t3))->v)) + (int)(u0 * 18.2041664f));
        } else {
            u0 = (((struct o16C_float *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v);
            t4 = (((((struct o82_short *)(t3))->v)) + (int)(u0 * 18.2041664f));
        }
        (((struct o82_ushort *)(t3))->v) = t4;
        nlPushMatrix(0x0);
        u0 = (((struct o12C_float *)(((short)((short)a4 * (short)0x3BC) + 0xC1790CC)))->v);
        u1 = (u0 - ((((struct o30_float *)(t3))->v)));
        nlTranslate((*(float *)((t0 + 0x0))), (u1 + -0.699999988f), ((((struct o8_float *)(t0))->v)));
        nlRotateAY((unsigned short)((((struct o80_short *)(t3))->v)));
        nlCalcPoint(((signed char)(((t1 << 1) + t1) << 2) + 0xC08A8A4), (t3 + 0x5C));
        nlRotateAX((unsigned short)((((struct o82_short *)(t3))->v)));
        t4 = *(int *)((t2 + 0x0));
        t2 = (t2 + 0x4);
        nlObjPutUseViewMatrix(t4);
        nlPopMatrix(0x1);
        t1 = (t1 + 0x1);
        t3 = (t3 + 0x84);
        t0 = (t0 + 0xC);
        if ((int)t1 >= (int)0x4) {
            break;
        }
    }
    return nlPopMatrix(0x1);
}
