/* Straight-line functions with calls and guards (batch gen_apf): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

extern int _builtin_get_imask(void);
extern void _builtin_set_imask(int);
#pragma inline_asm(iaOcbwb)
#pragma inline_asm(iaOcbp)
static void iaOcbwb(void *p);

static void iaOcbwb(void *p)
{
    .DATA.W H'04B3
}
void syCacheOCWB(int a4, int a5);

