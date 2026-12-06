/* Straight-line functions with calls and guards (batch gen_ax): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

typedef struct { int w[2]; } Stk2;
typedef struct { int w[3]; } Stk3;
struct o0_int { int v; };
struct o4_int { char p[0x4]; int v; };
float nlLength(int, int, Stk3);
int nlLocate(int, int);
int nlPrintColor(int);
int nlPrintf(int, ...);
int gdc_CoursePointChk(Stk2 s, float f4);

int gdc_CoursePointChk(Stk2 s, float f4)
{
    int stk[26];
    register int t16;
    register int t36;
    register float u19;
    register float u39;
    register int t17;
    register int t18;
    register float u21;
    register int t37;
    register int t38;
    register float u41;
    register float u20;
    register float u40;
    register float u1;
    register float u13;
    register int t26;
    register int t46;
    register float t23;
    register float t43;
    register int t28;
    register float u29;
    register float u30;
    register float u31;
    register int t48;
    register float u49;
    register float u50;
    register float u51;

    stk[16] = s.w[0];
    stk[17] = s.w[1];
    *(float *)(((int)stk + 68)) = (0.0f);
    u1 = *(float *)0xC02F074;
    t17 = (((struct o0_int *)0xC1EE800)->v);
    if (((*(int *)0xC1EE284) & 16) != 0) {
        *(float *)0xC0EA3E0 = ((*(float *)0xC0EA3E0) + u1);
    }
    if (((*(int *)0xC1EE284) & 32) != 0) {
        *(float *)0xC0EA3E0 = ((*(float *)0xC0EA3E0) - u1);
    }
    nlLocate(0x1, 0x28);
    nlPrintColor(0xFFFF0000);
    u13 = *(float *)0xC0EA3E0;
    *(float *)(((int)stk + 12)) = u13;
    *(int *)((int)stk + 8) = 0xC08D428;
    nlPrintf(0xC08D428, u13);
    *(int *)((int)stk + 4) = 0xC08D430;
    t16 = (nlPrintf(0xC08D430));
    t18 = 0x0;
    u21 = f4;
    for (;;) {
        if ((int)t18 >= (int)((((struct o0_int *)0xC26E104)->v))) {
            break;
        }
        t16 = 0xC;
        { struct mv3 { int w[3]; }; *(struct mv3 *)(((int)stk + 16)) = *(struct mv3 *)((t17 + 0x4)); }
        t16 = 0x4;
        *(float *)((((int)stk + 16) + t16)) = 0.0f;
        t23 = nlLength(((int)stk + 16), (((int)stk + 16) + 0x30), *(Stk3 *)(((int)stk + 16)));
        u19 = (*(float *)((t17 + 0x0)));
        u20 = (*(float *)0xC0EA3E0);
        u21 = t23;
        u19 = (u19 + u20);
        if (u19 > u21) {
            t26 = t18;
            *(int *)((int)stk + 12) = t26;
            *(int *)((int)stk + 8) = 0xC08D434;
            t16 = (nlPrintf(0xC08D434, t26));
            t28 = t16;
        } else {
            u29 = u19;
            u30 = u20;
            u31 = u21;
        }
        u19 = u29;
        u20 = u30;
        u21 = u31;
        t16 = t28;
        t18 = (t18 + 0x1);
        t17 = (t17 + 0x14);
    }
    *(int *)((int)stk + 12) = 0xC08D43C;
    t36 = (nlPrintf(0xC08D43C));
    t37 = 0x0;
    t38 = ((((struct o4_int *)0xC1EE800)->v));
    u41 = f4;
    for (;;) {
        if ((int)t37 >= (int)((((struct o4_int *)0xC26E104)->v))) {
            break;
        }
        t36 = 0xC;
        { struct mv3 { int w[3]; }; *(struct mv3 *)(((int)stk + 16)) = *(struct mv3 *)((t38 + 0x4)); }
        t36 = 0x4;
        *(float *)((((int)stk + 16) + t36)) = 0.0f;
        t43 = nlLength(((int)stk + 16), (((int)stk + 16) + 0x30), *(Stk3 *)(((int)stk + 16)));
        u39 = (*(float *)((t38 + 0x0)));
        u40 = (*(float *)0xC0EA3E0);
        u41 = t43;
        u39 = (u39 + u40);
        if (u39 > u41) {
            t46 = t37;
            *(int *)((int)stk + 12) = t46;
            *(int *)((int)stk + 8) = 0xC08D434;
            t36 = (nlPrintf(0xC08D434, t46));
            t48 = t36;
        } else {
            u49 = u39;
            u50 = u40;
            u51 = u41;
        }
        u39 = u49;
        u40 = u50;
        u41 = u51;
        t36 = t48;
        t37 = (t37 + 0x1);
        t38 = (t38 + 0x14);
    }
    return (nlPrintColor(0xFFFFFFFF));
}
