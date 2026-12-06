/* Straight-line functions with calls and guards (batch gen_agi): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

float nlFloor(float);
struct o124_int { char p[0x124]; int v; };
struct o124_uint { char p[0x124]; unsigned int v; };
struct o128_int { char p[0x128]; int v; };
struct o128_uint { char p[0x128]; unsigned int v; };
struct o148_int { char p[0x148]; int v; };
struct o38_float { char p[0x38]; float v; };
struct o4_float { char p[0x4]; float v; };


struct o0_float { float v; };
struct o0_int { int v; };
struct o140_int { char p[0x140]; int v; };
struct o140_short { char p[0x140]; short v; };
struct o18_float { char p[0x18]; float v; };
struct o20_float { char p[0x20]; float v; };
struct o24_float { char p[0x24]; float v; };
struct o34_short { char p[0x34]; short v; };
struct o36_short { char p[0x36]; short v; };
struct o38_short { char p[0x38]; short v; };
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

float psgUpdatePartTracks(int a4, float f4)
{
    register float u34;
    register float u0;
    register int t2;
    register int t4;
    register float u6;
    register float t39;
    register float u41;
    register int t53;
    register int t60;
    register float u23;
    register float u12;

    u0 = (((struct o38_float *)(a4))->v);
    t2 = (int)(((unsigned int)((((struct o148_int *)(a4))->v)) >> 9) & 0x3);
    if (t2 != 0) {
        if (t2 != 1) {
            if (t2 != 2) {
            } else {
                t4 = *(int *)(((*(int *)((a4 + 0x34))) + 0x0));
                u6 = (float)t4;
                if (0.0f > (float)t4) {
                    u6 = ((float)t4 + 4.2949673e+09f);
                }
                u12 = u6;
            }
            u23 = u12;
        } else {
            u23 = (float)(unsigned short)(*(short *)(((*(int *)((a4 + 0x34))) + 0x0)));
        }
        u34 = u23;
    } else {
        u34 = (float)(*(int *)(((*(int *)((a4 + 0x34))) + 0x0)));
    }
    t39 = nlFloor((u0 / u34));
    u41 = (t39 * u34);
    if ((u0 - u41) > ((((struct o4_float *)(((((struct o124_int *)(a4))->v))))->v))) {
        (((struct o124_uint *)(a4))->v) = (((((struct o124_int *)(a4))->v)) + 0x8);
    }
    if ((u0 - u41) > ((((struct o4_float *)(((((struct o128_int *)(a4))->v))))->v))) {
        (((struct o128_uint *)(a4))->v) = (((((struct o128_int *)(a4))->v)) + 0x8);
    }
    t53 = *(int *)((a4 + 0x0));
    *(unsigned int *)(((*(int *)((0xC1331B0 + (t53 << 2)))) + 0x8)) = (*(int *)((((*(int *)((0xC1337CC + (t53 << 2)))) + (((*(int *)((((((struct o124_int *)(a4))->v)) + 0x0))) << 1) << 2)) + 0x0)));
    t60 = *(int *)((a4 + 0x0));
    *(unsigned int *)(((*(int *)(((0xC1331B0 + (t60 << 2)) + 0x0))) + 0x14)) = (*(int *)((((*(int *)((0xC1337CC + (t60 << 2)))) + (((*(int *)((((((struct o128_int *)(a4))->v)) + 0x0))) << 1) << 2)) + 0x4)));
    return (t39 * u34);
}
