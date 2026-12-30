"""Dört farklı geçici ARM64 üretim çekirdeği. Derleme hatası bozma sayılmaz."""
from pathlib import Path
from tempfile import TemporaryDirectory

from kapi import ac, programlar, kardes, oku, omur, diz
from ag_arm_derle import derle

DENEY = {
    'sıfır': [('ael_temizle(yigin,n*4096);', 'ael_temizle(yigin+4096,(n-1)*4096);')],
    # RW bölümünün ikinci sayfasını da salt okunur önbelleğe gönder.
    # PTE yazma biti korunur, iki canlı çocuğun BSS eşlemesi çakışır.
    'yazma': [('p.cocuk ve s.bayraklar!=6', 'p.cocuk ve (s.bayraklar!=6 veya i==4096)'),
              ('kg_elf_paylas(pa,s.bayraklar,yuva)', 'kg_elf_paylas(pa,5,yuva)')],
    'TLB': [('eğer tt!=0 { kat_asid_yayin(tt); }', 'eğer tt!=0 { }')],
    'iade': [('değişken i: tam64=0;\n    değişken d: CerceveAyirici=ael_harita();\n    iken i<AEL_ADET',
              'değişken i: tam64=1;\n    değişken d: CerceveAyirici=ael_harita();\n    iken i<AEL_ADET')],
}


def dene(ad, imaj, w, elf):
    try:
        with ac(w, True, elf, imaj=imaj) as konuk:
            q, sim, mem, uart = konuk
            if ad == 'iade':
                uart.gonder(b'baslat o 16\n')
                b = uart.bekle(b'kemgu> ')
                assert b'OMUR210 16\n' in b, b
                bos, = diz(mem(sim['ael_bos'], 8))
                sahip, = diz(mem(diz(mem(sim['ael_sahip'], 8))[0], 8))
                assert bos == 3583 and sahip, (bos, sahip)
                omur.durum(True, q, sim, mem)
            elif ad == 'sıfır':
                uart.gonder(b'baslat e\n')
                uart.bekle(b'kemgu> ', 10)
                uart.gonder(b'sonuc\n')
                b = uart.bekle(b'kemgu> ')
                assert b == b'sonuc\n41\nkemgu> ', b
                return 'çıkış 41'
            else:
                kardes(True, elf['k.elf'], *konuk)
    except AssertionError as e:
        if ad == 'iade' and e.args == ('boş çerçeve',):
            return '3583 ve ilk çerçeve dolu'
        if (ad, e.args) in [('TLB', ('ASID sırası',)), ('yazma', ('ortak RW',))]:
            return e.args[0]
        raise
    raise AssertionError(('bozma geçemedi', ad))


def main():
    kay = Path('build/kem_os_comb.kem')
    ilk = oku(kay)
    with TemporaryDirectory(dir='build', prefix='b210-') as td:
        kok = Path(td).resolve()
        elf = programlar(kok, True)
        elf.update(omur.program(kok, True))
        for ad, degis in DENEY.items():
            s = ilk
            for eski, yeni in degis:
                assert eski != yeni and s.count(eski) == 1, (ad, eski)
                s = s.replace(eski, yeni)
            with TemporaryDirectory(dir=kok) as tmp:
                w = Path(tmp)
                p = w/'gecici.kem'
                p.write_text(s, encoding='utf-8', newline='')
                imaj = derle(w, Path('build/codegen'), p)
                print('BOZ210 OK', ad, dene(ad, imaj, w, elf), flush=True)
            assert oku(kay) == ilk


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
