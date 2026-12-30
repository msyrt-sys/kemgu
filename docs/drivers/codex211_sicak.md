# Büyük boyda sıcak AArch64 blokları

Her tarafta dinamik komut sayısı en yüksek dört temel blok, dosya sırasıyla.
Yüzde paydası o programın kendi komutlarıdır. Satırlar aynı işi yapmak zorunda değildir.
Blok numaraları etiketlerden bağımsız, sıfırdan başlar.

## agac 20 

```text
C                                              KEMGU
B5 × 1048575 · 51.95%                          B0 × 524288 · 8.92%
umull x14, w8, w11                             sub sp, sp, #96
add x17, x0, x9                                stp x30, x25, [sp, #32]
add x9, x9, #20                                stp x24, x23, [sp, #48]
lsr x14, x14, #32                              stp x22, x21, [sp, #64]
sub w15, w8, w14                               stp x20, x19, [sp, #80]
add w14, w14, w15, lsr #1                      adrp x8, kdl.bos
add x15, x13, #2                               add x8, x8, :lo12:kdl.bos
add w13, w13, #1                               cmp x0, #0
cmp x15, x19                                   mov w21, w1
str w13, [x17, #4]                             mov x19, x0
mov x13, x15                                   mov x20, xzr
lsr w14, w14, #6                               csel x22, x8, x0, eq
cset w16, lo                                   mov w23, #20
cmp x10, x9                                    b .LBB0_2
strb w16, [x17]
msub w14, w14, w12, w8                         B14 × 1048575 · 16.56%
add w8, w8, #1                                 mov x9, sp
strb w16, [x17, #8]                            mov x19, sp
stp w15, w14, [x17, #12]                       sub x8, x9, #16
b.ne .LBB0_5                                   mov sp, x8
                                               ldur w8, [x9, #-12]
B8 × 524288 · 12.99%                           sturb w23, [x9, #-16]
stp x29, x30, [sp, #-64]!                      mov x9, sp
stp x24, x23, [sp, #16]                        sub x10, x9, #16
stp x22, x21, [sp, #32]                        mov sp, x10
stp x20, x19, [sp, #48]                        add w11, w28, #1
mov x29, sp                                    sturb w23, [x9, #-16]
mov w21, w1                                    cmp w11, w20
mov x20, x0                                    b.ge .LBB1_4
mov x19, xzr
mov w22, #20                                   B17 × 1048575 · 14.01%
b .LBB1_2                                      umull x11, w22, w24
                                               ldp w13, w14, [x21, #8]
B10 × 1048575 · 15.58%                         lsr x11, x11, #32
smaddl x8, w21, w22, x20                       cmp w13, w14
ldp w21, w24, [x8, #12]                        sub w12, w22, w11
ldrb w9, [x8]                                  add w11, w11, w12, lsr #1
ldrb w23, [x8, #8]                             ldr w12, [x10, #4]
sxtw x24, w24                                  ldrb w10, [x10]
cbz w9, .LBB1_1                                lsr w11, w11, #6
                                               msub w11, w11, w26, w22
B12 × 524288 · 7.79%                           b.hs .LBB1_8
mov x0, x19
ldp x20, x19, [sp, #48]                        B19 × 1048575 · 16.56%
ldp x22, x21, [sp, #32]                        ldr x14, [x21]
ldp x24, x23, [sp, #16]                        umaddl x14, w13, w27, x14
ldp x29, x30, [sp], #64                        add w13, w13, #1
ret                                            str w13, [x21, #8]
                                               strb w9, [x14]
                                               str w8, [x14, #4]
                                               strb w10, [x14, #8]
                                               stp w12, w11, [x14, #12]
                                               mov sp, x19
                                               subs w25, w25, #1
                                               add w22, w22, #1
                                               add w28, w28, #2
                                               b.ne .LBB1_2

```

## cisim 24000 

