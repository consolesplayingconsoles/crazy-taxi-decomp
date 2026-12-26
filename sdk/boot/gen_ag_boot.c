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


int bootRelocate(void)
{
    register int t0;
    register int t1;

    t0 = 0xAC010100;
    t1 = 0xAC004000;
    for (;;) {
        *(unsigned int *)((t1 + 0x0)) = (*(int *)((t0 + 0x0)));
        t0 = (t0 + 0x4);
        t1 = (t1 + 0x4);
        if (0xAC014000 == t0) {
            break;
        }
    }
    return ((int (*)(void))(0xAC004000))();
}
