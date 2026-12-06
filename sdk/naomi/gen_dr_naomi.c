/* Straight-line functions with calls and guards (batch gen_dr): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int nlSpriteLoadTextureOnce_Sub(int, int, int, int);
void kmiWaitVlank(void);


extern void _builtin_st_ext(float (*)[4]);
int nlSpriteSetGarbagedTextureOnce_Sub(int, int, int);
int nlSpriteLoadTextureGI(int a4, int a5);
int nlSpriteSetGarbagedTexture(int a4);
int nlSpriteSetGarbagedTextureGI(int a4);
int nlSetCommonTextureParameter(int a4, int a5);
int nlGetMatrix8(int a4);

int nlSpriteLoadTextureGI(int a4, int a5)
{
    register int t0;
    register int t1;
    register int t2;
    register int t4;

    t0 = 0x0;
    t1 = a4;
    t2 = 0x0;
    for (;;) {
        if ((*(int *)((t1 + 0x4))) == -1) {
            break;
        }
        t4 = nlSpriteLoadTextureOnce_Sub(a4, a5, t2, 0x1);
        t2 = (t2 + 0x1);
        t1 = (t1 + 0x10);
        t0 = (t0 | t4);
    }
    return t0;
}