```text
C                                              KEMGU
B9 × 24000 · 1.40%                             B26 × 192000 · 2.66%
dup v31.2d, x14                                add x3, x3, #1
ldp q29, q28, [x21]                            add x27, x27, #8
ldp q30, q26, [x22]                            add x29, x29, #8
add w8, w8, #1                                 cmp x8, #8
ldp q25, q23, [x21, #32]                       add x4, x4, #8
cmp w8, w23                                    add x6, x6, #8
fmul v24.2d, v29.2d, v31.2d                    add x7, x7, #8
fmul v8.2d, v28.2d, v31.2d                     b.eq .LBB0_80
fmul v9.2d, v30.2d, v31.2d
fmul v10.2d, v26.2d, v31.2d                    B35 × 672000 · 2.33%
fmul v11.2d, v25.2d, v31.2d                    cmn x25, x9
fadd v5.2d, v5.2d, v24.2d                      b.eq .LBB0_173
ldp q27, q24, [x22, #32]
fadd v1.2d, v1.2d, v8.2d                       B36 × 672000 · 82.76%
fmul v8.2d, v23.2d, v31.2d                     lsl x19, x9, #3
fadd v16.2d, v16.2d, v9.2d                     ldr d4, [x26]
fadd v2.2d, v2.2d, v10.2d                      ldr d6, [x16]
fadd v4.2d, v4.2d, v11.2d                      add x9, x9, #1
fmul v9.2d, v27.2d, v31.2d                     ldr d5, [x7, x19]
fmul v31.2d, v24.2d, v31.2d                    ldr d7, [x6, x19]
fadd v3.2d, v3.2d, v8.2d                       add x2, x1, x9
stp q5, q1, [x19]                              cmp x2, #7
stp q16, q2, [x20]                             fsub d4, d4, d5
fadd v18.2d, v18.2d, v9.2d                     fsub d5, d6, d7
fadd v6.2d, v6.2d, v31.2d                      fmul d6, d4, d4
stp q4, q3, [x19, #32]                         fmul d7, d5, d5
stp q18, q6, [x20, #32]                        fadd d6, d6, d7
b.eq .LBB0_15                                  fadd d6, d6, d1
                                               fmul d7, d6, d2
B11 × 192000 · 3.19%                           fadd d7, d7, d3
add x15, x15, #1                               fmul d7, d7, d2
add x2, x2, #8                                 fdiv d16, d6, d7
add x1, x1, #8                                 fadd d7, d7, d16
cmp x15, #8                                    fmul d7, d7, d2
add x18, x18, #8                               fdiv d16, d6, d7
add x17, x17, #8                               fadd d7, d7, d16
add x16, x16, #8                               fmul d7, d7, d2
b.eq .LBB0_9                                   fdiv d16, d6, d7
                                               fadd d7, d7, d16
B13 × 168000 · 1.75%                           fmul d7, d7, d2
lsl x3, x15, #3                                fdiv d16, d6, d7
mov x4, xzr                                    fadd d7, d7, d16
ldr d23, [x19, x3]                             fmul d7, d7, d2
ldr d24, [x20, x3]                             fdiv d16, d6, d7
ldr d25, [x0, x3]                              fadd d7, d7, d16
                                               fmul d7, d7, d2
B14 × 672000 · 92.17%                          fdiv d16, d6, d7
lsl x5, x4, #3                                 fadd d7, d7, d16
ldr d31, [x21, x3]                             fmul d7, d7, d2
ldr d8, [x22, x3]                              fdiv d16, d6, d7
add x4, x4, #1                                 fadd d7, d7, d16
ldr d26, [x16, x5]                             fmul d7, d7, d2
ldr d27, [x17, x5]                             fdiv d16, d6, d7
add x6, x15, x4                                fadd d7, d7, d16
cmp x6, #7                                     fmul d7, d7, d2
fsub d26, d23, d26                             fdiv d16, d6, d7
fsub d27, d24, d27                             fadd d7, d7, d16
fmul d28, d26, d26                             ldr d16, [x28]
fmul d29, d27, d27                             fmul d7, d7, d2
fadd d28, d28, d29                             fmul d6, d6, d7
fadd d28, d28, d19                             ldr d7, [x4, x19]
fmul d29, d28, d20                             fmul d7, d4, d7
fadd d29, d29, d21                             fdiv d6, d0, d6
fmul d29, d29, d20                             fmul d7, d7, d6
fdiv d30, d28, d29                             fsub d7, d16, d7
fadd d29, d29, d30                             str d7, [x28]
fmul d29, d29, d20                             ldr d7, [x4, x19]
fdiv d30, d28, d29                             ldr d16, [x11, x30]
fadd d29, d29, d30                             fmul d7, d5, d7
fmul d29, d29, d20                             fmul d7, d7, d6
fdiv d30, d28, d29                             fsub d7, d16, d7
fadd d29, d29, d30                             str d7, [x11, x30]
fmul d29, d29, d20                             ldr d7, [x10, x30]
fdiv d30, d28, d29                             fmul d4, d4, d7
fadd d29, d29, d30                             ldr d7, [x29, x19]
fmul d29, d29, d20                             fmul d4, d4, d6
fdiv d30, d28, d29                             fadd d4, d7, d4
fadd d29, d29, d30                             str d4, [x29, x19]
fmul d29, d29, d20                             ldr d4, [x10, x30]
fdiv d30, d28, d29                             fmul d4, d5, d4
fadd d29, d29, d30                             ldr d5, [x27, x19]
fmul d29, d29, d20                             fmul d4, d4, d6
fdiv d30, d28, d29                             fadd d4, d5, d4
fadd d29, d29, d30                             str d4, [x27, x19]
fmul d29, d29, d20                             b.ne .LBB0_35
fdiv d30, d28, d29
fadd d29, d29, d30                             B86 × 24000 · 2.91%
fmul d29, d29, d20                             ldr d4, [x12]
fdiv d30, d28, d29                             ldr d5, [x14]
fadd d29, d29, d30                             fmul d4, d4, d0
fmul d29, d29, d20                             fadd d4, d5, d4
fmul d28, d28, d29                             str d4, [x14]
ldr d29, [x18, x5]                             ldr d4, [x11]
fmul d30, d26, d29                             ldr d5, [x13]
fmul d29, d27, d29                             fmul d4, d4, d0
fmul d26, d25, d26                             fadd d4, d5, d4
fmul d27, d25, d27                             str d4, [x13]
fdiv d28, d22, d28                             ldr d4, [x12, #8]
fmul d30, d30, d28                             ldr d5, [x14, #8]
fmul d29, d29, d28                             fmul d4, d4, d0
fmul d26, d26, d28                             fadd d4, d5, d4
fmul d27, d27, d28                             str d4, [x14, #8]
fsub d30, d31, d30                             ldr d4, [x11, #8]
fsub d29, d8, d29                              ldr d5, [x13, #8]
str d30, [x21, x3]                             fmul d4, d4, d0
str d29, [x22, x3]                             fadd d4, d5, d4
ldr d28, [x1, x5]                              str d4, [x13, #8]
ldr d29, [x2, x5]                              ldr d4, [x12, #16]
fadd d26, d28, d26                             ldr d5, [x14, #16]
fadd d27, d29, d27                             fmul d4, d4, d0
str d26, [x1, x5]                              fadd d4, d5, d4
str d27, [x2, x5]                              str d4, [x14, #16]
b.ne .LBB0_14                                  ldr d4, [x11, #16]
                                               ldr d5, [x13, #16]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x13, #16]
                                               ldr d4, [x12, #24]
                                               ldr d5, [x14, #24]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x14, #24]
                                               ldr d4, [x11, #24]
                                               ldr d5, [x13, #24]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x13, #24]
                                               ldr d4, [x12, #32]
                                               ldr d5, [x14, #32]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x14, #32]
                                               ldr d4, [x11, #32]
                                               ldr d5, [x13, #32]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x13, #32]
                                               ldr d4, [x12, #40]
                                               ldr d5, [x14, #40]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x14, #40]
                                               ldr d4, [x11, #40]
                                               ldr d5, [x13, #40]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x13, #40]
                                               ldr d4, [x12, #48]
                                               ldr d5, [x14, #48]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x14, #48]
                                               ldr d4, [x11, #48]
                                               ldr d5, [x13, #48]
                                               fmul d4, d4, d0
                                               fadd d4, d5, d4
                                               str d4, [x13, #48]

```

## dijkstra 131072 

```text
C                                              KEMGU
B19 × 2611318 · 14.82%                         B41 × 2611318 · 8.71%
sxtw x2, w1                                    add w8, w11, #1
add x18, x2, #1                                cmp w8, w9
cmp w18, w16                                   b.ge .LBB0_44
b.ge .LBB0_21
                                               B44 × 2611289 · 11.61%
B20 × 2611289 · 14.82%                         ldr w7, [x15, w8, uxtw #2]
ldr w3, [x21, x18, lsl #2]                     ldr w24, [x15, w11, uxtw #2]
ldr w2, [x21, x2, lsl #2]                      cmp w7, w24
cmp w3, w2                                     b.lt .LBB0_45
b.lt .LBB0_22
                                               B47 × 2611318 · 8.71%
B22 × 2611318 · 11.11%                         ldr w7, [x15, w8, uxtw #2]
ldr w2, [x21, w18, sxtw #2]                    cmp w7, w4
cmp w2, w15                                    b.ge .LBB0_51
b.ge .LBB0_31
                                               B49 × 2568820 · 22.84%
B23 × 2568820 · 32.79%                         ubfiz x10, x10, #2, #32
sbfiz x0, x0, #2, #32                          orr w11, w17, w8, lsl #1
orr w1, w8, w18, lsl #1                        str w7, [x15, x10]
mov w3, w18                                    cmp w11, w9
str w2, [x21, x0]                              ldr w7, [x14, w8, uxtw #2]
ldr w2, [x20, w3, sxtw #2]                     str w7, [x14, x10]
cmp w1, w16                                    mov w10, w8
str w2, [x20, x0]                              b.lt .LBB0_40
mov w0, w18
b.lt .LBB0_19

```

## fannkuch 9 

```text
C                                              KEMGU
B20 × 1911505 · 4.65%                          B49 × 4536603 · 7.15%
add w20, w20, #1                               cmp x24, x11
cbz x8, .LBB0_27                               b.eq .LBB0_112

B23 × 4536603 · 55.15%                         B50 × 4536603 · 10.72%
lsl x10, x8, #2                                add x12, x8, x9
lsl x11, x9, #2                                cmp x12, x24
add x9, x9, #1                                 b.hs .LBB0_113
sub x8, x8, #1
ldr w12, [x22, x10]                            B51 × 4536603 · 39.32%
cmp x9, x8                                     lsl x12, x9, #2
ldr w13, [x22, x11]                            lsl x13, x11, #2
str w12, [x22, x11]                            sub x9, x9, #1
str w13, [x22, x10]                            add x11, x11, #1
b.lt .LBB0_23                                  add x14, x9, x8
                                               ldr w15, [x10, x12]
B28 × 623529 · 6.06%                           ldr w16, [x23, x13]
sbfiz x8, x19, #2, #32                         cmp x11, x14
ldr w9, [x23, x8]                              str w15, [x23, x13]
str w24, [x21, x8]                             str w16, [x10, x12]
cmp w9, #2                                     b.lt .LBB0_49
cinc w19, w19, lt
subs w9, w9, #1                                B77 × 623529 · 4.91%
str w9, [x23, x8]                              mov w8, w28
b.gt .LBB0_9                                   ubfiz x8, x8, #2, #32
                                               str w21, [x26, x8]
B31 × 623529 · 6.06%                           ldr w9, [x22, x8]
mov w8, w19                                    sub w9, w9, #1
add x1, x21, #4                                str w9, [x22, x8]
mov x0, x21                                    cmp w9, #1
ubfiz x2, x8, #2, #32                          cinc w28, w28, lt
bl memmove                                     cmp w9, #0
mvni v4.4s, #7                                 b.gt .LBB0_23
mvni v3.4s, #3
b .LBB0_28

```

