"""Her bozulmayı ayrı çekirdekte ve yalnız beklenen gözlemle yakala."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from ag_arm_derle import derle
from surec103 import derle_elf, kos

# Derleme hatası, kabuğun susması ve farklı bir kapıdaki hata kanıt sayılmaz.
DENEYLER = [
    ('iade', 'ael_bos=ael_bos+1;', 'ael_bos=ael_bos+0;', 'iade', None),
    ('sinyal', 'kg_yaz64(sp+16,0); }\n    kg_yaz64(sp,kod);',
     'kg_yaz64(sp+16,0); }\n    kg_yaz64(sp,1);', 'sinyal', b'SINYAL HATA'),
    ('ekran', 'ver kg_ekran_bilgisi(a,e.gen,e.yuk);', 'ver -19;', 'abi103', b'21\n'),
    ('boru', 'ver av_elf_cocuk(d,r,a,b,num==67,gir,cik);',
     'eğer num==70 { ver -95; } ver av_elf_cocuk(d,r,a,b,num==67,gir,cik);', 'boruden', b'2\n'),
    ('heap', 've ael_buyut(r,va) { ver yanlış; }',
     've va<KG_ELF_HEAP+2097152 ve ael_buyut(r,va) { ver yanlış; }', 'buyukelf', b'139\n'),
    ('bekle', 'kg_yaz64(b+8,kg_oku64(cocuk+40));',
     'kg_yaz64(b+8,0);', 'surecden', b'48\n'),
]


def dene(kok, derleyici):
    dosya = derle_elf(kok, derleyici)
    kos(kok, Path('build/kem_os.img').resolve(), dosya)
    metin = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    for ad, eski, yeni, hedef, kanit in DENEYLER:
        assert metin.count(eski) == 1 and eski != yeni, ad
        with TemporaryDirectory(dir=kok) as td:
            w = Path(td)
            kaynak = w/'gecici.kem'
            kaynak.write_text(metin.replace(eski, yeni), encoding='utf-8')
            imaj = derle(w, Path(derleyici), kaynak)
            try:
                kos(w, imaj, dosya)
            except AssertionError as e:
                if not e.args or not isinstance(e.args[0], tuple) or e.args[0][0] != hedef:
                    raise
                veri = e.args[0][1]
                if kanit is not None:
                    assert kanit in veri if ad == 'sinyal' else veri == kanit, (ad, veri)
                print('Yakalandı', ad, veri, flush=True)
            else:
                raise AssertionError(('Yakalanmadı', ad))


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='boz103-') as tmp:
        dene(Path(tmp).resolve(), sys.argv[1])
