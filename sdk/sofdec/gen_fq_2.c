/* Straight-line functions with calls and guards (batch gen_fq): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

void SJUNI_Error(void);

int ADXCRS_Lock(void);
int ADXCRS_Unlock(void);
int ADXERR_CallErrFunc(int, ...);
int ADXSTM_OpenFname(int, int);
int ADXT_Stop(int);
int adxt_start_stm(int);
int ADXT_StartFname(int a4, int a5);
void SJMEM_Error(void);
void SJRBF_Error(void);

void SJMEM_Error(void)
{
    for (;;) {
    }
}

void SJRBF_Error(void)
{
    for (;;) {
    }
}