## floyd 320 

```text
C                                              KEMGU
B15 × 8166400 · 22.12%                         B30 × 8166400 · 21.50%
subs x4, x4, #4                                subs x15, x15, #4
add x2, x2, #16                                add x1, x1, #16
add x3, x3, #16                                add x30, x30, #16
b.eq .LBB0_29                                  b.eq .LBB0_39

B16 × 8166400 · 38.71%                         B31 × 8166400 · 37.62%
ldr q1, [x3]                                   ldr q3, [x30]
ldr q2, [x2]                                   ldr q4, [x1]
add v1.4s, v1.4s, v0.4s                        add v3.4s, v3.4s, v2.4s
cmgt v2.4s, v2.4s, v1.4s                       cmgt v4.4s, v4.4s, v3.4s
xtn v2.4h, v2.4s                               xtn v4.4h, v4.4s
umov w5, v2.h[0]                               umov w13, v4.h[0]
tbz w5, #0, .LBB0_20                           tbz w13, #0, .LBB0_35

B21 × 7895438 · 10.69%                         B36 × 7895438 · 10.39%
umov w5, v2.h[1]                               umov w13, v4.h[1]
tbz w5, #0, .LBB0_18                           tbz w13, #0, .LBB0_33

B23 × 7896472 · 10.69%                         B38 × 7896472 · 10.39%
umov w5, v2.h[3]                               umov w13, v4.h[3]
tbz w5, #0, .LBB0_15                           tbz w13, #0, .LBB0_30

```

## isi 512 

```text
C                                              KEMGU
B8 × 131072 · 1.73%                            B7 × 5181600 · 93.69%
umull x16, w9, w13                             ldur q2, [x10, #-8]
subs x15, x15, #2                              ldur q3, [x10, #8]
umull x17, w12, w13                            add x28, x10, x23
lsr x16, x16, #38                              ldur q4, [x10, #24]
lsr x17, x17, #38                              subs x27, x27, #4
msub w16, w16, w14, w9                         fadd v2.2d, v2.2d, v3.2d
add w9, w9, #2                                 fadd v3.2d, v3.2d, v4.2d
msub w17, w17, w14, w12                        ldp q4, q5, [x28, #-16]
add w12, w12, #2                               add x28, x10, x17
scvtf d0, w16                                  add x10, x10, #32
scvtf d1, w17                                  fadd v2.2d, v2.2d, v4.2d
stp d0, d1, [x10, #-8]                         fadd v3.2d, v3.2d, v5.2d
add x10, x10, #16                              ldp q4, q5, [x28]
stp d0, d1, [x11, #-8]                         fadd v2.2d, v2.2d, v4.2d
add x11, x11, #16                              fadd v3.2d, v3.2d, v5.2d
b.ne .LBB0_8                                   fmul v2.2d, v2.2d, v0.2d
                                               fmul v3.2d, v3.2d, v0.2d
B20 × 2590800 · 47.15%                         stp q2, q3, [x9, #-16]
add x27, x14, x25                              add x9, x9, #32
subs x26, x26, #4                              b.ne .LBB0_7
ldp q2, q3, [x27]
ldr q4, [x27, #32]                             B10 × 81600 · 0.96%
add x27, x19, x25                              ldur d2, [x27, #-8]
ldur q5, [x27, #24]                            ldr d3, [x10, #8]!
fadd v2.2d, v2.2d, v3.2d                       add w8, w8, #1
fadd v3.2d, v3.2d, v4.2d                       fadd d2, d2, d3
ldur q4, [x27, #8]                             ldr d3, [x27, x7]
add x27, x17, x25                              cmp w6, w8
fadd v2.2d, v2.2d, v4.2d                       fadd d2, d2, d3
fadd v3.2d, v3.2d, v5.2d                       ldr d3, [x27, x16, lsl #3]
ldur q4, [x27, #8]                             mov x27, x10
ldur q5, [x27, #24]                            fadd d2, d2, d3
add x27, x16, x25                              fmul d2, d2, d1
add x25, x25, #32                              str d2, [x9], #8
fadd v2.2d, v2.2d, v4.2d                       b.ne .LBB0_10
fadd v3.2d, v3.2d, v5.2d
fmul v2.2d, v2.2d, v0.2d                       B56 × 131072 · 2.49%
fmul v3.2d, v3.2d, v0.2d                       umull x17, w11, w15
stp q2, q3, [x27, #-16]                        ldp d4, d2, [x12, #-8]
b.ne .LBB0_20                                  umull x18, w14, w15
                                               add x12, x12, #16
B30 × 2590800 · 47.15%                         subs x16, x16, #2
add x27, x15, x25                              add w11, w11, #2
subs x26, x26, #4                              lsr x17, x17, #36
ldp q2, q3, [x27]                              lsr x18, x18, #36
ldr q4, [x27, #32]                             add w17, w17, w17, lsl #4
add x27, x20, x25                              sub w17, w14, w17
ldur q5, [x27, #24]                            add w14, w14, #2
fadd v2.2d, v2.2d, v3.2d                       scvtf d1, w17
fadd v3.2d, v3.2d, v4.2d                       add w17, w18, w18, lsl #4
ldur q4, [x27, #8]                             sub w17, w13, w17
add x27, x1, x25                               add w13, w13, #2
fadd v2.2d, v2.2d, v4.2d                       scvtf d3, w17
fadd v3.2d, v3.2d, v5.2d                       fmul d1, d4, d1
ldur q4, [x27, #8]                             fmul d2, d2, d3
ldur q5, [x27, #24]                            fadd d0, d0, d1
add x27, x0, x25                               fadd d0, d0, d2
add x25, x25, #32                              b.ne .LBB1_18
fadd v2.2d, v2.2d, v4.2d
fadd v3.2d, v3.2d, v5.2d                       B62 × 131072 · 1.42%
fmul v2.2d, v2.2d, v0.2d                       umull v4.2d, v3.2s, v0.2s
fmul v3.2d, v3.2d, v0.2d                       add v5.2s, v3.2s, v2.2s
stp q2, q3, [x27, #-16]                        subs x16, x16, #2
b.ne .LBB0_29                                  ushr v4.2d, v4.2d, #38
                                               xtn v4.2s, v4.2d
B38 × 131072 · 2.28%                           mls v3.2s, v4.2s, v1.2s
umull x15, w9, w13                             sshll v3.2d, v3.2s, #0
ldp d4, d2, [x10, #-8]                         scvtf v3.2d, v3.2d
umull x16, w12, w13                            str q3, [x14], #16
add x10, x10, #16                              str q3, [x13], #16
subs x14, x14, #2                              fmov d3, d5
add w9, w9, #2                                 b.ne .LBB1_24
lsr x15, x15, #36
lsr x16, x16, #36
add w15, w15, w15, lsl #4
sub w15, w12, w15
add w12, w12, #2
scvtf d1, w15
add w15, w16, w16, lsl #4
sub w15, w11, w15
add w11, w11, #2
scvtf d3, w15
fmul d1, d4, d1
fmul d2, d2, d3
fadd d0, d0, d1
fadd d0, d0, d2
b.ne .LBB0_36

```

