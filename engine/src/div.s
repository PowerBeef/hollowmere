@ SPDX-License-Identifier: MIT
@ The compiler's integer division, in fast RAM (libgcc's runs from the
@ cartridge a bit at a time: about 600 cycles a call).
    .section .iwram, "ax", %progbits
    .arm
    .align 2
    .global __aeabi_idiv
    .type __aeabi_idiv, %function
    .global __aeabi_idivmod
    .type __aeabi_idivmod, %function
    .global __aeabi_uidiv
    .type __aeabi_uidiv, %function
    .global __aeabi_uidivmod
    .type __aeabi_uidivmod, %function
__aeabi_idiv:
__aeabi_idivmod:
    ands    r2, r0, #0x80000000     @ the remainder's sign: the numerator's
    eor     r12, r0, r1             @ bit 31: the quotient's sign
    rsbmi   r0, r0, #0
    cmp     r1, #0
    rsblt   r1, r1, #0
    beq     4f
    stmfd   sp!, {r2, r12, lr}
    bl      __aeabi_uidivmod
    ldmfd   sp!, {r2, r12, lr}
    cmp     r2, #0
    rsbmi   r1, r1, #0
    cmp     r12, #0
    rsbmi   r0, r0, #0
    bx      lr
__aeabi_uidiv:
__aeabi_uidivmod:
    subs    r2, r1, #0              @ divisor
    beq     3f
    mov     r1, r0                  @ remainder
    mov     r0, #0
    mov     r3, r2
    cmp     r3, r1, lsr #8
    movls   r3, r3, lsl #8
    cmpls   r3, r1, lsr #8
    movls   r3, r3, lsl #8
1:  cmp     r3, r1, lsr #1
    movls   r3, r3, lsl #1
    bls     1b
2:  cmp     r1, r3
    subcs   r1, r1, r3
    adc     r0, r0, r0
    mov     r3, r3, lsr #1
    cmp     r3, r2
    bcs     2b
    bx      lr
    @ by zero: the largest number of the numerator's sign, the remainder 0
    @ (what libgcc's routines return)
3:  cmp     r0, #0
    mvnne   r0, #0
    bx      lr
4:  cmp     r0, #0                  @ (r0 = the numerator's size, r2 = its sign)
    mvnne   r0, #0x80000000
    cmp     r2, #0
    addne   r0, r0, #1
    bx      lr
