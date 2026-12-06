/* Straight-line functions with calls and guards (batch gen_da): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

typedef struct { int w[3]; } Stk3;
struct o0_float { float v; };
struct o0_int { int v; };
struct o0_uint { unsigned int v; };
struct o140_int { char p[0x140]; int v; };
struct o1C_float { char p[0x1C]; float v; };
struct o3C_int { char p[0x3C]; int v; };
struct o3C_uint { char p[0x3C]; unsigned int v; };
int CheckClipping(int, float);
int humanDraw(int, int, int, int);
extern float nlLength();
int nlPopMatrix(int);
int nlPushMatrix(int);
int nlRotateAY(int);
int nlTranslateV(int);
float HesLate(void);

float HesLate(void)
{
    int stk[3];
    register int t30;
    register float u0;
    register float t4;
    register int t5;
    register float t38;
    register float u48;
    register int t22;
    register float u19;
    register int t31;
    int t32;

    { struct mv3 { int w[3]; }; *(struct mv3 *)(((int)stk + 0)) = *(struct mv3 *)(0xC0D6128); }
    u0 = (((struct o0_float *)0xC072540)->v);
    if ((((((struct o0_int *)0xC13F4B8)->v)) & 1) == 0) {
        if (((*(signed char *)0xC2AD1DF) & 2) != 0) {
            t4 = ((float (*)(int, int, Stk3))(nlLength))(((int)stk + 0), 0xC179840, *(Stk3 *)(((int)stk + 0)));
            if (u0 > t4) {
                t5 = *(int *)0xC2AD1D8;
                (((struct o3C_uint *)0xC13F4B8)->v) = t5;
                if (((((struct o140_int *)(t5))->v)) == 15) {
                    (((struct o0_uint *)0xC13F4B8)->v) = (((((struct o0_int *)0xC13F4B8)->v)) | 0x1);
                }
            }
            u19 = t4;
        }
        u48 = u19;
    } else {
        t22 = CheckClipping(((int)stk + 0), ((((struct o1C_float *)0xC072540)->v)));
        if (t22 != 0) {
            nlPushMatrix(0x0);
            nlTranslateV(((int)stk + 0));
            nlRotateAY(0xD680);
            humanDraw(0xCADBCA8, 0x16, 0x0, 0x0);
            nlPopMatrix(0x1);
        }
        t30 = (((struct o3C_int *)0xC13F4B8)->v);
        if ((t30 != 0) && ((t31 = *(int *)((t30 + 0x20)), t31 == 4) && (t32 = *(int *)((t30 + 0x24)), t32 == 3))) {
            (((struct o0_uint *)0xC13F4B8)->v) = (((((struct o0_int *)0xC13F4B8)->v)) & 0xFFFFFFFE);
            (((struct o3C_uint *)0xC13F4B8)->v) = 0x0;
        }
        t38 = ((float (*)(int, int))(nlLength))(((int)stk + 0), 0xC179840);
        if (t38 > u0) {
            (((struct o0_uint *)0xC13F4B8)->v) = (((((struct o0_int *)0xC13F4B8)->v)) & 0xFFFFFFFE);
            (((struct o3C_uint *)0xC13F4B8)->v) = 0x0;
        }
        u48 = t38;
    }
    return u48;
}