## lu 448 

```text
C                                              KEMGU
B7 × 100352 · 2.33%                            B7 × 100352 · 2.28%
umull x14, w9, w12                             umull x17, w9, w15
add w15, w10, #1                               add w18, w10, #1
sdiv w16, w15, w19                             udiv w0, w18, w20
lsr x14, x14, #38                              lsr x17, x17, #38
msub w14, w14, w13, w9                         msub w17, w17, w16, w9
add w9, w9, #62                                add w9, w9, #62
scvtf d3, w14                                  scvtf d3, w17
umull x14, w11, w12                            umull x17, w14, w15
msub w15, w16, w19, w15                        msub w18, w0, w20, w18
lsr x14, x14, #38                              lsr x17, x17, #38
fdiv d3, d3, d1                                fdiv d3, d3, d1
msub w14, w14, w13, w11                        msub w17, w17, w16, w14
add w11, w11, #62                              add w14, w14, #62
scvtf d4, w14                                  scvtf d4, w17
sdiv w14, w10, w19                             udiv w17, w10, w20
msub w17, w14, w19, w10                        msub w2, w17, w20, w10
cmp w14, w17                                   cmp w17, w2
add x14, x0, x10, lsl #3                       add x17, x13, x10, lsl #3
add x10, x10, #2                               add x10, x10, #2
fcsel d5, d0, d2, eq                           fcsel d5, d0, d2, eq
cmp w16, w15                                   cmp w0, w18
fcsel d6, d0, d2, eq                           fcsel d6, d0, d2, eq
cmp x8, x10                                    cmp x8, x10
fdiv d4, d4, d1                                fdiv d4, d4, d1
fadd d3, d5, d3                                fadd d3, d3, d5
fadd d4, d6, d4                                fadd d4, d4, d6
stp d3, d4, [x14]                              stp d3, d4, [x17]
b.ne .LBB0_7                                   b.ne .LBB0_7

B20 × 7430192 · 92.57%                         B23 × 100128 · 1.62%
add x20, x28, x18                              mov w9, w26
subs x30, x30, #4                              mul w10, w17, w20
ldur q1, [x20, #8]                             cmp x30, x9
ldur q2, [x20, #24]                            mul w5, w22, w20
add x20, x28, x27                              csel x9, x30, x9, lo
ldur q3, [x20, #8]                             cmp x9, x16
ldur q4, [x20, #24]                            sub w15, w13, w10
add x28, x28, #32                              csel x21, x9, x16, lo
fmul v1.2d, v1.2d, v0.d[0]                     cmp x23, x15
fmul v2.2d, v2.2d, v0.d[0]                     csel x9, x23, x15, lo
fsub v1.2d, v3.2d, v1.2d                       sub w15, w19, w10
fsub v2.2d, v4.2d, v2.2d                       cmp x9, x2
stur q1, [x20, #8]                             csel x24, x9, x2, lo
stur q2, [x20, #24]                            cmp x23, x15
b.ne .LBB0_20                                  add w9, w5, w7
                                               csel x15, x23, x15, lo
B23 × 150752 · 0.88%                           cmp x15, x0
ldr d1, [x28], #8                              csel x15, x15, x0, lo
ldr d2, [x30]                                  cmp w9, w1
subs x27, x27, #1                              b.hs .LBB0_59
fmul d1, d0, d1
fsub d1, d2, d1                                B30 × 7430192 · 90.44%
str d1, [x30], #8                              add x12, x10, x18
b.ne .LBB0_23                                  subs x15, x15, #4
                                               ldur q1, [x12, #8]
B28 × 100352 · 1.75%                           ldur q2, [x12, #24]
umull x15, w9, w13                             add x12, x10, x9
ldp d4, d2, [x10, #-8]                         ldur q3, [x12, #8]
umull x16, w12, w13                            ldur q4, [x12, #24]
add x10, x10, #16                              add x10, x10, #32
subs x14, x14, #2                              fmul v1.2d, v1.2d, v0.d[0]
add w9, w9, #2                                 fmul v2.2d, v2.2d, v0.d[0]
lsr x15, x15, #36                              fsub v1.2d, v3.2d, v1.2d
lsr x16, x16, #36                              fsub v2.2d, v4.2d, v2.2d
add w15, w15, w15, lsl #4                      stur q1, [x12, #8]
sub w15, w12, w15                              stur q2, [x12, #24]
add w12, w12, #2                               b.ne .LBB0_29
scvtf d1, w15
add w15, w16, w16, lsl #4                      B76 × 100352 · 1.71%
sub w15, w11, w15                              umull x17, w10, w15
add w11, w11, #2                               ldp d4, d2, [x12, #-8]
scvtf d3, w15                                  umull x18, w14, w15
fmul d1, d4, d1                                add x12, x12, #16
fmul d2, d2, d3                                subs x16, x16, #2
fadd d0, d0, d1                                add w10, w10, #2
fadd d0, d0, d2                                lsr x17, x17, #36
b.ne .LBB0_27                                  lsr x18, x18, #36
                                               add w17, w17, w17, lsl #4
                                               sub w17, w14, w17
                                               add w14, w14, #2
                                               scvtf d1, w17
                                               add w17, w18, w18, lsl #4
                                               sub w17, w13, w17
                                               add w13, w13, #2
                                               scvtf d3, w17
                                               fmul d1, d4, d1
                                               fmul d2, d2, d3
                                               fadd d0, d0, d1
                                               fadd d0, d0, d2
                                               b.ne .LBB0_71

```

## lz77 1048576 

```text
C                                              KEMGU
B9 × 524288 · 24.79%                           B10 × 1048576 · 25.36%
and x3, x10, #0xffffffff                       umull x3, w12, w17
umulh x5, x12, x15                             add w9, w9, #1
and x6, x12, #0xffffffff                       sub w2, w2, #1
add x12, x12, #2                               umull x4, w12, w15
umull x4, w3, w1                               add w8, w8, #1
umull x23, w3, w13                             lsr x3, x3, #32
umull x3, w3, w18                              lsr x4, x4, #39
lsr x4, x4, #32                                sub w5, w12, w3
umull x7, w6, w13                              add w3, w3, w5, lsr #1
lsr x5, x5, #6                                 umull x5, w12, w0
umull x6, w6, w18                              msub w4, w4, w16, w12
lsr x23, x23, #36                              add w12, w12, #1
sub w24, w10, w4                               lsr w3, w3, #6
lsr x3, x3, #39                                lsr x5, x5, #36
madd w5, w5, w16, w17                          madd w3, w3, w18, w11
add w4, w4, w24, lsr #1                        sub w11, w11, #1
lsr x7, x7, #36                                msub w5, w5, w1, w10
msub w23, w23, w14, w9                         add w10, w10, #7
lsr x6, x6, #39                                cmp w3, #0
madd w3, w3, w0, w10                           csel w3, w4, w5, eq
add w9, w9, #14                                strb w3, [x14], #1
lsr w4, w4, #6                                 strb wzr, [x13], #1
msub w7, w7, w14, w11                          cbnz w2, .LBB0_10
add w11, w11, #14
madd w6, w6, w0, w10                           B18 × 1774835 · 13.06%
madd w4, w4, w2, w10                           cmp w14, w27
cmp w4, #0                                     sub x8, x8, #1
add x4, x20, x10                               csel w29, w13, w29, gt
csel w3, w3, w23, eq                           csel w27, w14, w27, gt
cmp w5, w10                                    cmp w13, w11
add x10, x10, #2                               add w13, w13, #1
csinc w5, w7, w6, ne                           b.eq .LBB0_36
cmp x8, x10
strb w3, [x4]                                  B22 × 3075250 · 9.70%
strb w5, [x4, #1]                              add x15, x8, x14
b.ne .LBB0_9                                   cmp w15, w20
                                               b.hs .LBB0_78
B18 × 1774835 · 16.32%
cmp w1, w12                                    B23 × 3075250 · 12.93%
sub x17, x17, #1                               ldrb w16, [x12, x14]
csel w13, w0, w13, gt                          ldrb w15, [x25, w15, uxtw]
add x0, x0, #1                                 cmp w16, w15
csel w12, w1, w12, gt                          b.ne .LBB0_18
cmp x0, x16
b.eq .LBB0_23

B21 × 3075250 · 16.16%
ldrb w2, [x18, x1]
ldrb w3, [x17, x1]
cmp w2, w3
b.ne .LBB0_18

B48 × 1048576 · 8.26%
and x13, x8, #0xffffffff
umull x13, w13, w10
lsr x13, x13, #35
msub w13, w13, w11, w9
umaddl x23, w12, w13, x23
b .LBB0_45

```

