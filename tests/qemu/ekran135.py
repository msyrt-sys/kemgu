"""H6 sahnelerini gerçek GOP belleğinden al. Testler yalnız build/ içine yazar."""
import argparse
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from PIL import Image
from bekle import bekle
from denetim135 import denetle
from sabotaj135 import boz
from kabul120 import bellek_bekle
import masa117 as m

KIPLER = [(1024, 768), (1280, 800), (1366, 768), (1920, 1080)]
SAHNELER = 'masa terminal dosyalar duzenle resim ayarlar gorev menu hata'.split()
KAYNAK = Path('test/kullanici/masaustu.kem')
KAYIT = Path('docs/drivers/codex135_ekran')


def ekle(s, yer, ek):
    assert s.count(yer) == 1, yer
    return s.replace(yer, ek+yer)


def kaynak(kod):
    def oku(ad):
        return Path(f'tests/qemu/{ad}135.kem.in').read_text(encoding='utf-8')
    kod = ekle(kod, '    değişken giris_son: tam64=0;', '    değişken kare135: tam32=0;\n')
    kod = ekle(kod, '        değişken ms: tam64=500;', oku('sahne'))
    kod = ekle(kod, '        eğer sis_tik()>=sonraki {', oku('kare')+'        eğer kare135<0 {\n')
    return ekle(kod, '    }\n    ver 0;\n}\n\nişlev masa_izleme_gorunum', '        }\n')


def derle(w, kod):
    bellek_bekle()
    p = w/'masaustu.kem'
    p.write_text(kod, encoding='utf-8', newline='')
    m.derle('build/codegen', p, w/'masaustu.elf')


def kos(w, boy, al, oran=0):
    bellek_bekle()
    g, y = boy
    d = w/f'{g}-{oran}'
    # Çözünürlüğü GOP zaten seçti. Ayar çözücüsünün kip listesi bağımsızdır.
    ayar = f'arayuz_olcegi={oran*100}\n' if oran else f'ekran={g}x{y}\n'
    d.mkdir()
    shutil.copytree(w/'esp', d/'esp')
    shutil.copyfile(w/'k.elf', d/'k.elf')
    disk, bolum = m.kurulu_imaj(d)
    sata = m.imaj(d, 'sata.img', 32*2048)
    dosya = {'not.txt': ''.join(f'{i:02}  Güneş doğarken kıyıdaki ışık değişiyor.\n' for i in range(1, 41)).encode(),
             'doga.png': Path('tests/drivers/masa135/provence.png').read_bytes(),
             **{f'kayit{i:02}.txt': f'Ölçüm {i}\n'.encode() for i in range(1, 11)}}
    m.veri_yukle(d, bolum, {'ayarlar': {'sistem.cfg': ayar.encode()},
                            'is': dosya, '': {'masaustu.elf': (w/'masaustu.elf').read_bytes()}})
    with m.boot(d, disk, disk, sata, **{**m.ACILIS, 'ag_aygitlari': ('-nic', 'none')},
                gop_coz=boy) as (q, p, ser):
        c = m.acilis_konsolu(d, q, p, ser)
        bilgi = {int(i): int(n) for i, n in re.findall(rb'^BILGI (\d+) (\d+)$', ser.read_bytes(), re.M)}
        fb, boyut, gen, yuk, adim, bicim = (bilgi[i] for i in range(3, 9))
        assert (gen, yuk, bicim) == (g, y, 1) and boyut >= adim*y
        c.input('baslat /ev/masaustu.elf oturum')
        def goruntu():
            # GOP satır adımı görünür enle aynı olmayabilir.
            ham = c.mem(fb, adim*y)
            return Image.frombytes('RGB', boy, ham, 'raw', 'BGRX', adim)

        def kare(no=None):
            if no is None:
                return goruntu(), []
            desen = rb'KARE135 '+str(no).encode()+rb'((?: \d+)*) bitti'
            def oku():
                s = c.output()
                if b'cikis=' in s or b'PANIK' in s:
                    raise AssertionError(s[-500:])
                return re.search(desen, s)
            r = bekle(f'GOP {boy} kare {no}', oku, sure=60, surec=p)
            return goruntu(), list(map(int, r[1].split()))
        al(c, kare)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--kaydet', choices=['once', 'sonra'])
    o = a.parse_args()
    with TemporaryDirectory(dir='build', prefix='m135-') as td:
        w = Path(td).resolve()
        hedef = KAYIT if o.kaydet else w
        ad = o.kaydet or 'test'
        derle(w, kaynak(KAYNAK.read_text(encoding='utf-8')))
        bellek_bekle()
        m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
        rapor = ['kip\tsahne\tx,y,en,boy,sütun,satır,ölçek\tçarpan\ten düşük kontrast\tbulgu']
        kusur = []
        for boy in KIPLER:
            def al(c, kare):
                olumsuz = 0
                for i, sahne in enumerate(SAHNELER):
                    im, alan = kare(i)
                    print(boy, sahne, alan, flush=True)
                    im.save(hedef/f'{ad}_{boy[0]}x{boy[1]}_{sahne}.png')
                    oran = 2 if boy[0] == 1920 and ad != 'once' else 1
                    sorun, k = denetle(im, sahne, alan, oran)
                    rapor.append('\t'.join((f'{boy[0]}x{boy[1]}', sahne, ','.join(map(str, alan)) or '-',
                                             str(oran), str(round(k, 2)), ','.join(sorun) or 'OK')))
                    if sorun:
                        kusur.append(rapor[-1])
                    elif ad != 'once':
                        olumsuz += boz(im, sahne, alan, oran)
                    c.vurus('ret')
                if ad != 'once':
                    print(boy, 'sabotaj', olumsuz)
                    if not kusur:
                        assert olumsuz == 20
            kos(w, boy, al)
        (hedef/f'{ad}.tsv').write_text('\n'.join(rapor)+'\n', encoding='utf-8', newline='')
        if ad == 'once':
            assert len(kusur) == 33
        else:
            assert not kusur, kusur
        print('GOP 135 OK', len(rapor)-1, 'sahne')


if __name__ == '__main__':
    main()
