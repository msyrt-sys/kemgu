"""T1–T3 ailelerini aynı iki TCG yük konuğuyla ve sayılmış başarı satırlarıyla çalıştır."""
import argparse
from pathlib import Path

from dalga58_yuk import KAPILAR, tam, tara
from dalga60_yuk import OKUYUCU

T3 = {
    'dalga61-'+ad.replace('_', '-'): [
        (rf'CHATGPT_DOGRULA OK tests/drivers/uygulama/t3_{ad}_test[.]kem$', 1)]
    for ad in ('stil', 'dis', 'bulanik', 'form', 'gonder', 'alan', 'resim',
               'resim_bulanik', 'cerez', 'gezin', 'butce', 'genis')
}
T3['dalga61-envanter'] = [*OKUYUCU['dalga60-envanter'],
                          ('T3 sınır tablosu OK [0-9]+$', 1),
                          ('T3 stil ve PNG yeniden üretimi OK$', 1),
                          ('KILAVUZ INDEKS OK [0-9]+ konu$', 1)]
for ad, kipler in (('dalga61-qemu', ('stil', 'gonder', 'alan', 'resim', 'cerez', 'gezin')),
                   ('dalga61-ek', ('yazi', 'genis', 'yer', 'bozuk'))):
    T3[ad] = [(f'T3 QEMU build/{der} {kip} OK$', 1)
              for kip in kipler for der in ('kemgu', 'codegen')]


def denetle(yol):
    metin = yol.read_text(encoding="utf-8", errors="replace")
    eksik = [ad for ad in T3 if not tam(ad, metin)]
    if eksik:
        raise SystemExit(f"Eksik, atlanmış veya yinelenen T3 sonuçları {eksik}")
    print("T3 günlük denetimi geçti", len(T3))


if __name__ == '__main__':
    KAPILAR.update(OKUYUCU)
    KAPILAR.update(T3)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--denetle', type=Path, help="test-dalga61 günlüğünü denetle")
    p.add_argument('--kapi', action='append', choices=[*T3, *OKUYUCU, 'dalga59-html', 'dalga59-css', 'dalga59-ek'])
    a = p.parse_args()
    if a.denetle:
        denetle(a.denetle)
    else:
        raise SystemExit(tara(a.kapi or [*T3, *OKUYUCU, 'dalga59-html', 'dalga59-css', 'dalga59-ek']))