## mandelbrot 1024 

```text
C                                              KEMGU
B7 × 1048576 · 2.60%                           B6 × 1048576 · 2.60%
umull x13, w11, w9                             umull x14, w12, w10
fadd d16, d16, d6                              fadd d16, d16, d6
lsr x13, x13, #36                              lsr x14, x14, #36
msub w13, w13, w10, w11                        msub w14, w14, w11, w12
add w11, w11, #1                               add w12, w12, #1
cmp w11, w0                                    cmp w12, w0
add w13, w13, #1                               add w14, w14, #1
madd x1, x12, x13, x1                          madd x8, x13, x14, x8
b.eq .LBB0_5                                   b.eq .LBB0_4

B8 × 1048576 · 1.73%                           B7 × 1048576 · 1.73%
fmul d17, d16, d3                              fmul d17, d16, d3
movi d18, #0000000000000000                    movi d18, #0000000000000000
movi d19, #0000000000000000                    movi d19, #0000000000000000
mov x12, xzr                                   mov x13, xzr
fdiv d17, d17, d0                              fdiv d17, d17, d0
fadd d17, d17, d4                              fadd d17, d17, d4

B9 × 27157420 · 37.42%                         B8 × 27157420 · 37.42%
fmul d20, d19, d19                             fmul d20, d19, d19
fmul d21, d18, d18                             fmul d21, d18, d18
fadd d22, d21, d20                             fadd d22, d21, d20
fcmp d22, d5                                   fcmp d22, d5
b.hi .LBB0_7                                   b.hi .LBB0_6

B10 × 26381169 · 58.16%                        B9 × 26381169 · 58.16%
fadd d19, d19, d19                             fadd d19, d19, d19
fsub d20, d20, d21                             fsub d20, d20, d21
add x12, x12, #1                               add x13, x13, #1
cmp x12, #80                                   cmp x13, #80
fmul d18, d18, d19                             fmul d18, d18, d19
fadd d19, d17, d20                             fadd d19, d17, d20
fadd d18, d7, d18                              fadd d18, d7, d18
b.ne .LBB0_9                                   b.ne .LBB0_8

```

## nukleotit 1048576 

```text
C                                              KEMGU
B6 × 1048568 · 15.00%                          B21 × 1048576 · 9.92%
lsl x14, x14, #2                               add w12, w12, #1
ldr w15, [x20, x14]                            mov w18, w17
str w13, [x19, x14]                            cmp w12, w22
add w15, w15, #1                               b.eq .LBB0_28
str w15, [x20, x14]
                                               B22 × 1048576 · 27.27%
B7 × 1048576 · 12.00%                          mul x16, x16, x13
add w8, w8, #1                                 cmp w12, #8
mov w14, w13                                   umulh x17, x16, x14
cmp w8, w21                                    sub x0, x16, x17
b.eq .LBB0_11                                  add x17, x17, x0, lsr #1
                                               lsr x17, x17, #30
B8 × 1048576 · 32.99%                          sub x17, x17, x17, lsl #31
mul x12, x12, x9                               add x16, x16, x17
cmp w8, #8                                     and w17, w16, #0x3
umulh x13, x12, x10                            bfi w17, w18, #2, #16
sub x15, x12, x13                              b.lo .LBB0_21
add x13, x13, x15, lsr #1
lsr x13, x13, #30                              B23 × 1048568 · 14.88%
sub x13, x13, x13, lsl #31                     mul w0, w17, w15
add x12, x12, x13                              ubfiz w18, w18, #2, #16
and w13, w12, #0x3                             and w0, w0, #0x7ffff
bfi w13, w14, #2, #16                          eor w1, w0, w18, lsr #7
b.lo .LBB0_7                                   cmp w1, w11
                                               b.hs .LBB0_27
B9 × 1048568 · 23.99%
mul w15, w13, w11                              B24 × 1370959 · 12.97%
ubfiz w14, w14, #2, #16                        ldr w18, [x9, w1, uxtw #2]
and w15, w15, #0x7ffff                         mov w1, w1
eor w14, w15, w14, lsr #7                      cmn w18, #1
ldr w15, [x19, w14, uxtw #2]                   b.eq .LBB0_19
cmn w15, #1
ccmp w15, w13, #4, ne
b.eq .LBB0_6

```

## sanal 65536 

```text
C                                              KEMGU
B12 × 15138816 · 24.02%                        B15 × 15138816 · 21.45%
cmp w10, #257                                  cmp w10, #257
and w9, w9, #0xfffff                           and w9, w9, #0xfffff
mov w12, w10                                   mov w1, w10
b.ge .LBB0_8                                   b.ge .LBB0_11

B13 × 15138816 · 36.04%                        B16 × 15138816 · 10.72%
ldr w10, [x0, w12, sxtw #2]                    cmp w25, w1
and w13, w10, #0x7                             b.ls .LBB0_59
asr w11, w10, #3
add w10, w12, #1                               B17 × 15138816 · 32.17%
cmp w13, #2                                    ldr w10, [x23, w1, uxtw #2]
b.le .LBB0_18                                  and w12, w10, #0x7
                                               asr w11, w10, #3
B14 × 9830400 · 7.80%                          add w10, w1, #1
cmp w13, #4                                    cmp w12, #2
b.gt .LBB0_22                                  b.le .LBB0_22

B22 × 5636096 · 4.47%                          B18 × 9830400 · 6.96%
cmp w13, #5                                    cmp w12, #4
b.eq .LBB0_10                                  b.gt .LBB0_26

```

## sozcuk 4194304 

