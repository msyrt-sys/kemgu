"""Tek x86 QEMU. TCG komut bütçesi, RAM eşliği ve gerçek kod bozmaları."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from olc import ADLAR, BOYLAR, kaynak, konuk, kur, olc, sayac_kur


# İlk yedi tavan 4 KiB, son sekizi ayrı çağrılardır.
EK = ('tablo', 'uefi', 'mmu', 'alan', 'bsp', 'ap', 'fp', 'kayit')
TAVAN = (600, 600, 600, 1300, 600, 6000, 6000, 1800, 540, 1150, 3600, 11, 51, 95, 95)
BAS = BOYLAR.index(4096)*len(ADLAR)
SIRA = (*range(BAS, BAS+len(ADLAR)), *range(-len(EK), 0))


def denetle(v):
    assert len(v) == len(BOYLAR)*len(ADLAR)+len(EK) and min(v) > 0
    assert len(SIRA) == len(TAVAN) == len(ADLAR)+len(EK)
    for ad, i, tavan in zip(ADLAR+EK, SIRA, TAVAN):
        assert v[i] <= tavan, (ad, v[i], tavan)


def yazmac(asm):
    yasak = ('%xmm', '%ymm', '%zmm', '\tstd', '%mm', '%st(')
    assert not any(ad in asm for ad in yasak)


def reddet(denetim, veri):
    try:
        denetim(veri)
    except AssertionError:
        return
    raise AssertionError(f'{denetim.__name__} bozuk girdiyi kabul etti')


def kod_bozmalari():
    # Yalnız geçici derleme birimi değişir. Derleme hatası, zaman aşımı
    # veya yanlış tanı beklenen kırmızı yerine geçmez.
    ornekler = [
        ('rep movsb', 'nop', b'kopya'),
        ('subq $$8,%rcx\nmovq ($1,%rcx),%rax',
         'subq $$8,%rcx\nmovzbq ($1,%rcx),%rax', b'geri'),
        ('rep stosb', 'nop', b'dolgu'),
        ('jae 4f', 'jb 4f', b'nul sirasi'),
        ('kxm_o64(kaynak+i+56) & (0-5)', 'kxm_o64(kaynak+i+56)', b'maske'),
        ('kxm_doldur(KXM_PT,0,4096)', 'kxm_doldur(KXM_PT,0,4088)', b'pd pt'),
        ('kxm_tasi(pdpt,kp,4096)', 'kxm_tasi(pdpt,kp,4088)', b'pdpt'),
        ('kxm_doldur(p,0,512)', 'kxm_doldur(p,0,504)', b'fp ilk'),
        ('kxm_doldur(kayit,0,KXS_KAYIT_BOYU)', 'kxm_doldur(kayit,0,264)', b'kayit'),
        ('movq kdl_dilim_etkin(%rip), $0', 'movq $$1,$0', b'bsp donus'),
        ('popq %r11\npopq %r10', 'popq %r10\npopq %r11', b'ap giris'),
        ('popq %r12\npopq %rbp', 'popq %r12\npopq %rbx', b'ap donus'),
    ]
    s = kaynak(True)
    for eski, yeni, tani in ornekler:
        assert s.count(eski) == 1 and eski != yeni, eski
        with TemporaryDirectory(dir='build', prefix='boz253-') as t:
            w = Path(t).resolve()
            kur(w, True, s.replace(eski, yeni))
            konuk(w, True, tani)
    return len(ornekler)


def kapi():
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='ilkel253-') as t:
        w = Path(t).resolve()
        sayac_kur(w)
        v = olc(w, True)
        denetle(v)
        for i, tavan in zip(SIRA, TAVAN):
            hata = v.copy()
            hata[i] = tavan+1
            reddet(denetle, hata)
        # Zaman diliminde yalnız tam sayı yazmaçları kullanılabilir.
        asm = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn',
                                       w/'ilkel.o'], text=True)
        yazmac(asm)
        for ek in ('\tstd', 'pxor %xmm1, %xmm1'):
            reddet(yazmac, asm+ek)
        kur(w, True, kaynak(True), '-DESLIK')
        konuk(w, True, b'ES253 200000')
    sayi = kod_bozmalari()
    print('X86ILKEL253 OK 200000 tur, 4096 hiza, 2 boş sayfa, LAPIC, BSP ve AP,',
          sayi, 'kod ve', len(SIRA)+2, 'denetim bozması, komutlar',
          [v[i] for i in SIRA], round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kapi()
