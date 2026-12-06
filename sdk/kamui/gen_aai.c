/* Straight-line functions with calls and guards (batch gen_aai): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */


int kmiWaitAccurate(float f4);

int kmiWaitAccurate(float f4)
{
    int stk[1];
    register float u0;

    *(unsigned int *)(((int)stk + 0)) = 0x0;
    u0 = *(float *)0xC158840;
    if ((unsigned int)(*(int *)(((int)stk + 0))) < (unsigned int)(int)(f4 * u0)) {
        for (;;) {
            *(unsigned int *)(((int)stk + 0)) = ((*(int *)(((int)stk + 0))) + 0x1);
            if ((unsigned int)(*(int *)(((int)stk + 0))) >= (unsigned int)(int)(f4 * u0)) {
                break;
            }
        }
    }
    return 0xC158840;
}
