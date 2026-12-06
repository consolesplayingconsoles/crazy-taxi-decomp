/* The protocol. C89, no library: the same source runs on the console and, for its tests, on the computer (fake_hw.c).
 *
 * A frame, both ways: DC 5D, command, sequence, length (2 bytes), payload, CRC-16 of all after DC 5D. Little endian.
 * A reply has the command with bit 7 set and the request's sequence; its payload starts with a status byte.
 * A frame with a wrong checksum gets no reply: the computer sends it again.
 *
 * Between frames the game runs. dbg_poll returns at once when nothing is waiting; after STOP it stays and serves until CONT.
 */
#include "payload.h"

#define CMD_PING 1
#define CMD_READ 2
#define CMD_WRITE 3
#define CMD_CRC 4
#define CMD_STOP 5
#define CMD_CONT 6
#define CMD_REGS 7
#define CMD_HELLO 0x7F

#define OK 0
#define BAD_ADDRESS 1
#define BAD_COMMAND 2
#define BAD_LENGTH 3

#define MAX_IN (4 + DBG_DATA)               /* the longest request: WRITE */

static u8 in[MAX_IN];
static u8 stopped;
static u32 frames;

static u16 crc16(u16 crc, u8 byte)
{
    int k;
    crc ^= (u16)(byte << 8);
    for (k = 0; k < 8; k++)
        crc = (u16)((crc & 0x8000) ? (crc << 1) ^ 0x1021 : crc << 1);
    return crc;
}

static u32 get32(const u8 *p)
{
    return (u32)p[0] | ((u32)p[1] << 8) | ((u32)p[2] << 16) | ((u32)p[3] << 24);
}

static u16 tx_crc;

static void put(u8 byte)
{
    tx_crc = crc16(tx_crc, byte);
    hw_tx(byte);
}

static void put32(u32 v)
{
    put((u8)v);
    put((u8)(v >> 8));
    put((u8)(v >> 16));
    put((u8)(v >> 24));
}

static void begin(u8 cmd, u8 seq, u32 len)
{
    hw_tx(0xDC);
    hw_tx(0x5D);
    tx_crc = 0xFFFF;
    put(cmd);
    put(seq);
    put((u8)len);
    put((u8)(len >> 8));
}

static void end(void)
{
    u16 crc = tx_crc;
    hw_tx((u8)crc);
    hw_tx((u8)(crc >> 8));
}

static void status(u8 cmd, u8 seq, u8 st)
{
    begin((u8)(cmd | 0x80), seq, 1);
    put(st);
    end();
}

/* aligned words are copied as words: some memory only answers to its own width */
static void copy(u8 *to, const u8 *from, u32 len)
{
    u32 k;
    if ((((unsigned long)to | (unsigned long)from | len) & 3) == 0) {
        for (k = 0; k < len; k += 4)
            *(u32 *)(to + k) = *(const u32 *)(from + k);
    } else {
        for (k = 0; k < len; k++)
            to[k] = from[k];
    }
}

static u32 crc32(const u8 *p, u32 len)
{
    u32 crc = 0xFFFFFFFF, k;
    int b;
    for (k = 0; k < len; k++) {
        crc ^= p[k];
        for (b = 0; b < 8; b++)
            crc = (crc >> 1) ^ ((crc & 1) ? 0xEDB88320 : 0);
    }
    return crc ^ 0xFFFFFFFF;
}

static void handle(u8 cmd, u8 seq, u32 len, const u32 *regs)
{
    u8 *mem;
    u32 n, k;

    switch (cmd) {
    case CMD_PING:
        begin(CMD_PING | 0x80, seq, 8);
        put(OK);
        put((u8)DBG_VERSION);
        put((u8)(DBG_VERSION >> 8));
        put(stopped);
        put32(frames);
        end();
        break;
    case CMD_READ:
        n = len == 6 ? (u32)in[4] | ((u32)in[5] << 8) : 0;
        if (n == 0 || n > DBG_DATA) {
            status(cmd, seq, BAD_LENGTH);
            break;
        }
        mem = hw_mem(get32(in), n);
        if (!mem) {
            status(cmd, seq, BAD_ADDRESS);
            break;
        }
        {
            static u32 out[DBG_DATA / 4];
            copy((u8 *)out, mem, n);
            begin(CMD_READ | 0x80, seq, 1 + n);
            put(OK);
            for (k = 0; k < n; k++)
                put(((u8 *)out)[k]);
            end();
        }
        break;
    case CMD_WRITE:
        if (len <= 4) {
            status(cmd, seq, BAD_LENGTH);
            break;
        }
        mem = hw_mem(get32(in), len - 4);
        if (mem)
            copy(mem, in + 4, len - 4);
        status(cmd, seq, mem ? OK : BAD_ADDRESS);
        break;
    case CMD_CRC:
        mem = len == 8 ? hw_mem(get32(in), get32(in + 4)) : 0;
        if (!mem) {
            status(cmd, seq, BAD_ADDRESS);
            break;
        }
        begin(CMD_CRC | 0x80, seq, 5);
        put(OK);
        put32(crc32(mem, get32(in + 4)));
        end();
        break;
    case CMD_STOP:
        stopped = 1;
        status(cmd, seq, OK);
        break;
    case CMD_CONT:
        stopped = 0;
        status(cmd, seq, OK);
        break;
    case CMD_REGS:
        begin(CMD_REGS | 0x80, seq, 1 + 4 * DBG_REGS);
        put(OK);
        for (k = 0; k < DBG_REGS; k++)
            put32(regs[k]);
        end();
        break;
    default:
        status(cmd, seq, BAD_COMMAND);
    }
}

/* one request, if a whole good one is there; anything else is skipped */
static void serve(const u32 *regs)
{
    u8 head[4];
    u16 crc = 0xFFFF, got;
    u32 len, k;
    int c, d;

    c = hw_rx();
    if (c != 0xDC)
        return;
    c = hw_rx();
    if (c != 0x5D)
        return;
    for (k = 0; k < 4; k++) {
        c = hw_rx();
        if (c < 0)
            return;
        head[k] = (u8)c;
        crc = crc16(crc, (u8)c);
    }
    len = (u32)head[2] | ((u32)head[3] << 8);
    if (len > MAX_IN)
        return;
    for (k = 0; k < len; k++) {
        c = hw_rx();
        if (c < 0)
            return;
        in[k] = (u8)c;
        crc = crc16(crc, (u8)c);
    }
    c = hw_rx();
    d = hw_rx();
    if (c < 0 || d < 0)
        return;
    got = (u16)(c | (d << 8));
    if (got != crc)
        return;
    handle(head[0], head[1], len, regs);
}

void dbg_hello(void)
{
    begin(CMD_HELLO | 0x80, 0, 3);
    put(OK);
    put((u8)DBG_VERSION);
    put((u8)(DBG_VERSION >> 8));
    end();
}

void dbg_poll(const u32 *regs)
{
    frames++;
    while (stopped || hw_rx_ready())
        serve(regs);
}
