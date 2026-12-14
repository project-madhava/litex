    .section .text
    .globl _start
    .balign 4

_start:
    csrw mie, zero
    csrci mstatus, 8

    la sp, _fstack
    la t0, trap
    csrw mtvec, t0

    la t0, _fdata_rom
    la t1, _fdata
    la t2, _edata

1:
    bgeu t1, t2, 2f
    lw t3, 0(t0)
    sw t3, 0(t1)
    addi t0, t0, 4
    addi t1, t1, 4
    j 1b

2:
    la t0, _fbss
    la t1, _ebss

3:
    bgeu t0, t1, 4f
    sw zero, 0(t0)
    addi t0, t0, 4
    j 3b

4:
    call litex_startup_init
    call main

5:
    j 5b

    .balign 4
trap:
    csrr a0, mcause
    csrr a1, mepc
    csrr a2, mtval
    j trap