```text
C                                              KEMGU
B4 × 1 · 0.00%                                 B3 × 1 · 0.00%
mov w12, #32881                                mov x20, x0
mov w14, #40330                                bl kdl_bolge_olustur
mov w16, #28087                                mov w1, #1
mov w17, #18725                                mov x19, x0
mov w1, #5807                                  bl kdl_dizi_olustur
mov w2, #37331                                 mov x21, x0
mov x8, xzr                                    mov x0, x19
mov w10, #41                                   mov w2, w20
mov w9, #251                                   mov x1, x21
mov w11, #17                                   bl kdl_dizi_kapasite_ayarla
movk w12, #32775, lsl #16                      ldr w8, [x21, #16]
mov w13, #65521                                cmp w8, #1
movk w14, #2520, lsl #16                       b.ne .LBB0_19
mov w15, #26
movk w16, #46811, lsl #16                      B5 × 1 · 0.00%
movk w17, #9362, lsl #16                       and x10, x8, #0xffffffff
mov w18, #32                                   ldr x8, [x21]
movk w1, #24887, lsl #16                       mov w14, #32881
movk w2, #829, lsl #16                         mov w17, #40330
mov w3, #10                                    mov w0, #28087
                                               mov w1, #18725
B5 × 4194304 · 63.72%                          mov w3, #5807
madd w10, w10, w9, w11                         mov w4, #37331
umull x4, w10, w12                             mov x9, xzr
lsr x4, x4, #47                                mov w11, #41
msub w10, w4, w13, w10                         mov w12, #251
umull x4, w10, w14                             mov w13, #17
mul w5, w10, w16                               movk w14, #32775, lsl #16
mul w6, w10, w1                                mov w15, #65521
lsr x4, x4, #32                                add x16, x8, x10
cmp w5, w17                                    movk w17, #2520, lsl #16
msub w4, w4, w15, w10                          mov w18, #26
add w4, w4, #97                                movk w0, #46811, lsl #16
csel w4, w18, w4, lo                           movk w1, #9362, lsl #16
cmp w6, w2                                     mov w2, #32
csel w4, w3, w4, lo                            movk w3, #24887, lsl #16
strb w4, [x0, x8]                              movk w4, #829, lsl #16
add x8, x8, #1                                 mov w5, #10
cmp x19, x8
b.ne .LBB0_5                                   B6 × 4194304 · 63.72%
                                               madd w11, w11, w12, w13
B8 × 1 · 0.00%                                 umull x6, w11, w14
movi v16.2s, #1                                lsr x6, x6, #47
movi v0.2d, #0000000000000000                  msub w11, w6, w15, w11
mov w8, #1                                     umull x6, w11, w17
movi v1.2s, #33                                mul w7, w11, w0
movi v2.2d, #0x000000000000ff                  mul w22, w11, w3
add x9, x0, #2                                 lsr x6, x6, #32
movi v5.2d, #0000000000000000                  cmp w7, w1
movi v3.2d, #0000000000000000                  msub w6, w6, w18, w11
movi v4.2d, #0000000000000000                  add w6, w6, #97
dup v6.2d, x8                                  csel w6, w2, w6, lo
and x8, x19, #0x1fffffc                        cmp w22, w4
mov x10, x8                                    csel w6, w5, w6, lo
                                               strb w6, [x16, x9]
B9 × 1048576 · 36.28%                          add x9, x9, #1
ldurb w11, [x9, #-2]                           cmp w20, w9
ldurb w12, [x9, #-1]                           b.ne .LBB0_6
subs x10, x10, #4
fmov s17, w11                                  B12 × 1048576 · 36.28%
ldrb w11, [x9]                                 ldurb w12, [x10, #-2]
fmov s7, w11                                   ldurb w13, [x10, #-1]
mov v17.s[1], w12                              subs x11, x11, #4
ldrb w12, [x9, #1]                             fmov s17, w12
add x9, x9, #4                                 ldrb w12, [x10]
mov v7.s[1], w12                               fmov s7, w12
cmhi v18.2s, v1.2s, v17.2s                     mov v17.s[1], w13
cmhs v22.2s, v17.2s, v1.2s                     ldrb w13, [x10, #1]
ushll v17.2d, v17.2s, #0                       add x10, x10, #4
cmhi v19.2s, v1.2s, v7.2s                      mov v7.s[1], w13
cmhs v23.2s, v7.2s, v1.2s                      cmhi v18.2s, v1.2s, v17.2s
ext v16.8b, v16.8b, v18.8b, #4                 cmhs v22.2s, v17.2s, v1.2s
ext v21.8b, v18.8b, v19.8b, #4                 ushll v17.2d, v17.2s, #0
sshll v18.2d, v18.2s, #0                       cmhi v19.2s, v1.2s, v7.2s
ushll v20.2d, v16.2s, #0                       cmhs v23.2s, v7.2s, v1.2s
and v16.8b, v16.8b, v22.8b                     ext v16.8b, v16.8b, v18.8b, #4
sshll v22.2d, v19.2s, #0                       ext v21.8b, v18.8b, v19.8b, #4
and v24.8b, v7.8b, v21.8b                      sshll v18.2d, v18.2s, #0
and v21.8b, v21.8b, v23.8b                     ushll v20.2d, v16.2s, #0
shl v20.2d, v20.2d, #63                        and v16.8b, v16.8b, v22.8b
ushll v16.2d, v16.2s, #0                       sshll v22.2d, v19.2s, #0
cmlt v20.2d, v20.2d, #0                        and v24.8b, v7.8b, v21.8b
and v16.16b, v16.16b, v6.16b                   and v21.8b, v21.8b, v23.8b
and v17.16b, v17.16b, v20.16b                  shl v20.2d, v20.2d, #63
ushll v20.2d, v24.2s, #0                       ushll v16.2d, v16.2s, #0
add v3.2d, v3.2d, v16.2d                       cmlt v20.2d, v20.2d, #0
fmov d16, d19                                  and v16.16b, v16.16b, v6.16b
bic v17.16b, v17.16b, v18.16b                  and v17.16b, v17.16b, v20.16b
bic v18.16b, v20.16b, v22.16b                  ushll v20.2d, v24.2s, #0
ushll v20.2d, v21.2s, #0                       add v3.2d, v3.2d, v16.2d
and v20.16b, v20.16b, v6.16b                   fmov d16, d19
and v17.16b, v17.16b, v2.16b                   bic v17.16b, v17.16b, v18.16b
and v18.16b, v18.16b, v2.16b                   bic v18.16b, v20.16b, v22.16b
add v4.2d, v4.2d, v20.2d                       ushll v20.2d, v21.2s, #0
add v0.2d, v17.2d, v0.2d                       and v20.16b, v20.16b, v6.16b
add v5.2d, v18.2d, v5.2d                       and v17.16b, v17.16b, v2.16b
b.ne .LBB0_9                                   and v18.16b, v18.16b, v2.16b
                                               add v4.2d, v4.2d, v20.2d
                                               add v0.2d, v17.2d, v0.2d
                                               add v5.2d, v18.2d, v5.2d
                                               b.ne .LBB0_12

```

## spektral 1024 

