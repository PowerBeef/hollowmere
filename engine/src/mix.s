@ SPDX-License-Identifier: MIT
@ Hollowmere mixer inner loop (ARM, IWRAM)
@ Packed stereo: each accumulator word holds L in the low half and R in the
@ high half; one MLA by (vl | vr << 16) mixes a sample into both channels.
@ The caller limits the summed volumes so neither half can overflow.
    .section .iwram, "ax", %progbits
    .arm
    .align 2

@ ---------------------------------------------------------------------------
@ u32 mix_packed(u32 *acc, const s8 *data, u32 pos, u32 inc, int m, u32 vp)
@   pos/inc 20.12; returns the new pos
@ ---------------------------------------------------------------------------
    .global mix_packed
    .type mix_packed, %function
mix_packed:
    stmfd   sp!, {r4-r11, lr}
    ldr     r4, [sp, #36]           @ m
    ldr     r5, [sp, #40]           @ vp
    subs    r4, r4, #4
    blt     2f
1:
    mov     r12, r2, lsr #12
    ldrsb   r6, [r1, r12]
    add     r2, r2, r3
    mov     r12, r2, lsr #12
    ldrsb   r7, [r1, r12]
    add     r2, r2, r3
    mov     r12, r2, lsr #12
    ldrsb   r8, [r1, r12]
    add     r2, r2, r3
    mov     r12, r2, lsr #12
    ldrsb   lr, [r1, r12]
    add     r2, r2, r3
    ldmia   r0, {r9, r10, r11, r12}
    mla     r9, r5, r6, r9
    mla     r10, r5, r7, r10
    mla     r11, r5, r8, r11
    mla     r12, r5, lr, r12
    stmia   r0!, {r9, r10, r11, r12}
    subs    r4, r4, #4
    bge     1b
2:
    adds    r4, r4, #4
    beq     3f
4:
    mov     r12, r2, lsr #12
    ldrsb   r6, [r1, r12]
    add     r2, r2, r3
    ldr     r9, [r0]
    mla     r9, r5, r6, r9
    str     r9, [r0], #4
    subs    r4, r4, #1
    bne     4b
3:
    mov     r0, r2
    ldmfd   sp!, {r4-r11, lr}
    bx      lr

@ ---------------------------------------------------------------------------
@ u32 mix_unity(u32 *acc, const s8 *data, u32 pos, int m, u32 vp)
@   as mix_packed for a voice at its natural pitch: sixteen samples from ROM
@   in one burst. data + pos is on a word boundary, m (at least 16) a
@   multiple of 16.
@ ---------------------------------------------------------------------------
.macro SMP w, lsh, a
    mov     lr, \w, lsl #\lsh
    mov     lr, lr, asr #24
    mla     \a, r3, lr, \a
.endm
.macro SMP3 w, a
    mov     lr, \w, asr #24
    mla     \a, r3, lr, \a
.endm
.macro QUADS w
    ldmia   r0, {r9, r10, r11, r12}
    SMP     \w, 24, r9
    SMP     \w, 16, r10
    SMP     \w, 8, r11
    SMP3    \w, r12
    stmia   r0!, {r9, r10, r11, r12}
.endm
    .global mix_unity
    .type mix_unity, %function
mix_unity:
    stmfd   sp!, {r2-r11, lr}
    add     r1, r1, r2, lsr #12
    mov     r8, r3                  @ m
    ldr     r3, [sp, #44]           @ vp
1:  ldmia   r1!, {r4, r5, r6, r7}
    QUADS   r4
    QUADS   r5
    QUADS   r6
    QUADS   r7
    subs    r8, r8, #16
    bne     1b
    ldmfd   sp!, {r2-r11, lr}
    add     r0, r2, r3, lsl #12
    bx      lr

@ ---------------------------------------------------------------------------
@ void mix_out(const u32 *acc, u32 *outL, u32 *outR, int n)
@   n accumulators (a multiple of 4; each half kept 0x8000 up, so that no
@   borrow crosses between them) to signed bytes, both channels at once,
@   four samples a turn. A turn with a sample out of range is clipped first.
@ ---------------------------------------------------------------------------
    .global mix_out
    .type mix_out, %function
mix_out:
    stmfd   sp!, {r4-r9, lr}
    mov     r12, r3                 @ n
    mov     r3, #0xFF
    orr     r3, r3, r3, lsl #16     @ 0x00FF00FF
1:  ldmia   r0!, {r4, r5, r6, r7}
    eor     r8, r4, r4, lsl #1      @ bits 15 and 31: set when that half is in range
    eor     r9, r5, r5, lsl #1
    and     r8, r8, r9
    eor     r9, r6, r6, lsl #1
    and     r8, r8, r9
    eor     r9, r7, r7, lsl #1
    and     r8, r8, r9
    and     r8, r8, r8, lsl #16
    tst     r8, #0x80000000
    beq     3f
2:  and     r4, r3, r4, lsr #7
    and     r5, r3, r5, lsr #7
    and     r6, r3, r6, lsr #7
    and     r7, r3, r7, lsr #7
    orr     r4, r4, r5, lsl #8      @ R1 R0 L1 L0
    orr     r6, r6, r7, lsl #8      @ R3 R2 L3 L2
    mov     r8, r4, lsl #16
    mov     r8, r8, lsr #16
    orr     r8, r8, r6, lsl #16
    mov     r9, r6, lsr #16
    mov     r9, r9, lsl #16
    orr     r9, r9, r4, lsr #16
    str     r8, [r1], #4
    str     r9, [r2], #4
    subs    r12, r12, #4
    bne     1b
    ldmfd   sp!, {r4-r9, lr}
    bx      lr
3:  str     r12, [sp, #-4]!         @ clip the eight halves
    mov     r12, #4
4:  mov     r9, r4, lsr #16
    mov     r8, r4, lsl #16
    mov     r8, r8, lsr #16
    cmp     r8, #0xC000
    movhs   r8, #0xBF00
    orrhs   r8, r8, #0xFF
    cmp     r8, #0x4000
    movlo   r8, #0x4000
    cmp     r9, #0xC000
    movhs   r9, #0xBF00
    orrhs   r9, r9, #0xFF
    cmp     r9, #0x4000
    movlo   r9, #0x4000
    mov     r4, r5
    mov     r5, r6
    mov     r6, r7
    orr     r7, r8, r9, lsl #16
    subs    r12, r12, #1
    bne     4b
    ldr     r12, [sp], #4
    b       2b
