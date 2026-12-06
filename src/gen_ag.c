/* Straight-line functions with calls and guards (batch gen_ag): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_float { float v; };
struct o10_float { char p[0x10]; float v; };
struct o14_float { char p[0x14]; float v; };
struct o18_float { char p[0x18]; float v; };
struct o1C_float { char p[0x1C]; float v; };
struct o20_float { char p[0x20]; float v; };
struct o24_float { char p[0x24]; float v; };
struct o4_float { char p[0x4]; float v; };
struct o8_float { char p[0x8]; float v; };
struct oC_float { char p[0xC]; float v; };
int GetCollision2D(int, float);
int ResetFadeColor(void);
int nlAddVector(int, int);
float nlLength(int, int);
int nlObjPutSetFadeColor(float, float, float);
int nlScaleUnitVector(int, int, float);
extern int nlSprPut();
int nlSubVector(int, int);
float getNearCoursePoint(int a4, int a5, int a6, int a7, float f4);
int menuPutSprites(int a4, int a5, int a6, int a7, float f4, float f5, float f6);
void getReplayPassenger(int a4, int a5, int a6, int a7, int a8);

void getReplayPassenger(int a4, int a5, int a6, int a7, int a8)
{
    int stk[4];
    register int t0;
    register int t5;
    register int t14;
    register int t24;
    float u16;
    register float u17;

    *(unsigned int *)(((int)stk + 0)) = a5;
    t0 = *(int *)0xC0F2B30;
    if ((int)t0 < (int)0xB) {
        if ((*(int *)0xC1EE20C) == 0) {
            t5 = 0xC0F3540;
        } else {
            t5 = 0xC0F3A40;
        }
        *(unsigned int *)((((((t0 << 2) << 2) << 1) + t5) + 0x10)) = a4;
        *(unsigned int *)((((((t0 << 2) << 2) << 1) + t5) + 0x14)) = (*(int *)(((int)stk + 0)));
        *(unsigned int *)((((((t0 << 2) << 2) << 1) + t5) + 0x18)) = a6;
        *(unsigned int *)((((((t0 << 2) << 2) << 1) + t5) + 0x1C)) = a7;
        { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 0) + 0x4)) = *(struct mv3 *)(a8); }
        *(float *)(((int)stk + 8)) = (*(float *)0xC179148);
        nlSubVector((((int)stk + 0) + 0x4), 0xC179144);
        nlScaleUnitVector((((int)stk + 0) + 0x4), (((int)stk + 0) + 0x4), ((((struct o0_float *)0xC04C08C)->v)));
        nlAddVector((((int)stk + 0) + 0x4), 0xC179144);
        t14 = GetCollision2D((((int)stk + 0) + 0x4), ((((struct oC_float *)0xC04C08C)->v)));
        if (((*(int *)((t14 + 0x1C))) != -1) && (u16 = (((struct o18_float *)(t14))->v), u17 = *(float *)(((int)stk + 8)), u16 > u17)) {
            *(float *)(((int)stk + 8)) = ((((struct o18_float *)(t14))->v));
        }
        *(float *)(((int)stk + 8)) = ((*(float *)(((int)stk + 8))) + ((((struct o14_float *)0xC04C08C)->v)));
        t24 = *(int *)(((int)stk + 0));
        { struct mv3 { int w[3]; }; *(struct mv3 *)(((((t24 << 1) + t24) << 2) + (*(int *)0xC2A62AC))) = *(struct mv3 *)((((int)stk + 0) + 0x4)); }
    }
}
