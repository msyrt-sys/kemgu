"""Üretim koçanlarında 1 kHz kesme ve iç içe sistem çağrısı. Yalnız geçici nesneye bozucu ekler."""
from pathlib import Path

import gorev_bellek_kahin as gb


def tek(s, eski, yeni):
    if s.count(eski) != 1:
        raise ValueError(eski)
    return s.replace(eski, yeni)


def baslangic(w, ad, sabotaj):
    arm = ad == 'arm'
    kaynak = 'start_aarch64.S' if arm else 'start_x86_64.S'
    s = (gb.KOK / 'boot' / kaynak).read_text(encoding='utf-8')
    if arm:
        boz = '\n'.join(f'movi v{i}.16b, #0' for i in range(32))
        boz += '\nmsr fpsr, xzr\nmsr fpcr, xzr\n'
        irq, svc = 'bl      kdl_irq_isle', 'bl      kdl_syscall_isle'
        # IRQ içinde SVC. Dış dönüşün ELR/SPSR çifti zaten yığındadır.
        ic = 'stp x0, x8, [sp, #-16]!\nmov x8, #0\nsvc #0\nldp x0, x8, [sp], #16\n'
        olc = 'mov x9, sp\nadrp x10, d101_dip\nstr x9, [x10, :lo12:d101_dip]\n'
        girdi = '\n'.join(f'ldr q{i}, [x9, #{16*i}]' for i in range(32))
        cikti = '\n'.join(f'str q{i}, [x9, #{16*i}]' for i in range(32))
        hesap = f"""
stp d8, d9, [sp, #-64]!
stp d10, d11, [sp, #16]
stp d12, d13, [sp, #32]
stp d14, d15, [sp, #48]
{girdi}
mov x10, #0x400000
msr fpcr, x10
mov x10, #1
msr fpsr, x10
mrs x10, daif
tbnz x10, #7, 2f
stp x0, x8, [sp, #-16]!
mov x8, #0
svc #0
ldp x0, x8, [sp], #16
2: movz x10, #32, lsl #16
1: fadd v0.2d, v0.2d, v1.2d
fadd d2, d2, d3
subs x10, x10, #1
b.ne 1b
{cikti}
mrs x10, fpsr
str x10, [x9, #512]
mrs x10, fpcr
str x10, [x9, #520]
msr fpcr, xzr
msr fpsr, xzr
ldp d14, d15, [sp, #48]
ldp d12, d13, [sp, #32]
ldp d10, d11, [sp, #16]
ldp d8, d9, [sp], #64
ret
"""
        s = tek(s, '    mov     sp, x0\n\n    /* 1b.', """    mov     sp, x0
    sub x1, x0, #16384
    mov x2, x1
0:  str x1, [x2], #8
    cmp x2, x0
    b.lo 0b

    /* 1b.""")
        hata = 'ldp q0, q1, [sp, #0]'
        hedef = 'aarch64-unknown-none'
    else:
        boz = '\n'.join(f'pxor %xmm{i}, %xmm{i}' for i in range(16))
        boz += '\nldmxcsr d101_bos(%rip)\n'
        irq, svc = 'call    kdl_irq_isle','call    kdl_syscall_isle'
        ic = 'xor %eax, %eax\nint $0x80\n'
        olc = 'movq %rsp, d101_dip(%rip)\n'
        girdi = '\n'.join(f'movdqu {16*i}(%r10), %xmm{i}' for i in range(16))
        cikti = '\n'.join(f'movdqu %xmm{i}, {16*i}(%r10)' for i in range(16))
        hesap = f"""
{girdi}
ldmxcsr d101_dolu(%rip)
pushfq
popq %r11
testq $512, %r11
jz 2f
pushq %rax
xor %eax, %eax
int $0x80
popq %rax
2: movl $2097152, %r11d
1: addpd %xmm1, %xmm0
addsd %xmm3, %xmm2
decl %r11d
jnz 1b
{cikti}
stmxcsr 256(%r10)
ldmxcsr d101_bos(%rip)
ret
.balign 4
d101_bos: .long 0x1f80
d101_dolu: .long 0x3f81
"""
        s = tek(s, '    call    kdl_idt_kur', '''    leaq -16384(%rsp), %rax
    movq %rax, %rdi
    movl $2048, %ecx
    cld
    rep stosq
    call    kdl_idt_kur''')
        hata = 'fxrstor64 (%rsp)'
        hedef = 'x86_64-unknown-none'
    if sabotaj:
        # Ortak FP geri yüklemesini boz. Derleme hatası kanıt sayılmaz.
        i = s.index('.macro FP_GERI')
        j = s.index(hata, i)
        s = s[:j] + 'nop' + s[j+len(hata):]
    s = tek(s, irq, ic+boz+irq)
    s = tek(s, svc, olc+boz+svc)
    s += '\n.bss\n.balign 8\n.global d101_dip\nd101_dip: .zero 8\n.text\n.global d101_fp\nd101_fp:\n'+hesap
    (w/'bas.S').write_text(s, encoding='utf-8')
    gb.kos('clang', '-target', hedef, '-c', w/'bas.S', '-o', w/'bas.o')
    return [w/'bas.o'] + ([] if arm else ['build/bm_x86_ap.o','build/bm_x86_erken.o', *gb.BASLANGIC[ad][1:]])


