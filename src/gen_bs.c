/* Straight-line functions with calls and guards (batch gen_bs): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_float { float v; };
struct o0_int { int v; };
struct o124_int { char p[0x124]; int v; };
struct o124_uint { char p[0x124]; unsigned int v; };
struct o128_int { char p[0x128]; int v; };
struct o128_uint { char p[0x128]; unsigned int v; };
struct o140_int { char p[0x140]; int v; };
struct o140_short { char p[0x140]; short v; };
struct o148_int { char p[0x148]; int v; };
struct o18_float { char p[0x18]; float v; };
struct o20_float { char p[0x20]; float v; };
struct o24_float { char p[0x24]; float v; };
struct o34_short { char p[0x34]; short v; };
struct o36_short { char p[0x36]; short v; };
struct o38_float { char p[0x38]; float v; };
struct o38_short { char p[0x38]; short v; };
struct o4_float { char p[0x4]; float v; };
struct o4_int { char p[0x4]; int v; };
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
int GetCollision2D(int, float);
int GetCollisionFirst(int, int, float);
int MultiRot4Vec(int);
int PcarEvInit(int);
int calcCheckExec(int, int);
int courseStatusEntry(int, int);
int extRand(void);
int getCoursePointMove(int, int, int);
int humanDraw(int, int, int, int);
int nlAddVector(int, int);
int nlCalcPoint(int, int);
int nlCalcVector(int, int);
float nlFloor(float);
int nlGetTranslate(int);
float nlInnerProduct(int, int);
float nlLength(int, int);
int nlObjPutUseViewMatrix(int);
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlPushUnitMatrix(void);
int nlQuickInvertMatrix(void);
int nlRotateAX(int);
int nlRotateAY(int);
int nlRotateAZ(int);
int nlScaleVector(int, int, float);
int nlSetEventNext(int, int, int);
int nlSubVector3op(int, int, int);
int nlTranslate(float, float, float);
int nlTranslateV(int);
int colliObjPairHit(int a4, int a5, int a6, int a7, int a8, int a9, float f4, float f5);
int Put_ProposalWalker(int a4);
int TrailerInit(int a4, int a5);
int psgPickExitSide(int a4);
int TrainInit(int a4, int a5);
float psgUpdatePartTracks(int a4, float f4);

int Put_ProposalWalker(int a4)
{
    int stk[2];
    register int t27;
    register int t28;
    register int t37;
    register int t38;
    register int t6;
    register int t10;
    register float t0;
    register int t26;
    register int t36;
    register int t50;

    t0 = nlLength(0xC179144, (a4 + 0x1C));
    if (t0 > 500.0f) {
        nlPushMatrix(0x0);
        nlTranslateV((a4 + 0x1C));
        nlRotateAY(((unsigned short)(*(short *)0xC17985A) + 0x8000));
        t6 = (((struct o40_int *)(a4))->v);
        nlObjPutUseViewMatrix((*(int *)((((((t6 << 2) + t6) + (*(int *)((a4 + 0x14)))) << 2) + 0xC131C28))));
        return nlPopMatrix(0x1);
    }
    t10 = GetCollision2D((a4 + 0x1C), ((((struct o0_float *)0xC05FD14)->v)));
    if ((*(int *)((t10 + 0x1C))) != -1) {
        CalcShadow4Normal((a4 + 0x44), (t10 + 0xC), 0x0, 0x0, *(int *)((int)stk + 0));
    }
    nlPushMatrix(0x0);
    nlTranslateV((a4 + 0x1C));
    nlRotateAY((unsigned short)((((struct o36_short *)(a4))->v)));
    nlRotateAX((unsigned short)((((struct o34_short *)(a4))->v)));
    nlRotateAZ((unsigned short)((((struct o38_short *)(a4))->v)));
    nlTranslate(0.0f, 0.0f, ((((struct o20_float *)0xC05FD14)->v)));
    if ((*(int *)((a4 + 0x18))) == 1) {
        t26 = *(int *)((a4 + 0x3C));
        t27 = (((struct o40_int *)(a4))->v);
        *(unsigned int *)(((int)stk + 4)) = t27;
        t28 = *(int *)((a4 + 0x14));
        *(unsigned int *)(((int)stk + 0)) = t28;
        FcvPlay((*(int *)(((((*(int *)((a4 + 0x18))) - 1) << 2) + (*(int *)(((t28 << 2) + (*(int *)((0xC131BA4 + ((*(int *)(((int)stk + 4))) << 2)))))))))), (*(int *)((0xC131BFC + ((((t27 << 2) + t27) + t28) << 2)))), (float)t26);
    } else {
        t36 = *(int *)((a4 + 0x3C));
        t37 = (((struct o40_int *)(a4))->v);
        *(unsigned int *)(((int)stk + 0)) = t37;
        t38 = *(int *)((a4 + 0x14));
        *(unsigned int *)(((int)stk + 4)) = t38;
        humanDraw((*(int *)(((((*(int *)((a4 + 0x18))) - 1) << 2) + (*(int *)(((t38 << 2) + (*(int *)((0xC131BA4 + ((*(int *)(((int)stk + 0))) << 2)))))))))), (*(int *)((0xC131BFC + ((((t37 << 2) + t37) + t38) << 2)))), t36, 0x0);
    }
    CalcShadow2Matrix((a4 + 0x44));
    nlObjPutUseViewMatrix(0xC5AA038);
    t50 = nlPopMatrix(0x1);
    *(unsigned int *)((a4 + 0x3C)) = ((*(int *)((a4 + 0x3C))) + 0x1);
    return t50;
}