```text
C                                              KEMGU
B18 × 10240 · 0.06%                            B6 × 10240 · 0.04%
add w15, w13, #1                               dup v16.2s, w14
dup v16.2s, w14                                movi d7, #0000000000000000
movi d6, #0000000000000000                     mov x9, x13
dup v7.2s, w15                                 fmov d19, d5
fmov d19, d4                                   dup v17.2d, x14
mov x15, x10                                   mov x16, x15
dup v17.2d, x13                                mov v18.16b, v6.16b
mov v18.16b, v5.16b
mov x16, x11                                   B7 × 2621440 · 51.40%
                                               add v20.2d, v18.2d, v17.2d
B19 × 2621440 · 49.06%                         add v21.2s, v19.2s, v16.2s
add v20.2d, v18.2d, v17.2d                     subs x9, x9, #4
add v21.2s, v7.2s, v19.2s                      xtn v23.2s, v18.2d
subs x15, x15, #4                              add v18.2d, v18.2d, v4.2d
fmov d23, d16                                  add v19.2s, v19.2s, v3.2s
add v19.2s, v19.2s, v2.2s                      add v22.2s, v21.2s, v0.2s
xtn v20.2s, v20.2d                             add v21.2s, v21.2s, v1.2s
mul v22.2s, v21.2s, v20.2s                     xtn v20.2s, v20.2d
add v21.2s, v21.2s, v0.2s                      mvn v24.8b, v23.8b
add v20.2s, v20.2s, v0.2s                      mul v22.2s, v22.2s, v20.2s
mul v20.2s, v21.2s, v20.2s                     add v20.2s, v20.2s, v2.2s
usra v23.2s, v22.2s, #1                        mul v20.2s, v21.2s, v20.2s
sshll v22.2d, v23.2s, #0                       usra v22.2s, v22.2s, #31
ldp q23, q21, [x16, #-16]                      usra v20.2s, v20.2s, #31
add x16, x16, #32                              sshr v22.2s, v22.2s, #1
scvtf v22.2d, v22.2d                           sub v21.2s, v22.2s, v24.2s
fdiv v22.2d, v23.2d, v22.2d                    ldp q22, q24, [x16, #-16]
fmov d23, d16                                  ssra v23.2s, v20.2s, #1
usra v23.2s, v20.2s, #1                        add x16, x16, #32
sshll v20.2d, v23.2s, #0                       sshll v21.2d, v21.2s, #0
scvtf v20.2d, v20.2d                           scvtf v21.2d, v21.2d
fdiv v20.2d, v21.2d, v20.2d                    add v20.2s, v23.2s, v1.2s
mov d21, v22.d[1]                              fdiv v21.2d, v22.2d, v21.2d
fadd d6, d6, d22                               sshll v20.2d, v20.2s, #0
fadd d6, d6, d21                               scvtf v20.2d, v20.2d
mov d21, v20.d[1]                              fdiv v20.2d, v24.2d, v20.2d
fadd d6, d6, d20                               mov d22, v21.d[1]
dup v20.2d, x9                                 fadd d7, d7, d21
add v18.2d, v18.2d, v20.2d                     fadd d7, d7, d22
fadd d6, d6, d21                               mov d21, v20.d[1]
b.ne .LBB0_19                                  fadd d7, d7, d20
                                               fadd d7, d7, d21
B27 × 10240 · 0.05%                            b.ne .LBB0_7
add w16, w13, #1
movi d6, #0000000000000000                     B19 × 10240 · 0.05%
fmov d18, d4                                   dup v16.2s, w9
dup v7.2s, w16                                 dup v17.2s, w15
dup v16.2d, x13                                mov x16, x13
mov x16, x10                                   movi d7, #0000000000000000
mov v17.16b, v5.16b                            fmov d20, d5
mov x17, x12                                   mov x17, x14
                                               dup v18.2d, x9
B28 × 2621440 · 50.69%                         mov v19.16b, v6.16b
add v19.2d, v17.2d, v16.2d
add v20.2s, v7.2s, v18.2s                      B20 × 2621440 · 48.37%
subs x16, x16, #4                              add v21.2d, v19.2d, v18.2d
xtn v21.2s, v17.2d                             add v22.2s, v20.2s, v16.2s
add v17.2d, v17.2d, v3.2d                      subs x16, x16, #4
add v18.2s, v18.2s, v2.2s                      fmov d24, d17
xtn v19.2s, v19.2d                             add v19.2d, v19.2d, v4.2d
mvn v23.8b, v21.8b                             add v20.2s, v20.2s, v3.2s
mul v22.2s, v20.2s, v19.2s                     add v23.2s, v22.2s, v0.2s
add v20.2s, v20.2s, v0.2s                      add v22.2s, v22.2s, v1.2s
add v19.2s, v19.2s, v0.2s                      xtn v21.2s, v21.2d
mul v19.2s, v20.2s, v19.2s                     mul v23.2s, v23.2s, v21.2s
ushr v22.2s, v22.2s, #1                        add v21.2s, v21.2s, v2.2s
sub v22.2s, v22.2s, v23.2s                     mul v21.2s, v22.2s, v21.2s
ldp q20, q23, [x17, #-16]                      usra v23.2s, v23.2s, #31
usra v21.2s, v19.2s, #1                        usra v21.2s, v21.2s, #31
add x17, x17, #32                              ssra v24.2s, v23.2s, #1
sshll v22.2d, v22.2s, #0                       sshll v22.2d, v24.2s, #0
scvtf v22.2d, v22.2d                           ldp q23, q24, [x17, #-16]
add v19.2s, v21.2s, v1.2s                      add x17, x17, #32
fdiv v20.2d, v20.2d, v22.2d                    scvtf v22.2d, v22.2d
sshll v19.2d, v19.2s, #0                       fdiv v22.2d, v23.2d, v22.2d
scvtf v19.2d, v19.2d                           fmov d23, d17
fdiv v19.2d, v23.2d, v19.2d                    ssra v23.2s, v21.2s, #1
mov d21, v20.d[1]                              sshll v21.2d, v23.2s, #0
fadd d6, d6, d20                               scvtf v21.2d, v21.2d
fadd d6, d6, d21                               fdiv v21.2d, v24.2d, v21.2d
mov d20, v19.d[1]                              mov d23, v22.d[1]
fadd d6, d6, d19                               fadd d7, d7, d22
fadd d6, d6, d20                               fadd d7, d7, d23
b.ne .LBB0_27                                  mov d22, v21.d[1]
                                               fadd d7, d7, d21
                                               fadd d7, d7, d22
                                               b.ne .LBB0_18

```

## ters 4194304 

