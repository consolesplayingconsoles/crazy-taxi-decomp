/* Straight-line functions with calls and guards (batch gen_lb): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int Sound_Request(int, int);
int courseStatusGet(int, int, int, int);
extern int getNearLineIndex();
int getSteering(int, int);
struct o2C_float { char p[0x2C]; float v; };
struct o4_float { char p[0x4]; float v; };
struct o8_float { char p[0x8]; float v; };
struct o80_int { char p[0x80]; int v; };
struct o80_uint { char p[0x80]; unsigned int v; };
struct o88_int { char p[0x88]; int v; };
struct o88_uint { char p[0x88]; unsigned int v; };
struct oC0_int { char p[0xC0]; int v; };
struct oC0_uint { char p[0xC0]; unsigned int v; };
struct oC4_float { char p[0xC4]; float v; };
struct oC8_float { char p[0xC8]; float v; };
struct oCC_float { char p[0xCC]; float v; };
struct oD0_float { char p[0xD0]; float v; };
struct oD4_int { char p[0xD4]; int v; };
struct oD4_uint { char p[0xD4]; unsigned int v; };
struct oE0_float { char p[0xE0]; float v; };
struct oE4_float { char p[0xE4]; float v; };
struct oE8_float { char p[0xE8]; float v; };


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
struct o30_float { char p[0x30]; float v; };
struct o30_int { char p[0x30]; int v; };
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
struct o8_int { char p[0x8]; int v; };
struct o80_short { char p[0x80]; short v; };
struct o82_short { char p[0x82]; short v; };
struct o82_ushort { char p[0x82]; unsigned short v; };
struct o84_short { char p[0x84]; short v; };
struct o86_short { char p[0x86]; short v; };
struct o88_short { char p[0x88]; short v; };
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
struct oD80_int { char p[0xD80]; int v; };
struct oF8_float { char p[0xF8]; float v; };
struct oFC_float { char p[0xFC]; float v; };
int CheckColliWallBox(int, int, int, float);
int GetNowLanguage(int);
int GetRotVec(int);
int PutMVObj(int);
int PutVM_Message(int, int, int, float, float);
int abs(int);
int convergeRotLimit(int, int, float, float);
int courseStatusEntry(int, int);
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

int cableCarDrive(int a4)
{
    int stk[5];
    register float u113;
    register int t7;
    register float u114;
    register int t0;
    register int t4;
    register int t35;
    register int t5;
    register float u13;
    register float u18;
    register float u23;
    register int t178;
    register int t1;
    register int t27;
    register int t31;
    register int t36;
    register int t39;
    register int t42;
    register int t98;
    register float u103;
    register float u111;
    int t58;
    register float u109;
    register float u107;
    int t104;
    register float u105;
    register float u119;
    register float u121;
    register int t136;
    register int t161;
    register float u12;
    register float u17;
    register float u22;
    register int t40;
    register float u120;
    register float u159;
    register float u188;
    register float u175;
    register int t6;
    int t28;
    int t29;
    register int t41;

    t0 = (((struct o80_int *)(a4))->v);
    t1 = *(int *)0xC2A6690;
    t4 = *(int *)((((((t0 << 1) + t0) << 2) + t1) + 0x0));
    t5 = *(int *)(((*(int *)((((((t0 << 1) + t0) << 2) + t1) + 0x4))) + 0x0));
    *(int *)((int)stk + 0) = (0x8C + a4);
    t6 = ((int (*)(int, int, int, int, int))(getNearLineIndex))(0x1, t4, t5, (0xD4 + a4), (0x8C + a4));
    t7 = (((struct oD4_int *)(a4))->v);
    u12 = ((*(float *)(((((((t7 + 0x2) << 1) + (t7 + 0x2)) << 2) + t4) + 0x0))) - ((((struct oE0_float *)(a4))->v)));
    u13 = ((((struct oE0_float *)(a4))->v));
    u13 = u13 + 0.199999988f * u12;
    (((struct oE0_float *)(a4))->v) = u13;
    u17 = (((((struct o4_float *)((((((t7 + 0x2) << 1) + (t7 + 0x2)) << 2) + t4)))->v)) - ((((struct oE4_float *)(a4))->v)));
    u18 = ((((struct oE4_float *)(a4))->v));
    u18 = u18 + 0.199999988f * u17;
    (((struct oE4_float *)(a4))->v) = u18;
    u22 = (((((struct o8_float *)((((((t7 + 0x2) << 1) + (t7 + 0x2)) << 2) + t4)))->v)) - ((((struct oE8_float *)(a4))->v)));
    u23 = ((((struct oE8_float *)(a4))->v));
    u23 = u23 + 0.199999988f * u22;
    (((struct oE8_float *)(a4))->v) = u23;
    (((struct o88_uint *)(a4))->v) = 0x0;
    if ((int)((((struct oD4_int *)(a4))->v)) >= (int)(t5 - 3)) {
        (((struct o88_uint *)(a4))->v) = 0x4;
        t27 = (((struct o80_int *)(a4))->v);
        if (((t27 == 0x120) && (t28 = *(int *)0xC2A4E44, (t28 & 0xF0) == 96)) || ((t27 == 0x121) && (t29 = *(int *)0xC2A4E44, (t29 & 0xF) == 6))) {
            t31 = (((struct o80_int *)(a4))->v);
            (((struct o80_uint *)(a4))->v) = (unsigned short)(*(short *)(((*(int *)((((((t31 << 1) + t31) << 2) + (*(int *)0xC2A6690)) + 0x8))) + 0x4)));
            (((struct oD4_uint *)(a4))->v) = 0x0;
            t35 = (((struct o80_int *)(a4))->v);
            t36 = *(int *)0xC2A6690;
            t39 = *(int *)((((((t35 << 1) + t35) << 2) + t36) + 0x0));
            t40 = *(int *)(((*(int *)((((((t35 << 1) + t35) << 2) + t36) + 0x4))) + 0x0));
            *(int *)((int)stk + 0) = (0x8C + a4);
            t41 = ((int (*)(int, int, int, int, int, float))(getNearLineIndex))(0x1, t39, t40, (0xD4 + a4), (0x8C + a4), 0.199999988f);
            t42 = (((struct oD4_int *)(a4))->v);
            { struct mv3 { int w[3]; }; *(struct mv3 *)((0xE0 + a4)) = *(struct mv3 *)((((((t42 << 1) + t42) << 2) + t39) + 0x18)); }
        }
    } else {
        if ((int)((((struct oD4_int *)(a4))->v)) > (int)(t5 - 8)) {
            (((struct o88_uint *)(a4))->v) = 0x2;
        } else {
            if (((*(int *)((a4 + 0x38))) & 0x5FFF) != 0) {
                (((struct o88_uint *)(a4))->v) = 0x5;
            } else {
                t58 = courseStatusGet(((((struct o80_int *)(a4))->v)), ((((struct oD4_int *)(a4))->v)), 0x0, 0xA);
                if ((0x1F & (t58 >> 1)) != 0) {
                    (((struct o88_uint *)(a4))->v) = 0x4;
                } else {
                    if ((t58 >> 1) != 0) {
                        (((struct o88_uint *)(a4))->v) = 0x3;
                    }
                }
            }
        }
    }
    (((struct oC0_uint *)(a4))->v) = (((((struct oC0_int *)(a4))->v)) + (getSteering(a4, ((int)stk + 4))));
    t98 = (((struct o80_int *)(a4))->v);
    u103 = *(float *)((0xC0C3F04 + (((*(int *)(((*(int *)((((((t98 << 1) + t98) << 2) + (*(int *)0xC2A6690)) + 0x8))) + 0x0))) & 0xF) << 2)));
    t104 = (((struct o88_int *)(a4))->v);
    u113 = u103;
    if (t104 != 0) {
        u111 = 0.462963015f;
        if (t104 != 1) {
            u109 = 0.324074119f;
            if (t104 != 2) {
                u107 = 0.13888891f;
                if (t104 != 3) {
                    u105 = 0.0f;
                    if ((t104 != 4) && (t104 != 5)) {
                        u105 = u103;
                    }
                    u107 = u105;
                }
                u109 = u107;
            }
            u111 = u109;
        }
        u113 = u111;
    }
    (((struct oC8_float *)(a4))->v) = 0.0f;
    u114 = (((struct oCC_float *)(a4))->v);
    if (u113 == 0.0f) {
        (((struct oC4_float *)(a4))->v) = 0.0f;
        (((struct oC8_float *)(a4))->v) = ((((struct oD0_float *)(a4))->v));
    } else {
        if (!(((((struct oCC_float *)(a4))->v)) > u113)) {
            if ((((((struct oD0_float *)(a4))->v)) * (1.0f + 1.0f)) > ((((struct oC4_float *)(a4))->v))) {
                u119 = (((struct oD0_float *)(a4))->v);
                u120 = (((struct oC4_float *)(a4))->v);
                u121 = 0.000999999931f;
                if (0.000999999931f > (u119 * 0.0299999993f)) {
                    u121 = (u119 * 0.0299999993f);
                }
                (((struct oC4_float *)(a4))->v) = (u120 + u121);
            }
        } else {
            t136 = 0;
            if (0.231481507f > _builtin_fabsf((u113 - u114))) {
                (((struct oC4_float *)(a4))->v) = (((((struct oC4_float *)(a4))->v)) * 0.5f);
                t136 = (1);
            } else {
                (((struct oC4_float *)(a4))->v) = 0.0f;
                if (_builtin_fabsf((u113 - u114)) > 0.462963015f) {
                    (((struct oC8_float *)(a4))->v) = (((((struct oD0_float *)(a4))->v)) * 0.5f);
                }
                t136 = ((_builtin_fabsf((u113 - u114)) > 0.462963015f));
            }
        }
        if (((((struct oC4_float *)(a4))->v)) > (((((struct oD0_float *)(a4))->v)) * (1.0f + 1.0f))) {
            (((struct oC4_float *)(a4))->v) = ((((struct oD0_float *)(a4))->v));
        }
    }
    u159 = (((struct o2C_float *)(a4))->v);
    t178 = 0x2C;
    u188 = _builtin_fabsf((u113 - u114));
    if (800.0f > u159) {
        t161 = *(int *)0xC1EE330;
        t178 = t161;
        if ((t161 & 127) == 0) {
            t178 = (Sound_Request((*(int *)(((((int)((*(int *)0xC1EE330) & 0x180) >> 7) << 2) + 0xC0A37A8))), 0x2));
        } else {
            u175 = _builtin_fabsf((u113 - u114));
        }
        u188 = u175;
    }
    return t178;
}
