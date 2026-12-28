"""Dört GOP kipinde, iki arayüz ölçeğinde normal ve en dar pencere."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from ekran135 import KAYNAK, KAYIT, KIPLER, SAHNELER, bellek_bekle, denetle, derle, kaynak, kos, m

HEDEF = Path('docs/drivers/codex139_ekran')


def main():
    p = ArgumentParser()
    p.add_argument('--kaydet', action='store_true')
    kaydet = p.parse_args().kaydet
    hatalar = []
    rapor = ['kip\tölçek\tdar\tsahne\tx,y,en,boy,sütun,satır,yazı\ten düşük karşıtlık\tsonuç']
    with TemporaryDirectory(dir='build', prefix='gop139-') as td:
        w = Path(td).resolve()
        kod = kaynak(KAYNAK.read_text(encoding='utf-8'))
        assert kod.count('kare135==9') == 1
        derle(w, kod.replace('kare135==9', 'kare135==18'))
        bellek_bekle()
        m.cekirdek_derle(w, 'build/codegen', m.CEKIRDEK)
        for oran in (1, 2):
            for boy in KIPLER:
                kip = '%dx%d' % boy

                def al(c, kare):
                    for i, ad in enumerate(SAHNELER*2):
                        im, alan = kare(i)
                        dar = i >= len(SAHNELER)
                        sorun, k = denetle(im, ad, alan, oran, dar, zorla=True)
                        rapor.append('\t'.join((kip, str(oran*100), str(int(dar)), ad,
                                                 ','.join(map(str, alan)) or '-', f'{k:.3f}',
                                                 ','.join(sorun) or 'OK')))
                        if sorun:
                            hatalar.append(rapor[-1])
                            print(rapor[-1], flush=True)
                            im.save(f'build/kusur139_{kip}_{oran}_{i}.png')
                        if kaydet and not dar and (boy[0], oran) in ((1280, 1), (1920, 2)):
                            im.save(w/f'sonra_{kip}_{ad}.png')
                            copyfile(KAYIT/f'sonra_{kip}_{ad}.png', w/f'once_{kip}_{ad}.png')
                        if kaydet and dar and boy[0] == 1024 and oran == 2 and ad in (
                                'terminal', 'dosyalar', 'ayarlar', 'hata'):
                            im.save(w/f'dar_{kip}_{ad}.png')
                        c.vurus('ret')

                kos(w, boy, al, oran)
                print(kip, oran, '18 kare', flush=True)
        assert len(rapor) == 145 and not hatalar, hatalar
        if kaydet:
            dosyalar = list(w.glob('*.png'))
            assert len(dosyalar) == 40
            HEDEF.mkdir(exist_ok=True)
            for yol in dosyalar:
                copyfile(yol, HEDEF/yol.name)
            (HEDEF/'denetim.tsv').write_text('\n'.join(rapor)+'\n', encoding='utf-8', newline='')
        print('GOP 139 OK', len(rapor)-1, 'kare')


if __name__ == '__main__':
    main()
