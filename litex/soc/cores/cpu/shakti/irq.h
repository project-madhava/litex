#ifndef SHAKTI_IRQ_H
#define SHAKTI_IRQ_H

#include <generated/soc.h>

static inline unsigned int irq_getie(void)
{
    unsigned int value;

    __asm__ volatile ("csrr %0, mstatus" : "=r"(value));
    return !!(value & 8);
}

static inline void irq_setie(unsigned int enable)
{
    if (enable)
        __asm__ volatile ("csrsi mstatus, 8" ::: "memory");
    else
        __asm__ volatile ("csrci mstatus, 8" ::: "memory");
}

static inline unsigned int irq_getmask(void)
{
    unsigned int value;

    __asm__ volatile ("csrr %0, mie" : "=r"(value));
    return value;
}

static inline void irq_setmask(unsigned int mask)
{
    __asm__ volatile ("csrw mie, %0" :: "r"(mask) : "memory");
}

static inline unsigned int irq_pending(void)
{
    unsigned int value;

    __asm__ volatile ("csrr %0, mip" : "=r"(value));
    return value;
}

#endif
