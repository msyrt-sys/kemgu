"""Çekirdek kayıt düzeylerini gerçek x86_64 konuğunda karşılaştır."""
from pathlib import Path
import re
import sys

from dalga12_kahin import boot
from surec_imaj import imajlar
from surec_kahin import SurecConsole


def kos(w):
    u, n, s = imajlar(w, {'echo.elf': (w/'echo.elf').read_bytes()})
    with boot(w, u[0], n, s, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        c.run('gunluk yanlis', b'HATA gunluk [bilgi|uyari|hata]\n')
        c.run('ag adres', b'HATA ag arayuzu yok\n')
        def sahte(gelen):
            assert b'KABUK HATA sahte\n' in gelen, gelen

        c.run('echo KABUK HATA sahte', sahte)
        kayitlar = []

        def kaydet(gelen):
            assert b'sahte' not in gelen, gelen
            satirlar = gelen.splitlines()
            assert all(re.fullmatch(rb'\[(?:BILGI|UYARI|HATA)\] .+', s) for s in satirlar), gelen
            kayitlar.append(satirlar)

        c.run('gunluk', kaydet)
        c.run('gunluk bilgi', kaydet)
        c.run('gunluk uyari', kaydet)
        c.run('gunluk hata', kaydet)
        tum, bilgi, uyari, hata = kayitlar
        assert tum == bilgi, kayitlar
        assert any(s.startswith(b'[BILGI] ACILIS_TSC ') for s in tum), tum
        assert b'[UYARI] ag aygiti bulunamadi' in tum, tum
        assert b'[HATA] HATA ag arayuzu yok' in tum, tum
        assert uyari == [s for s in tum if s.startswith((b'[UYARI]', b'[HATA]'))], kayitlar
        assert hata == [s for s in tum if s.startswith(b'[HATA]')], kayitlar
        c.shutdown()
    print('Çekirdek günlüğü: açılış, sürücü, üç düzey, sahte kayıt ve yanlış süzgeç doğrulandı')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve())
