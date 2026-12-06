/* The machine, for the tests on the computer: the serial port is stdin and stdout, the console's RAM an array, and a "frame"
 * goes by every millisecond. */
#include <stdlib.h>
#include <sys/select.h>
#include <unistd.h>
#include "payload.h"

static u32 ram[0x01000000 / 4];

static int waiting(int usec)
{
    fd_set set;
    struct timeval t;
    FD_ZERO(&set);
    FD_SET(0, &set);
    t.tv_sec = 0;
    t.tv_usec = usec;
    return select(1, &set, 0, 0, &t) > 0;
}

int hw_rx_ready(void)
{
    return waiting(0);
}

int hw_rx(void)
{
    u8 c;
    if (!waiting(100000))
        return -1;
    if (read(0, &c, 1) != 1)
        exit(0);
    return c;
}

void hw_tx(u8 byte)
{
    if (write(1, &byte, 1) != 1)
        exit(0);
}

u8 *hw_mem(u32 addr, u32 len)
{
    u32 a = addr & 0x1FFFFFFF;
    if (a < 0x0C000000 || a >= 0x0D000000 || len > 0x0D000000 - a)
        return 0;
    return (u8 *)ram + (a - 0x0C000000);
}

int main(void)
{
    u32 regs[DBG_REGS];
    int k;
    for (k = 0; k < DBG_REGS; k++)
        regs[k] = 0x1000 + k;
    regs[15] = 0x8C00F000;
    regs[16] = 0x8C010100;
    regs[17] = 0x8C010200;
    dbg_hello();
    for (;;) {
        waiting(1000);
        dbg_poll(regs);
    }
}
