"""Gerçek üretim imajı, kesmesiz DTB ve dört ayrı yürütülebilir bozma."""
import os
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from arm_dtb import dugumler
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle, tik_bekle
import bosta
import kesme111
from olc200 import MASA, elfler, kaynak, oku
from olc203 import harita
from qemu_arm import komut
from smp_kahin import bellek, sayac, semboller
from surec_elf import derle

IMAJ = Path('build/kem_os.img').resolve()
ELF = IMAJ.with_suffix('.elf')


def kesmesiz(w):
    dt = w/'virt.dtb'
    subprocess.run(komut(['-nic', 'none', '-display', 'none', '-machine', f'dumpdtb={dt}']),
                   check=True, timeout=10)
    b = dt.read_bytes()
    ad, = [k for k,v in dugumler(b).items() if b'arm,pl011' in v.get('compatible',b'')]
    # Yalnız PL011'in üç hücreli interrupts özelliğini altı FDT_NOP ile değiştir.
    p = b.index(ad[1:].encode()+b'\0')
    i = b.index(struct.pack('>III',0,1,4),p)-12
    assert struct.unpack_from('>II',b,i)==(3,12)
    yeni = b[:i]+struct.pack('>I',4)*6+b[i+24:]
    agac = dugumler(b)
    del agac[ad]['interrupts']
    assert dugumler(yeni)==agac
    dt.write_bytes(yeni)
    return ('-dtb',str(dt))


def kod(ad):
    metin = subprocess.check_output(['llvm-objdump','-d','--disassemble-symbols='+ad,ELF],
                                     encoding='utf-8')
    return [(int(a,16),int(b,16),' '.join(k.split())) for a,b,k in
            re.findall(r'^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.+)$',metin,re.M)]


def bozmalar():
    # ICR sonrası halka yazımını ve SADECE bu dalın GICv3 EOI'sini bul.
    irq = kod('kdl_irq_isle')
    halka, = [i for i,(_,_,k) in enumerate(irq) if re.fullmatch(r'strb w9, \[x\d+, x11\]',k)]
    onay = next(x for x in irq[halka:] if x[2].startswith('msr ICC_EOIR1_EL1,'))
    nop = 0xd503201f
    yield 'onay', onay, nop
    # STRB'nin indis yazmacını XZR yap. Üretici hep ilk yuvayı ezer.
    yield 'halka', irq[halka], irq[halka][1] | (31<<16)
    bek, = [x for x in kod('afd_boru_bayt') if re.fullmatch(r'str xzr, \[x\d+, #0x108\]',x[2])]
    yield 'uyandir', bek, nop
    # Yoklamada FR yerine RXFE sabiti. MOVZ Wt,#16, hedef yazmacı aynı.
    kabuk = kod('av_kabuk')
    fr, = [kabuk[i-1] for i,(_,_,k) in enumerate(kabuk) if ', #0x4,' in k and k.startswith('tbnz ')
           and kabuk[i-1][2].endswith(', #0x18]')]
    yield 'yedek', fr, 0x52800200 | (fr[1]&31)


def boz(w, ad, satir, yeni, elf, ek):
    adres, eski, komut = satir
    b = bytearray(IMAJ.read_bytes())
    i = adres-0x40080000
    assert i>=0 and struct.unpack_from('<I',b,i)==(eski,) and eski!=yeni
    struct.pack_into('<I',b,i,yeni)
    yol = w/(ad+'.img')
    yol.write_bytes(b)
    sim = semboller(ELF)
    sec = ek if ad=='yedek' else ('-machine','gic-version=3')
    with kabuk_ac(w/ad,yol,dosyalar={'bin':elf},ek=('-no-reboot',*sec)) as (c,q,_):
        def al(a):
            return sayac(q,w,a)
        bekle('kurulum',lambda: al(sim['kbk_tablo']),surec=c.surec)
        assert sayac(q,w,sim['arm_seri_irq'],4)==(0 if ad=='yedek' else 33)
        if ad=='uyandir':
            c.yaz(b'baslat is\n')
            # Gerçek bekleyen okuyucu: ucu doldu, bekleme sözü silinmedi.
            def takildi():
                tablo = al(sim['ael_isler'])
                if tablo:
                    for r in struct.unpack('<8Q',bellek(q,w,tablo,64)):
                        if r:
                            s = al(al(r+144)+264)
                            if s and al(s+16)==2**64-3 and al(s+40)>0:
                                return s
                return 0
            s = bekle('okunabilir boruda uyuyan',takildi,sure=5,surec=c.surec)
            tik_bekle(lambda:al(sim['kem_tik']),4,surec=c.surec)
            assert takildi()==s and b'boru ' not in c.seri.read_bytes()[c.konum:]
        else:
            if ad!='yedek':
                c.yaz(b'a')
                assert c.bekle(b'a',sure=3)==b'a'
            c.yaz(b'b')
            if ad=='onay':
                # Onaysız aynı öncelikli timer da durabilir. GICD_ISACTIVER1 bit 1.
                assert sayac(q,w,0x08000304,4)&2
            else:
                tik_bekle(lambda:al(sim['kem_tik']),5,surec=c.surec)
            assert b'b' not in c.seri.read_bytes()[c.konum:]
        assert c.surec.poll() is None and b'PANIK:' not in c.seri.read_bytes()
    print('YAKALANDI',ad,hex(adres),komut)


def dene(w):
    os.environ['KEMGU_ARM_HIZ']='tcg'
    elf = elfler(w,True,kaynak(True,oku(MASA)))
    sayi, okuma = harita(w,elf,IMAJ)
    assert not any(okuma.values()),okuma
    for ad,tavan in dict(pid=1100000,boru=400000,cift=200000,boru_akis=1850000).items():
        assert 0<sayi[ad]<tavan,(ad,sayi[ad],tavan)
    # Geçiş boru penceresinin 1/(64*2)'si. Yedek yolda aynı ELF ve sayaç.
    ek = kesmesiz(w)
    y = w/'y'
    y.mkdir()
    _, yoklama = harita(y,elf,IMAJ,ek)
    assert yoklama['boru']>=128 and yoklama['cift']>=128,yoklama
    bosta.olc(w,IMAJ)
    with kabuk_ac(w/'tekrar',IMAJ,dosyalar={'bin':elf},ek=('-no-reboot','-machine','gic-version=3')) as (c,q,_):
        for _ in range(8):
            b = c.komut('baslat is',sure=8)
            assert b'boru ' in b and b'cift ' in b
            c.komut('sonuc',b'0\n')
    print('8 × 64 boru dönüşü ve UDP çifti geçti')
    for ad,satir,yeni in bozmalar():
        boz(w,ad,satir,yeni,elf,ek)
    derle('build/codegen',Path('tests/qemu/kesme111.kem'),w/'kesme.elf',arm=True)
    kesme111.kos(w,IMAJ,(w/'kesme.elf').read_bytes(),4)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build',prefix='k203-') as td:
        dene(Path(td).resolve())
    print('KESME203 OK',round(monotonic()-bas,2),'sn')
