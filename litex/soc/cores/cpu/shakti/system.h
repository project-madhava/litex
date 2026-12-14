#ifndef SHAKTI_SYSTEM_H
#define SHAKTI_SYSTEM_H

#include <generated/soc.h>
#include <hw/common.h>

static inline void flush_cpu_icache(void)
{
    __asm__ volatile ("fence.i" ::: "memory");
}

static inline void flush_cpu_dcache(void)
{
    __asm__ volatile ("fence rw, rw" ::: "memory");
}

void flush_l2_cache(void);
void busy_wait(unsigned int ms);
void busy_wait_us(unsigned int us);

#endif
