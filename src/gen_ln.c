/* Straight-line functions with calls and guards (batch gen_ln): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */


typedef struct { int w[5]; } Stk5;
struct o10_float { char p[0x10]; float v; };
struct o14_float { char p[0x14]; float v; };
struct o18_float { char p[0x18]; float v; };
struct o1C_float { char p[0x1C]; float v; };
struct o20_float { char p[0x20]; float v; };
struct o4_float { char p[0x4]; float v; };
struct o8_float { char p[0x8]; float v; };
struct oC_float { char p[0xC]; float v; };
int nlAddVector3op(int, int, int);
float nlInnerProduct(int, int);
int nlScaleUnitVector(int, int, float);
int pfColor(int, int, int, int);
int pfLocate(float, float);
int pfPuts(int);
int pfSetFont(int);
int pfSize(float, float);
void Reflection(Stk5 s);
void selectLoadAxes(void);
int Put_Adv_FreePlay(void);
int Put_Adv_InsertMoreCoin(void);
int Put_Adv_InsertCoin(void);
int SEGA_LOGO_SetColor(void);
int CourseFlagGet(int a4);
int CourseControlGet(int a4);

void selectLoadAxes(void)
{
    int stk[12];

    { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 0) + 0x24)) = *(struct mv3 *)(0xC0D080C); }
    { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 0) + 0x18)) = *(struct mv3 *)(0xC0D0818); }
    { struct mv3 { int w[3]; }; *(struct mv3 *)((((int)stk + 0) + 0xC)) = *(struct mv3 *)(0xC0D0824); }
    { struct mv3 { int w[3]; }; *(struct mv3 *)(((int)stk + 0)) = *(struct mv3 *)(0xC0D0830); }
}
