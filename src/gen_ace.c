/* Straight-line functions with calls and guards (batch gen_ace): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int PcarEvInit(int);
int calcCheckExec(int, int);
int courseStatusEntry(int, int);
int getCoursePointMove(int, int, int);
int nlSetEventNext(int, int, int);
struct o4_float { char p[0x4]; float v; };
struct o74_uint { char p[0x74]; unsigned int v; };
struct o78_int { char p[0x78]; int v; };
struct o78_uint { char p[0x78]; unsigned int v; };
struct o80_int { char p[0x80]; int v; };
struct o80_uint { char p[0x80]; unsigned int v; };
struct o84_int { char p[0x84]; int v; };
struct o90_float { char p[0x90]; float v; };
struct oA4_uchar { char p[0xA4]; unsigned char v; };
struct oD4_int { char p[0xD4]; int v; };
struct oD4_uint { char p[0xD4]; unsigned int v; };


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
struct o4_int { char p[0x4]; int v; };
struct o40_int { char p[0x40]; int v; };
struct o6C_float { char p[0x6C]; float v; };
struct o70_float { char p[0x70]; float v; };
struct o74_float { char p[0x74]; float v; };
struct oA6_short { char p[0xA6]; short v; };
int CalcShadow2Matrix(int);
int CalcShadow4Normal(int, int, int, int, int);
int FcvPlay(int, int, float);
int GetCollision2D(int, float);
int GetCollisionFirst(int, int, float);
int MultiRot4Vec(int);
int extRand(void);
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
int nlSubVector3op(int, int, int);
int nlTranslate(float, float, float);
int nlTranslateV(int);
int colliObjPairHit(int a4, int a5, int a6, int a7, int a8, int a9, float f4, float f5);
int Put_ProposalWalker(int a4);
int TrailerInit(int a4, int a5);
int psgPickExitSide(int a4);
int TrainInit(int a4, int a5);
float psgUpdatePartTracks(int a4, float f4);

int TrainInit(int a4, int a5)
{
    register int t0;
    register int t1;
    register int t2;

    t0 = nlSetEventNext(0x12C, 0xC0490E0, a4);
    if (t0 == 0) {
        return t0;
    }
    t1 = *(int *)0xC2A1B1C;
    *(unsigned int *)0xC2A1B1C = (t1 + 0x1);
    (((struct o74_uint *)(t0))->v) = ((t1 + 0x1) - 1);
    *(unsigned int *)0xC2A44A8 = ((*(int *)0xC2A44A8) + 0x1);
    if (a5 == 5) {
        (((struct o78_uint *)(t0))->v) = (((((struct o78_int *)(a4))->v)) + 0x2);
    } else {
        (((struct o78_uint *)(t0))->v) = (((((struct o78_int *)(a4))->v)) + 0x1);
    }
    (((struct o80_uint *)(t0))->v) = ((((struct o80_int *)(a4))->v));
    (((struct oD4_uint *)(t0))->v) = (((((struct oD4_int *)(a4))->v)) - ((a5 << 1) + (a5 << 2)));
    getCoursePointMove((0x80 + t0), (0xD4 + t0), 0x0);
    t1 = (((struct o80_int *)(t0))->v);
    t2 = (((struct oD4_int *)(t0))->v);
    { struct mv3 { int w[3]; }; *(struct mv3 *)((0x8C + t0)) = *(struct mv3 *)(((((t2 << 1) + t2) << 2) + (*(int *)((((((t1 << 1) + t1) << 2) + (*(int *)0xC2A6690)) + 0x0))))); }
    PcarEvInit(t0);
    t1 = (((struct o80_int *)(t0))->v);
    t2 = (((struct oD4_int *)(t0))->v);
    (((struct o90_float *)(t0))->v) = (((((struct o4_float *)(((*(int *)((((((t1 << 1) + t1) << 2) + (*(int *)0xC2A6690)) + 0x0))) + (((t2 << 1) + t2) << 2))))->v)) + 1.0f);
    { struct mv3 { int w[3]; }; *(struct mv3 *)((0x98 + t0)) = *(struct mv3 *)((0x98 + a4)); }
    (((struct oA4_uchar *)(t0))->v) = (*(signed char *)(((0xA4 + a4) + 0x0)));
    *(unsigned char *)(((0xA4 + t0) + 0x1)) = (*(signed char *)(((0xA4 + a4) + 0x1)));
    *(unsigned char *)(((0xA4 + t0) + 0x2)) = (*(signed char *)(((0xA4 + a4) + 0x2)));
    *(unsigned char *)(((0xA4 + t0) + 0x3)) = (*(signed char *)(((0xA4 + a4) + 0x3)));
    *(unsigned char *)(((0xA4 + t0) + 0x4)) = (*(signed char *)(((0xA4 + a4) + 0x4)));
    *(unsigned char *)(((0xA4 + t0) + 0x5)) = (*(signed char *)(((0xA4 + a4) + 0x5)));
    courseStatusEntry(((((struct o80_int *)(t0))->v)), ((((struct oD4_int *)(t0))->v)));
    courseStatusEntry(((((struct o80_int *)(t0))->v)), (((((struct oD4_int *)(t0))->v)) + 0x1));
    return calcCheckExec(t0, ((((struct o84_int *)(t0))->v)));
}
