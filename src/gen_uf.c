/* Straight-line functions with calls and guards (batch gen_uf): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int GetCollision2D(int, float);
int GetCollisionFirst(int, int, float);
int nlCalcPoint(int, int);
float nlInnerProduct(int, int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlScaleVector(int, int, float);
int nlSubVector3op(int, int, int);
struct o140_int { char p[0x140]; int v; };
struct o140_short { char p[0x140]; short v; };
struct o0_int { int v; };
struct o4_int { char p[0x4]; int v; };
struct o0_float { float v; };
struct o124_int { char p[0x124]; int v; };
struct o124_uint { char p[0x124]; unsigned int v; };
struct o128_int { char p[0x128]; int v; };
struct o128_uint { char p[0x128]; unsigned int v; };
struct o148_int { char p[0x148]; int v; };
struct o18_float { char p[0x18]; float v; };
struct o20_float { char p[0x20]; float v; };
struct o24_float { char p[0x24]; float v; };
struct o34_short { char p[0x34]; short v; };
struct o36_short { char p[0x36]; short v; };
struct o38_float { char p[0x38]; float v; };
struct o38_short { char p[0x38]; short v; };
struct o4_float { char p[0x4]; float v; };
struct o40_int { char p[0x40]; int v; };
struct o6C_float { char p[0x6C]; float v; };
struct o70_float { char p[0x70]; float v; };
struct o74_float { char p[0x74]; float v; };
struct o74_uint { char p[0x74]; unsigned int v; };
struct o78_int { char p[0x78]; int v; };
struct o78_uint { char p[0x78]; unsigned int v; };
struct o80_int { char p[0x80]; int v; };
struct o80_uint { char p[0x80]; unsigned int v; };
struct o84_int { char p[0x84]; int v; };
struct o90_float { char p[0x90]; float v; };
struct oA4_uchar { char p[0xA4]; unsigned char v; };
struct oA6_short { char p[0xA6]; short v; };
struct oD4_int { char p[0xD4]; int v; };
struct oD4_uint { char p[0xD4]; unsigned int v; };
int CalcShadow2Matrix(int);
int CalcShadow4Normal(int, int, int, int, int);
int FcvPlay(int, int, float);
int MultiRot4Vec(int);
int PcarEvInit(int);
int calcCheckExec(int, int);
int courseStatusEntry(int, int);
int extRand(void);
int getCoursePointMove(int, int, int);
int humanDraw(int, int, int, int);
int nlAddVector(int, int);
int nlCalcVector(int, int);
float nlFloor(float);
int nlGetTranslate(int);
float nlLength(int, int);
int nlObjPutUseViewMatrix(int);
int nlPushUnitMatrix(void);
int nlQuickInvertMatrix(void);
int nlRotateAX(int);
int nlRotateAY(int);
int nlRotateAZ(int);
int nlSetEventNext(int, int, int);
int nlTranslate(float, float, float);
int nlTranslateV(int);
int colliObjPairHit(int a4, int a5, int a6, int a7, int a8, int a9, float f4, float f5);
int Put_ProposalWalker(int a4);
int TrailerInit(int a4, int a5);
int psgPickExitSide(int a4);
int TrainInit(int a4, int a5);
float psgUpdatePartTracks(int a4, float f4);



int psgPickExitSide(int a4)
{
    int t4;
    int t12;
    int t15;
    int t41;
    int stk[15];

    *(unsigned int *)(((int)stk + 4)) = a4;
    { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 4) + 0x20)) = *(struct mv3 *)(0xC0D6064); }
    { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 4) + 0x14)) = *(struct mv3 *)(0xC0D6070); }
    nlPushMatrix(0xC179180);
    nlCalcPoint((((int)stk + 4) + 0x20), (((int)stk + 4) + 0x20));
    nlCalcPoint((((int)stk + 4) + 0x14), (((int)stk + 4) + 0x14));
    *(unsigned int *)(((int)stk + 8)) = 0xC2AD204;
    t4 = (((struct o140_short *)((*(int *)(((int)stk + 4)))))->v);
    nlSubVector3op((((int)stk + 4) + 0x8), ((short)(((t4 << 1) + t4) << 2) + 0xC13EEE8), 0xC2AD204);
    t12 = (((struct o140_int *)((*(int *)(((int)stk + 4)))))->v);
    nlSubVector3op((((int)stk + 4) + 0x8), ((*(int *)(((((((struct o4_int *)0xC1EE210)->v)) << 2) + (*(int *)((0xC13F3B0 + (((((struct o0_int *)0xC1EE210)->v)) << 2))))))) + (((t12 << 1) + t12) << 2)), (*(int *)(((int)stk + 8))));
    t15 = 0x0;
    if (!(0.0f > (nlInnerProduct((((int)stk + 4) + 0x8), 0xC2AD1E0)))) {
        t15 = 0x1;
    }
    if (t15 == 1) {
        t41 = (((t15 == 0)) ? 1 : 0);
        if ((*(int *)(((GetCollision2D((((int)stk + 4) + 0x20), 0.0f)) + 0x1C))) != -1) {
            nlScaleVector((((int)stk + 4) + 0x8), 0xC2AD1E0, 20.0f);
            t41 = t15;
            if ((*(int *)(((GetCollisionFirst((((int)stk + 4) + 0x20), (((int)stk + 4) + 0x8), 0.0f)) + 0x1C))) != -1) {
                t41 = (((t15 == 0)) ? 1 : 0);
            }
        }
    } else {
        t41 = (((t15 == 0)) ? 1 : 0);
        if ((*(int *)(((GetCollision2D((((int)stk + 4) + 0x14), 0.0f)) + 0x1C))) != -1) {
            nlScaleVector((((int)stk + 4) + 0x8), 0xC2AD1E0, (-2e+01f));
            t41 = t15;
            if ((*(int *)(((GetCollisionFirst((((int)stk + 4) + 0x14), (((int)stk + 4) + 0x8), 0.0f)) + 0x1C))) != -1) {
                t41 = (((t15 == 0)) ? 1 : 0);
            }
        }
    }
    nlPopMatrix(0x1);
    return t41;
}
