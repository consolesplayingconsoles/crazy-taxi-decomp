/* Straight-line functions with calls and guards (batch gen_ag): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

struct o0_uint { unsigned int v; };
struct o20_uint { char p[0x20]; unsigned int v; };
struct o24_int { char p[0x24]; int v; };
struct o24_uint { char p[0x24]; unsigned int v; };
struct o28_uint { char p[0x28]; unsigned int v; };
struct o2C_uint { char p[0x2C]; unsigned int v; };
struct o4_uint { char p[0x4]; unsigned int v; };
int game_free(int);
int syMallocChangeIF(int);
int syMallocInit(int a4, int a5);
int bootRelocate(void);

int syMallocInit(int a4, int a5)
{
    register int t1;

    (((struct o24_uint *)0xC2B9338)->v) = ((a4 + 0x1F) & 0xFFFFFFE0);
    (((struct o2C_uint *)0xC2B9338)->v) = ((a4 + 0x1F) & 0xFFFFFFE0);
    (((struct o28_uint *)0xC2B9338)->v) = (a5 & 0xFFFFFFE0);
    (((struct o20_uint *)0xC2B9338)->v) = 0xC2B9338;
    (((struct o0_uint *)0xC2B9338)->v) = 0xC2B9338;
    (((struct o4_uint *)0xC2B9338)->v) = 0x0;
    syMallocChangeIF(0x0);
    t1 = (((struct o24_int *)0xC2B9338)->v);
    *(unsigned int *)((t1 + 0x4)) = ((unsigned int)((unsigned int)((unsigned int)(a5 & 0xFFFFFFE0) >> 2) >> 2) >> 1);
    return game_free((t1 + 0x20));
}

