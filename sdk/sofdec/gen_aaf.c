/* Straight-line functions with calls and guards (batch gen_aaf): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */


int ADX_DecodeInfo(int, int, int, int, int, int, int, int, int, int);
int ADXT_IsHeader(int a4, int a5, int a6);

int ADXT_IsHeader(int a4, int a5, int a6)
{
    int stk[15];
    register int t0;
    register int t1;

    *(unsigned int *)(((int)stk + 56)) = a6;
    if ((int)a5 >= (int)0x2) {
        t0 = *(short *)((a4 + 0x0));
        if ((unsigned short)((unsigned char)((int)(unsigned short)t0 >> 8) | (((unsigned short)t0 << 8) & 0xFF00)) == 0x8000) {
            t1 = ADX_DecodeInfo(a4, a5, (((int)stk + 0) + 0x18), (((int)stk + 0) + 0x1C), (((int)stk + 4) + 0x1C), (((int)stk + 8) + 0x1C), (((int)stk + 12) + 0x1C), (((int)stk + 16) + 0x1C), (((int)stk + 20) + 0x1C), (((int)stk + 24) + 0x1C));
            if ((int)t1 < 0) {
                return 0x0;
            }
            *(unsigned int *)(((*(int *)(((int)stk + 56))) + 0x0)) = (*(short *)(((int)stk + 24)));
            return 0x1;
        }
        return 0x0;
    }
    return 0x0;
}
