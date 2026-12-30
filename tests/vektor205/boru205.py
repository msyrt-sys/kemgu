"""Dalga 200'ün 64 boru turunda FP/vektör payı. Tek vCPU."""
import os
from pathlib import Path
import re
from statistics import median
import struct
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import olc200 as o
from boz205 import BAS, bagla, tek
from ikili import dokum
from smp_kahin import bellek, semboller


def zamanla(s, bas, son, ofset):
    # x12…17 kullanıcı yığınında. İki bitişik okuma boş pencereyi verir.
    i = s.index(bas, s.index('.macro KAP_KAYDET'))
    j = s.index(son, i)+len(son)
    return s[:i]+'''isb
    mrs x12, cntvct_el0
    isb
    mrs x13, cntvct_el0
    '''+s[i:j]+f'''
    isb
    mrs x14, cntvct_el0
    adrp x15, iz205
    add x15, x15, :lo12:iz205
    ldr x16, [x15]
    cbz x16, 7f
    ldp x16, x17, [x15, #{ofset}]
    sub x14, x14, x13
    sub x13, x13, x12
    add x16, x16, x14
    add x17, x17, x13
    stp x16, x17, [x15, #{ofset}]
    ldr x16, [x15, #{ofset+16}]
    add x16, x16, #1
    str x16, [x15, #{ofset+16}]
7:''' + s[j:]


def kvm(w):
    s = BAS.read_text(encoding='utf-8')
    s = zamanla(s, 'stp q0, q1, [sp, #272]', 'msr fpsr, xzr', 8)
    s = zamanla(s, 'ldr x9, [sp, #784]', 'ldp q30, q31, [sp, #752]', 32)
    s = tek(s, '    bl kap_istisna', '''    /* Sadece PID çağrısının kullanılmayan ilk girdisi 205 veya 206 ise. */
    cbnz x2, 8f
    cmp x8, #11
    b.ne 8f
    ldr x9, [sp]
    sub x9, x9, #205
    cmp x9, #1
    b.hi 8f
    eor x9, x9, #1
    adrp x10, iz205
    str x9, [x10, :lo12:iz205]
8:  bl kap_istisna''')
    img = bagla(w/'img', s+'\n.bss\n.balign 8\n.global iz205\niz205: .skip 56\n')
    adres = semboller(img.with_suffix('.elf'))['iz205']
    s = o.kaynak(True, o.oku(o.MASA))
    normal = o.elfler(w, True, s)
    s = tek(s, 'iken i<65 {\n        eğer i==1 { bas=', 'iken i<65 {\n        eğer i==1 { sis_cagir(11,205,0,0); bas=')
    s = tek(s, 'bildir("boru ",bas);', 'sis_cagir(11,206,0,0); bildir("boru ",bas);')
    elf = o.elfler(w, True, s)
    grup = []
    for i in range(7):
        v0, ns, _ = o.arm_olc(w/f'normal{i}', normal, 12, Path('build/kem_os.img'))
        o.denetle(v0)
        d = w/str(i)
        veri = []
        def gozlem(q, hz):
            veri.extend(struct.unpack('<7Q', bellek(q, d, adres, 56)))
        v, sure, _ = o.arm_olc(d, elf, 12, img, gozlem=gozlem)
        o.denetle(v)
        acik, kayit, bos1, n, yuk, bos2, m = veri
        assert not acik and n == m and n >= 128 and min(kayit, yuk, bos1, bos2) > 0
        net = kayit+yuk-bos1-bos2
        # İki işaretin arasındaki fazladan bir kayıt ve bir yüklemeyi
        # ortalama maliyetle çıkar. Payda özgün çekirdeğin işaretsiz turu.
        net_ns = net*sure['boru']/v['boru']*(n-1)/n
        grup.append([ns['boru'], sure['boru'], kayit, yuk, bos1+bos2, n, net_ns, net_ns*100/ns['boru']])
        print('PAY205', grup[-1])
    print('KVM205', list(map(median, zip(*grup))))


def eklenti(w, arm):
    # Dördüncü pencere boyunca gerçek çekirdek komut adreslerini say.
    p = Path('build/kem_os.elf' if arm else 'build/onbellek197_pc/k.elf')
    asm = dokum(p)
    if arm:
        asm = asm[asm.index('<kap_es_sync>:'):asm.index('<kap_el1_geri>:')]
        desen = r'(?:(?:stp|ldp)\s+q|(?:mrs|msr)\s+.*FP[CS]R|(?:ldr|str)\s+x(?:9|10), \[sp, #0x31[08]\])'
    else:
        desen = r'(?:fxsave64|fxrstor64|ldmxcsr|fninit)\b'
    adres = re.findall(r'^\s*([0-9a-f]+):\s+'+desen, asm, re.M)
    print('ADRES205', len(adres))
    if arm:
        assert len(adres) == 2*22+20, adres
    else:
        assert len(adres) >= 4
    kod = o.oku(o.D/'say.c')
    kod = tek(kod, 'static void cevir(', '''extern uint64_t qemu_plugin_insn_vaddr(const Komut *);
static void kayit(unsigned cpu, void *p) {
    (void)cpu;
    (void)p;
    if (say[1]==7) say[63]++;
}
static void cevir(''')
    kod = tek(kod, '    uint64_t pc =', '''    for (size_t i=0; i<n; ++i) {
        Komut *k = qemu_plugin_tb_get_insn(tb, i);
        switch (qemu_plugin_insn_vaddr(k)) {
            '''+' '.join('case 0x'+a+':' for a in adres)+'''
            qemu_plugin_register_vcpu_insn_exec_cb(k, kayit, 0, 0);
            break;
        }
    }
    uint64_t pc =''')
    (w/'say.c').write_text(kod, encoding='utf-8', newline='')


def tcg(w, arm):
    assert list(o.IS)[3] == 'boru' and len(o.IS) == 12
    elf = o.elfler(w, arm, o.kaynak(arm, o.oku(o.MASA)))
    eklenti(w, arm)
    with patch.object(o, 'D', w), patch.dict(os.environ, KEMGU_ARM_HIZ='tcg'):
        if arm:
            v, komut, _ = o.arm_olc(w/'q', elf, None, Path('build/kem_os.img'), True)
            n = o.oku_say(w)[63]
        else:
            # PC eklentisi QEMU dizinine kendi çıktılarını yazar.
            v, komut, _ = o.pc_olc(w/'q', elf, Path('build/onbellek197_pc'))
            n = o.oku_say(w/'q')[63]
        o.denetle(v)
        assert 128 < n < komut['boru']
        print('TCG205', arm, komut['boru'], n, n*100/komut['boru'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    for kip in sys.argv[1:] or ['kvm', 'arm', 'pc']:
        if kip not in ('kvm', 'arm', 'pc'):
            raise ValueError(kip)
        with TemporaryDirectory(dir='build', prefix='b205-') as td:
            w = Path(td).resolve()
            if kip == 'kvm':
                kvm(w)
            else:
                tcg(w, kip == 'arm')
