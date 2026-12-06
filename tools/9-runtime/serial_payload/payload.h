/* The debug payload's protocol (serial_debug.py speaks it) and what it needs from the machine it runs on. */
#ifndef PAYLOAD_H
#define PAYLOAD_H

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

#define DBG_VERSION 1
#define DBG_DATA 1024                       /* the most memory one frame carries */
#define DBG_REGS 23                         /* r0-r15, pc, pr, gbr, vbr, mach, macl, sr */

/* the machine */
int hw_rx_ready(void);                      /* a byte is waiting */
int hw_rx(void);                            /* the next byte, or -1 when none came in time */
void hw_tx(u8 byte);
u8 *hw_mem(u32 addr, u32 len);              /* where those bytes of the console are, or 0 when they may not be touched */

void dbg_hello(void);                       /* once, at boot */
void dbg_poll(const u32 *regs);             /* once per frame, with the interrupted code's registers */

#endif
