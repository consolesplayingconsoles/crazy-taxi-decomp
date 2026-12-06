/* Straight-line functions with calls and guards (batch gen_gm): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int GetNowLanguage(int);
int PutVM_Message(int, int, int, float, float);
int memcmp(int, int, int);
int memmove(int, int, int);
int menuCursor(int, int, int);
int putLevelCTFontAssist(int, int, int, int, int);
int windowEnterStep(int);
int windowOpenStep(int);
struct o0_short { short v; };
struct o18_int { char p[0x18]; int v; };
struct o30_int { char p[0x30]; int v; };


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
struct o1C_float { char p[0x1C]; float v; };
struct o2_short { char p[0x2]; short v; };
struct o20_uint { char p[0x20]; unsigned int v; };
struct o24_uint { char p[0x24]; unsigned int v; };
struct o2C_float { char p[0x2C]; float v; };
struct o30_float { char p[0x30]; float v; };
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
int GetRotVec(int);
int PutMVObj(int);
int Sound_Request(int, int);
int abs(int);
int convergeRotLimit(int, int, float, float);
int courseStatusEntry(int, int);
int courseStatusGet(int, int, int, int);
extern int getNearLineIndex();
int getSteering(int, int);
int getYXZrot(int);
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
float cableControlExec(int a4, float f4, float f5);
float ExecColliObj(int a4, int a5, int a6, int a7);
int putTrainModel(int a4, int a5);
int cableCarDrive(int a4);
int putPlayerCarByView(int a4);
int windowNameConfirm(void);

int windowNameConfirm(void)
{
    int stk[10];
    register int t39;
    register int t42;
    register int t48;
    register int t37;
    register int t38;
    register int t41;
    register int t46;
    register int t47;
    register int t12;
    register int t18;
    register int t28;
    register int t33;
    register int t44;
    register int t45;
    register int t58;
    register int t59;
    register float u61;
    register int t0;
    register int t6;
    register int t13;
    register int t19;
    register int t29;
    register int t34;
    register int t36;

    t0 = windowOpenStep(0xA);
    if (t0 == 1) {
        memmove(0xC2A124C, ((short)((short)((((struct o0_short *)0xC2A11C4)->v)) * (short)0x788) + 0xC28A4F8), 0x4);
    }
    menuCursor(0x1, 0x2, 0x0);
    t6 = memcmp(0xC2A124C, 0xC0A2044, 0x4);
    if (t6 == 0) {
        if ((int)((((struct o18_int *)0xC2A11C4)->v)) > (int)0x1) {
            *(int *)((int)stk + 4) = 0x0;
            t12 = (*(int *)((((((((struct o30_int *)0xC2A11C4)->v)) << 2) + 0xC2A11F8) + 0x0)));
            *(int *)((int)stk + 0) = t12;
            t13 = GetNowLanguage(0x0);
            putLevelCTFontAssist(0x2024, (0xC09E1B4 + (short)((short)t13 * (short)0x58)), 0x2, t12, 0x0);
            PutVM_Message(0x20, 0x15, 0xC2A1248, 197.0f, 208.0f);
        } else {
            *(int *)((int)stk + 4) = 0x0;
            t18 = (*(int *)((((((((struct o30_int *)0xC2A11C4)->v)) << 2) + 0xC2A11F8) + 0x0)));
            *(int *)((int)stk + 0) = t18;
            t19 = GetNowLanguage(0x0);
            putLevelCTFontAssist(0x2024, (0xC09E1B4 + (short)((short)t19 * (short)0x58)), 0x2, t18, 0x0);
            PutVM_Message(0x20, 0x22, 0xC2A1248, 197.0f, 208.0f);
        }
    } else {
        if ((int)((((struct o18_int *)0xC2A11C4)->v)) <= (int)0x1) {
            *(int *)((int)stk + 4) = 0x0;
            t28 = (*(int *)((((((((struct o30_int *)0xC2A11C4)->v)) << 2) + 0xC2A11F8) + 0x0)));
            *(int *)((int)stk + 0) = t28;
            t29 = GetNowLanguage(0x0);
            putLevelCTFontAssist(0x2024, (0xC09E1B4 + (short)((short)t29 * (short)0x58)), 0x2, t28, 0x0);
            t58 = 0x22;
            t59 = 0xC2A1248;
            u61 = 197.0f;
        } else {
            *(int *)((int)stk + 4) = 0x0;
            t33 = (*(int *)((((((((struct o30_int *)0xC2A11C4)->v)) << 2) + 0xC2A11F8) + 0x0)));
            *(int *)((int)stk + 0) = t33;
            t34 = GetNowLanguage(0x0);
            putLevelCTFontAssist(0x2024, (0xC09E1B4 + (short)((short)t34 * (short)0x58)), 0x2, t33, 0x0);
            t37 = 0x0;
            t38 = 0xC2A124C;
            t39 = ((int)stk + 8);
            for (;;) {
                if ((int)t37 >= (int)0x3) {
                    break;
                }
                t36 = (*(signed char *)((t38 + 0x0)));
                t38 = (t38 + 0x1);
                t37 = (t37 + 0x1);
                *(unsigned char *)((t39 + 0x0)) = t36;
                t39 = (t39 + 0x1);
            }
            t41 = 0x0;
            t42 = t39;
            for (;;) {
                t44 = *(int *)((0xC0EF7A8 + ((GetNowLanguage(0x0)) << 2)));
                if ((int)t41 >= (int)t44) {
                    break;
                }
                *(unsigned char *)((t42 + 0x0)) = 0x20;
                t41 = (t41 + 0x1);
                t42 = (t42 + 0x1);
            }
            t45 = t44;
            t46 = 0x0;
            t47 = 0xC2A1248;
            t48 = t42;
            for (;;) {
                if ((int)t46 >= (int)0x3) {
                    break;
                }
                t45 = (*(signed char *)((t47 + 0x0)));
                t47 = (t47 + 0x1);
                t46 = (t46 + 0x1);
                *(unsigned char *)((t48 + 0x0)) = t45;
                t48 = (t48 + 0x1);
            }
            *(unsigned char *)((t48 + 0x0)) = 0x0;
            t58 = 0x1C;
            t59 = ((int)stk + 8);
            u61 = (*(float *)0xC03F2B4);
        }
        PutVM_Message(0x20, t58, t59, u61, 208.0f);
    }
    return (windowEnterStep(0x14));
}
