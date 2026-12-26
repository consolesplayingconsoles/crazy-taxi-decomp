/* Straight-line functions with calls and guards (batch gen_di): generated from the code and checked by tests. Calls are
   to the game or library function at the address, with the arguments in r4-r7 and fr4-fr11 as set. */

int ADXF_Close(int);
int ADXF_GetFsizeSct(int);
int ADXF_GetStat(int);
int ADXF_Open(int, int);
int ADXF_ReadNw32(int, int, int);
float fcvHermite(int, int, float);
int fcvHermiteAngle(int, int, float);
int nlObjPutMVAsm(int, int, int, int);
int buInit(int, int, int, int);
extern float getNearLineIndex();
int game_memset(int, int, int);
int nlAddVector(int, int);
float nlLength(int, int);
int nlMakeModelProjectMatrix_objput(void);
int nlMakeModelViewProjectMatrix_objput(void);
int nlPopMatrix(int);
int saveBufferInit(int);
int nlObjPutMvClosedVolume(int a4);
int nlObjPutMvOpenedVolume(int a4);
int nlDecMatrixPtr(int a4);
int BupInit(void);
int gdc_FileLoad(int a4, int a5, int a6);
int getCoursePointMove(int a4, int a5, int a6);
float navi_GetRouteDataB(int a4, int a5);
int nlSysMetricsGetFrameBufferUser(int a4);
float fcvCalcPosition(int a4, int a5, int a6, float f4);
int fcvCalcAngle(int a4, int a5, int a6, float f4);
int nlObjPutMvClosedVolumeUseViewMatrix(int a4);
float GetStopPosCenter(int a4, int a5, int a6);
struct o0_int { int v; };
struct o0_short { short v; };
struct o0_uint { unsigned int v; };
struct o0_ushort { unsigned short v; };
struct o2_short { char p[0x2]; short v; };
struct o4_int { char p[0x4]; int v; };
struct o4_uint { char p[0x4]; unsigned int v; };
struct o8_uint { char p[0x8]; unsigned int v; };


int nlObjPutMvClosedVolume(int a4)
{
    nlMakeModelProjectMatrix_objput();
    return ((int (*)(int, int))(0xC07AB60))(a4, 0x0);
}

int nlObjPutMvOpenedVolume(int a4)
{
    nlMakeModelProjectMatrix_objput();
    return ((int (*)(int, int))(0xC07AB60))(a4, 0xFFFFFFFF);
}

int nlDecMatrixPtr(int a4)
{
    int t0;
    int t1;
    int t3;
    int t4;
    int t6;

    t0 = (((struct o0_short *)0xC2B31DC)->v);
    t1 = a4;
    if ((int)a4 <= 0) {
        t1 = 0x1;
    }
    t3 = (((struct o2_short *)0xC2B31DC)->v);
    t4 = (t0 - t1);
    if ((int)t0 < (int)t1) {
        t4 = 0x0;
    }
    t6 = (((struct o4_int *)0xC2B31DC)->v);
    (((struct o0_ushort *)0xC2B31DC)->v) = t4;
    if ((int)t4 < (int)t3) {
        (((struct o8_uint *)0xC2B31DC)->v) = (t6 + ((unsigned int)(t4 << 8) >> 2));
    }
    return ((((int)t0 >= (int)t1)) ? 1 : 0);
}





int nlSysMetricsGetFrameBufferUser(int a4)
{
    int t0;
    int t1;
    int t2;
    int t7;
    int t4;
    int t8;
    int t9;
    int t11;
    int t12;
    int t13;
    int t14;
    int t15;
    int t16;
    int t17;

    t0 = *(int *)0xC2AEE08;
    t1 = *(int *)0xC2AEDB8;
    t2 = (((struct o0_short *)0xC2B3190)->v);
    t7 = (t2 + t2);
    if ((int)t1 > (int)0x3) {
        t4 = ((t2 << 1) + t2);
        if ((int)t1 > (int)0x4) {
            if ((int)t1 > (int)0x5) {
                for (;;) {
                }
            }
            t4 = (t2 << 2);
        }
        t7 = t4;
    }
    t8 = (int)((unsigned int)t7 + (unsigned int)0x0);
    t9 = (int)((unsigned int)t8 + ((((int)0x0 > (int)t7)) ? 1u : 0u));
    t11 = 0x1000;
    t12 = (t0 + 0xA5000000);
    t13 = t1;
    t14 = 0x0;
    t15 = (a4 + 0x1000);
    for (;;) {
        t16 = (((struct o2_short *)0xC2B3190)->v);
        if ((int)t14 >= (int)t16) {
            break;
        }
        t13 = 0x0;
        if ((int)(t9 >> 1) > 0) {
            for (;;) {
                t17 = *(short *)((t12 + 0x0));
                t11 = t17;
                t13 = (t13 + 0x5);
                t12 = (t12 + 0xA);
                *(unsigned short *)((t15 + 0x0)) = t11;
                t15 = (t15 + 0x2);
                if ((int)t13 >= (int)(t9 >> 1)) {
                    break;
                }
            }
        }
        t14 = (t14 + 0x5);
        t12 = (t12 + 0x1400);
    }
    return t16;
}



int nlObjPutMvClosedVolumeUseViewMatrix(int a4)
{
    int t1;
    int t2;
    int t3;
    int t4;
    int t5;
    int t6;
    int t7;

    nlMakeModelViewProjectMatrix_objput();
    t1 = *(int *)((a4 + 0x0));
    t2 = *(int *)((a4 + 0x18));
    if ((int)t1 >= 0) {
        if (t2 != 0) {
            t3 = *(int *)0xC2B8CBC;
            t4 = *(int *)((t3 + 0x4));
            (((struct o0_uint *)0xFF000038)->v) = ((unsigned int)((unsigned int)t4 >> 16) >> 8);
            (((struct o4_uint *)0xFF000038)->v) = ((unsigned int)((unsigned int)t4 >> 16) >> 8);
            t5 = *(int *)0xC2B7948;
            (((struct o0_uint *)0xC2B3150)->v) = (((t2 | t5) & 0x30000) | 0x818C0000);
            (((struct o4_uint *)0xC2B3150)->v) = 0x0;
            t6 = (((struct o0_int *)0xC2B356C)->v);
            (((struct o8_uint *)0xC2B3150)->v) = t6;
            t7 = (((struct o4_int *)0xC2B356C)->v);
            nlObjPutMVAsm(a4, 0xC2B3150, 0x0, t7);
        }
    }
    return nlPopMatrix(0x1);
}


