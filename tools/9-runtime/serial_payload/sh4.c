/* The machine on the console: the serial port (SCIF) at 57600 8N1 with no flow control, and RAM.
 * UNPROVEN: written from the SH-4's register layout (the values as dcload-serial uses them), not run on a console yet.
 */
#include "payload.h"

#define SCSMR2 (*(volatile u16 *)0xFFE80000)
#define SCBRR2 (*(volatile u8 *)0xFFE80004)
#define SCSCR2 (*(volatile u16 *)0xFFE80008)
#define SCFTDR2 (*(volatile u8 *)0xFFE8000C)
#define SCFSR2 (*(volatile u16 *)0xFFE80010)
#define SCFRDR2 (*(volatile u8 *)0xFFE80014)
#define SCFCR2 (*(volatile u16 *)0xFFE80018)
#define SCFDR2 (*(volatile u16 *)0xFFE8001C)
#define SCSPTR2 (*(volatile u16 *)0xFFE80020)
#define SCLSR2 (*(volatile u16 *)0xFFE80024)

#define BAUD 57600
#define PCK 50000000
#define RX_WAIT 1000000             /* reads of the FIFO count before a byte is given up: some tens of milliseconds */

static void pause(void)
{
    volatile int i;
    for (i = 0; i < 100000; i++)
        ;
}

static void serial_init(void)
{
    SCSCR2 = 0;
    SCFCR2 = 0x06;                  /* empty both FIFOs */
    SCSMR2 = 0;                     /* 8N1, the peripheral clock */
    SCBRR2 = PCK / (32 * BAUD) - 1;
    pause();
    SCFCR2 = 0;                     /* no flow control: the computer's side does not drive it */
    SCSPTR2 = 0;
    SCFSR2 = 0x60;
    SCLSR2 = 0;
    SCSCR2 = 0x30;                  /* transmit and receive */
    pause();
}

static void clear_errors(void)
{
    if (SCFSR2 & 0x9C)
        SCFSR2 &= ~0x9C;
    if (SCLSR2 & 1)
        SCLSR2 = 0;
}

int hw_rx_ready(void)
{
    clear_errors();
    return (SCFDR2 & 0x1F) != 0;
}

int hw_rx(void)
{
    int n;
    u8 c;
    for (n = 0; n < RX_WAIT; n++) {
        if (hw_rx_ready()) {
            c = SCFRDR2;
            SCFSR2 &= ~0x03;
            return c;
        }
    }
    return -1;
}

void hw_tx(u8 byte)
{
    while (!(SCFSR2 & 0x20))
        ;
    SCFTDR2 = byte;
    SCFSR2 &= ~0x60;
}

u8 *hw_mem(u32 addr, u32 len)
{
    u32 a = addr & 0x1FFFFFFF;
    if (a < 0x0C000000 || a >= 0x0D000000 || len > 0x0D000000 - a)
        return 0;                   /* a bad address would fault inside the break handler and reset the console */
    return (u8 *)addr;
}

void dbg_start(void)
{
    serial_init();
    dbg_hello();
}
