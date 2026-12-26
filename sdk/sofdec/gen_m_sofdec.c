/* Straight-line functions with calls and guards (batch gen_m): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int game_memcmp(int, int, int);
int syBtCfgSet(int);
int syCfgConvLang(int);
int syCfgGetDefaultLanguage(int);
float nlLog(float f4);
int syCfgGetLanguage(int a4);
int ADXB_CheckAiff(int a4);
int ADXB_CheckAu(int a4);
int ADXB_CheckWav(int a4);


int ADXB_CheckAiff(int a4)
{
    int t0;
    int t1;

    t0 = game_memcmp(a4, 0xC1771F4, 0x4);
    if (t0 == 0) {
        t1 = game_memcmp((a4 + 0x8), 0xC1771FC, 0x4);
        if (t1 == 0) {
            return 0x1;
        }
        return 0x0;
    }
    return 0x0;
}

int ADXB_CheckAu(int a4)
{
    int t0;
    int t1;

    t0 = game_memcmp(a4, 0xC177204, 0x4);
    if (t0 != 0) {
        t1 = game_memcmp(a4, 0xC17720C, 0x4);
        if (t1 == 0) {
            return 0x1;
        }
        return 0x0;
    }
    return 0x1;
}

int ADXB_CheckWav(int a4)
{
    int t0;
    int t1;

    t0 = game_memcmp(a4, 0xC177218, 0x4);
    if (t0 == 0) {
        t1 = game_memcmp((a4 + 0x8), 0xC177228, 0x4);
        if (t1 == 0) {
            return 0x1;
        }
        return 0x0;
    }
    return 0x0;
}