def konuk(ad):
    if ad == 'arm':
        saat = 'kem_timer_aralik = kz_cntfrq()/1000; kz_cntv_tval(kem_timer_aralik);'
        asm = '''mimari: arm64 şablon: r#"mov x9, $0
bl d101_fp"# girdi("r",p) bozulan("~{x9}") bozulan("~{x10}") bozulan("~{x30}")'''
        dip = '''mimari: arm64 şablon: r#"adrp x9, d101_dip
ldr x9, [x9, :lo12:d101_dip]
mov $0, sp
sub $0, $0, x9"# çıktı("=r",&n) bozulan("~{x9}")'''
        tepe = 'mimari: arm64 şablon: r#"adrp $0, __stack_top\nadd $0, $0, :lo12:__stack_top"#'
        boy = 528
    else:
        # python3 -c 'print(divmod(round(1193182/1000),256))'
        saat = '''kem_port_yaz8(67 olarak dtam16,54 olarak dtam8);
        kem_port_yaz8(64 olarak dtam16,169 olarak dtam8);
        kem_port_yaz8(64 olarak dtam16,4 olarak dtam8);'''
        asm = '''mimari: x86_64 şablon: r#"movq $0, %r10
call d101_fp"# girdi("r",p) bozulan("~{r10}") bozulan("~{r11}")'''
        dip = '''mimari: x86_64 şablon: r#"movq %rsp, $0
subq d101_dip(%rip), $0"# çıktı("=r",&n)'''
        tepe = 'mimari: x86_64 şablon: r#"leaq __stack_top(%rip), $0"#'
        boy = 264
    return f'''
çıplak işlev d101_hesap(p: tam64) {{
    güvensiz {{ satıriçi_asm {{ {asm} bozulan("~{{cc}}") bozulan("~{{memory}}") }} }}
}}
çıplak işlev d101_derinlik() -> tam64 {{
    değişken n: tam64=0;
    güvensiz {{ satıriçi_asm {{ {dip} bozulan("~{{cc}}") bozulan("~{{memory}}") }} }}
    ver n;
}}
işlev main() -> tam32 {{
    değişken h: tam64=0;
    değişken t: tam64=0;
    değişken d: tam64=0;
    değişken ust: tam64=0;
    değişken iz: tam64=0;
    güvensiz {{
        değişken a: tam64=malloc(1056) olarak tam64;
        değişken b: tam64=a+528;
        değişken i: tam64=0;
        iken i<528 {{
            // python3 -c 'import struct; print(int.from_bytes(struct.pack("<d",0.5),"little"))'
            kg_yaz64(a+i,4602678819172646912+i);
            kg_yaz64(b+i,4602678819172646912+i);
            i=i+8;
        }}
        kg_irq_kapat();
        d101_hesap(a);
        kdl_kesme_kur(); kdl_timer_baslat(); {saat}
        t=kem_tik_oku();
        d101_hesap(b);
        kg_irq_kapat();
        t=kem_tik_oku()-t;
        d=d101_derinlik();
        i=0;
        iken i<{boy} {{
            eğer kg_oku64(a+i)!=kg_oku64(b+i) {{ h=h+1; }}
            i=i+8;
        }}
        free(a olarak *tam8);
        satıriçi_asm {{ {tepe} çıktı("=r",&ust) bozulan("~{{memory}}") }}
        iz=ust-16384;
        iken iz<ust ve kg_oku64(iz)==ust-16384 {{ iz=iz+8; }}
        eğer iz==ust-16384 {{ kem_panik("PANIK: ana yigin tasti"); }}
        iz=ust-iz;
    }}
    gb_alan("FP fark=",h); gb_alan(" tik=",t); gb_alan(" ic=",d); gb_alan(" iz=",iz); gb_bayt(10);
    gb_yaz("GB SON"); gb_bayt(10);
    ver 0;
}}
'''


def kos(ad, sabotaj=False):
    with gb.calisma_dizini(prefix='fp-') as td:
        w = Path(td)
        nesne = baslangic(w, ad, sabotaj)
        dosya = w/'deney.kem'
        ortak = (gb.KOK/'tests/qemu/gorev_bellek_konuk.kem').read_text(encoding='utf-8')
        dosya.write_text(ortak.split('// --- HEAP ---')[0]+konuk(ad), encoding='utf-8')
        imaj = gb.derle(w, ad, konuk=dosya, baslangic=nesne)
        metin, tani, sure = gb.calistir(w, ad, imaj, shift=1, sure=30)
        print(ad, metin.strip(), tani, round(sure, 2), flush=True)
        m = gb.re.fullmatch(r'FP fark=(\d+) tik=(\d+) ic=(\d+) iz=(\d+)\nGB SON\n',metin)
        if tani or not m or not 5 <= int(m[2]) <= 100 or not 1000 <= int(m[3]) <= int(m[4]) < 16384:
            raise AssertionError('FP ölçümü geçersiz')
        if bool(int(m[1])) != sabotaj:
            raise AssertionError('FP dönüşü')


if __name__ == '__main__':
    for mimari in ('arm','x86'):
        kos(mimari)