```text
C                                              KEMGU
B5 × 4194304 · 53.14%                          B6 × 4194304 · 47.52%
madd w10, w10, w9, w11                         madd w12, w12, w13, w22
umull x14, w10, w12                            umull x16, w12, w14
lsr x14, x14, #47                              lsr x16, x16, #47
msub w10, w14, w13, w10                        msub w12, w16, w15, w12
and w14, w10, #0x3                             and w16, w12, #0x3
strb w14, [x0, x8]                             strb w16, [x11, x8]
add x8, x8, #1                                 add x8, x8, #1
cmp x19, x8                                    cmp w20, w8
b.ne .LBB0_5                                   b.ne .LBB0_6

B9 × 2097152 · 29.52%                          B18 × 2097152 · 5.28%
asr x14, x10, #32                              cmp x11, x10
ldrb w16, [x12]                                b.eq .LBB0_44
subs x13, x13, #1
add x10, x10, x9                               B20 × 2097152 · 26.40%
ldrb w15, [x0, x14]                            ldrb w13, [x9, w8, uxtw]
sub w15, w11, w15                              ldrb w14, [x9, x10]
strb w15, [x12], #1                            sub w13, w12, w13
sub w15, w11, w16                              strb w13, [x9, x10]
strb w15, [x0, x14]                            add x10, x10, #1
b.ne .LBB0_9                                   cmp x22, x10
                                               sub w13, w12, w14
B20 × 1 · 0.00%                                strb w13, [x9, w8, uxtw]
adrp x13, .LCPI0_1                             sub w8, w8, #1
movi v4.2d, #0000000000000000                  b.ne .LBB0_18
movi v6.4s, #239
ldr q3, [x13, :lo12:.LCPI0_1]                  B38 × 262144 · 15.51%
mov w13, #51003                                umull2 v28.2d, v1.4s, v24.4s
movi v7.4s, #1                                 umull v29.2d, v1.2s, v24.2s
movk w13, #35098, lsl #16                      subs x13, x13, #16
movi v17.4s, #16                               umull2 v30.2d, v0.4s, v24.4s
movi v16.2d, #0000000000000000                 umull v31.2d, v0.2s, v24.2s
movi v19.2d, #0000000000000000                 umull2 v8.2d, v3.4s, v24.4s
movi v18.2d, #0000000000000000                 umull v9.2d, v3.2s, v24.2s
movi v22.2d, #0000000000000000                 umull2 v10.2d, v2.4s, v24.4s
movi v20.2d, #0000000000000000                 umull v11.2d, v2.2s, v24.2s
movi v23.2d, #0000000000000000                 uzp2 v28.4s, v29.4s, v28.4s
adrp x8, .LCPI0_0                              uzp2 v29.4s, v31.4s, v30.4s
movi v21.2d, #0000000000000000                 uzp2 v30.4s, v9.4s, v8.4s
adrp x14, .LCPI0_6                             uzp2 v31.4s, v11.4s, v10.4s
dup v24.4s, w13                                mov v9.16b, v1.16b
adrp x13, .LCPI0_7                             mov v10.16b, v0.16b
ldr q0, [x12, :lo12:.LCPI0_2]                  mov v11.16b, v3.16b
ldr q1, [x11, :lo12:.LCPI0_3]                  add v1.4s, v1.4s, v17.4s
ldr q2, [x8, :lo12:.LCPI0_0]                   ushr v28.4s, v28.4s, #7
and x8, x19, #0x1fffff0                        ldr q8, [x14], #16
ldr q5, [x9, :lo12:.LCPI0_4]                   ushr v29.4s, v29.4s, #7
ldr q25, [x10, :lo12:.LCPI0_5]                 add v0.4s, v0.4s, v17.4s
ldr q26, [x14, :lo12:.LCPI0_6]                 add v3.4s, v3.4s, v17.4s
ldr q27, [x13, :lo12:.LCPI0_7]                 ushr v30.4s, v30.4s, #7
mov x13, x8                                    ushr v31.4s, v31.4s, #7
mov x14, x0                                    mls v9.4s, v28.4s, v6.4s
                                               mov v28.16b, v2.16b
B21 × 262144 · 17.34%                          add v2.4s, v2.4s, v17.4s
umull2 v28.2d, v1.4s, v24.4s                   mls v10.4s, v29.4s, v6.4s
umull v29.2d, v1.2s, v24.2s                    tbl v29.16b, { v8.16b }, v5.16b
subs x13, x13, #16                             mls v11.4s, v30.4s, v6.4s
umull2 v30.2d, v0.4s, v24.4s                   tbl v30.16b, { v8.16b }, v25.16b
umull v31.2d, v0.2s, v24.2s                    mls v28.4s, v31.4s, v6.4s
umull2 v8.2d, v3.4s, v24.4s                    add v9.4s, v9.4s, v7.4s
umull v9.2d, v3.2s, v24.2s                     add v31.4s, v10.4s, v7.4s
umull2 v10.2d, v2.4s, v24.4s                   tbl v10.16b, { v8.16b }, v26.16b
umull v11.2d, v2.2s, v24.2s                    tbl v8.16b, { v8.16b }, v27.16b
uzp2 v28.4s, v29.4s, v28.4s                    add v11.4s, v11.4s, v7.4s
uzp2 v29.4s, v31.4s, v30.4s                    add v28.4s, v28.4s, v7.4s
uzp2 v30.4s, v9.4s, v8.4s                      umlal2 v16.2d, v9.4s, v30.4s
uzp2 v31.4s, v11.4s, v10.4s                    umlal v4.2d, v9.2s, v30.2s
mov v9.16b, v1.16b                             umlal2 v18.2d, v31.4s, v29.4s
mov v10.16b, v0.16b                            umlal v19.2d, v31.2s, v29.2s
mov v11.16b, v3.16b                            umlal2 v20.2d, v11.4s, v10.4s
add v1.4s, v1.4s, v17.4s                       umlal v22.2d, v11.2s, v10.2s
ushr v28.4s, v28.4s, #7                        umlal2 v21.2d, v28.4s, v8.4s
ldr q8, [x14], #16                             umlal v23.2d, v28.2s, v8.2s
ushr v29.4s, v29.4s, #7                        b.ne .LBB0_37
add v0.4s, v0.4s, v17.4s
add v3.4s, v3.4s, v17.4s
ushr v30.4s, v30.4s, #7
ushr v31.4s, v31.4s, #7
mls v9.4s, v28.4s, v6.4s
mov v28.16b, v2.16b
add v2.4s, v2.4s, v17.4s
mls v10.4s, v29.4s, v6.4s
tbl v29.16b, { v8.16b }, v5.16b
mls v11.4s, v30.4s, v6.4s
tbl v30.16b, { v8.16b }, v25.16b
mls v28.4s, v31.4s, v6.4s
add v9.4s, v9.4s, v7.4s
add v31.4s, v10.4s, v7.4s
tbl v10.16b, { v8.16b }, v26.16b
tbl v8.16b, { v8.16b }, v27.16b
add v11.4s, v11.4s, v7.4s
add v28.4s, v28.4s, v7.4s
umlal2 v16.2d, v9.4s, v30.4s
umlal v4.2d, v9.2s, v30.2s
umlal2 v18.2d, v31.4s, v29.4s
umlal v19.2d, v31.2s, v29.2s
umlal2 v20.2d, v11.4s, v10.4s
umlal v22.2d, v11.2s, v10.2s
umlal2 v21.2d, v28.4s, v8.4s
umlal v23.2d, v28.2s, v8.2s
b.ne .LBB0_20

```

## vezir 13 

```text
C                                              KEMGU
B5 × 4674890 · 20.66%                          B0 × 4674890 · 18.25%
stp x29, x30, [sp, #-64]!                      str x30, [sp, #-64]!
stp x24, x23, [sp, #16]                        cmp w1, w0
stp x22, x21, [sp, #32]                        stp x24, x23, [sp, #16]
stp x20, x19, [sp, #48]                        stp x22, x21, [sp, #32]
mov x29, sp                                    stp x20, x19, [sp, #48]
cmp w1, w0                                     b.ne .LBB0_2
b.ne .LBB1_2
                                               B2 × 4601178 · 26.95%
B7 × 4601178 · 26.15%                          orr w8, w2, w1
orr w8, w2, w1                                 mov w19, w3
mov w19, w3                                    mov w20, w1
mov w20, w1                                    orr w8, w8, w3
orr w8, w8, w3                                 mov w21, w0
mov w21, w0                                    mov w22, w2
mov w22, w2                                    mov x23, xzr
mov x23, xzr                                   bics w24, w0, w8
bics w24, w0, w8                               b.eq .LBB0_4
b.eq .LBB1_4
                                               B3 × 4674889 · 36.50%
B8 × 4674889 · 35.43%                          neg w8, w24
neg w8, w24                                    mov w0, w21
mov w0, w21                                    and w8, w24, w8
and w8, w24, w8                                orr w9, w8, w22
orr w9, w8, w22                                orr w10, w8, w19
orr w10, w8, w19                               orr w1, w8, w20
orr w1, w8, w20                                lsl w2, w9, #1
lsl w2, w9, #1                                 asr w3, w10, #1
asr w3, w10, #1                                sub w24, w24, w8
sub w24, w24, w8                               bl ara
bl ara                                         add x23, x0, x23
add x23, x0, x23                               cbnz w24, .LBB0_3
cbnz w24, .LBB1_3
                                               B4 × 4601178 · 17.96%
B9 × 4601178 · 17.43%                          mov x0, x23
mov x0, x23                                    ldp x20, x19, [sp, #48]
ldp x20, x19, [sp, #48]                        ldp x22, x21, [sp, #32]
ldp x22, x21, [sp, #32]                        ldp x24, x23, [sp, #16]
ldp x24, x23, [sp, #16]                        ldr x30, [sp], #64
ldp x29, x30, [sp], #64                        ret
ret

```

