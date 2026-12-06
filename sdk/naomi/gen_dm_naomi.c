/* Straight-line functions with calls and guards (batch gen_dm): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int nlMvChgIndexPolAttr(int, int, int, int);
int nlMvSetShadowIndexPol(int a4, int a5, int a6, int a7);

int nlMvSetShadowIndexPol(int a4, int a5, int a6, int a7)
{
    register int t1;
    register int t2;
    register int t0;
    register int t3;
    register int t4;
    register int t5;

    t1 = a4;
    t2 = a4;
    for (;;) {
        if ((*(int *)((t2 + 0x4))) != 0) {
            t1 = (*(int *)((t2 + 0x4)));
            t3 = (nlMvChgIndexPolAttr(t1, 0xC0, 0x80, a7));
            if (t3 != 0) {
                break;
            }
        } else {
            t4 = t0;
            t5 = t1;
        }
        t0 = t4;
        t1 = t5;
        if ((*(int *)((t2 + 0x2C))) != 0) {
            t1 = (*(int *)((t2 + 0x2C)));
            t3 = (((int (*)(int))(nlMvSetShadowIndexPol))(t1));
        } else {
            t4 = t1;
        }
        t0 = (*(int *)((t2 + 0x30)));
        t1 = t4;
        if (t0 != 0) {
            t2 = (*(int *)((t2 + 0x30)));
            continue;
        }
        return t3;
    }
    for (;;) {
    }
}
