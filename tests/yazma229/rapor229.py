"""Tek sayıda koşunun ortanca toplamını veren pencereyi bütün işlevleriyle seç."""
from collections import Counter
import json
from pathlib import Path
import sys

from olc229 import IS, sayilan


def oku(kok, on):
    # ARM'da üç tekrar, PC'de konsol çiziminin değişkenliği nedeniyle yedi.
    def yukle(mimari, ek):
        yol = kok/f'{mimari}.{on}{ek}.json'
        return json.loads(yol.read_text(encoding='utf-8'))

    arm = [yukle('arm', ek) for ek in ('', 'a', 'b')]
    pc = [yukle('pc', ek) for ek in ('', 'a', 'b', 'c', 'd', 'e', 'f')]
    return dict(arm=arm, **{ad: [p[ad] for p in pc] for ad in ('sata', 'nvme', 'usb')})


def sec(kosular, aygit, islem, io):
    def toplam(r):
        return sum(sayilan(r['islev']).values())

    pencereler = [d[islem] for d in kosular[aygit]]
    assert all(r['io'] == io for r in pencereler), (aygit, islem, pencereler[0]['io'], io)
    s = sorted(pencereler, key=toplam)
    orta = s[len(s)//2]
    return Counter(orta['islev']), [toplam(r) for r in (s[0], orta, s[-1])]


def rapor(eski, yeni, cikti):
    sutun = [ad+'_'+z for ad in IS for z in ('önce', 'sonra')]
    dokum = ['\t'.join(['aygıt', 'işlev', *sutun])]
    siralar = ['aygıt\tiş\tsıra\tönceki işlev\tönce\tsonraki işlev\tsonra']
    for aygit in ('arm', 'sata', 'nvme', 'usb'):
        sayaclar = []
        for islem in IS:
            io = eski[aygit][0][islem]['io']
            a, once = sec(eski, aygit, islem, io)
            b, sonra = sec(yeni, aygit, islem, io)
            sayaclar.extend((a, b))
            oran = 100*(1-sonra[1]/once[1])
            print(aygit, islem, *once, *sonra, f'{oran:.2f}', *(io.get(k, 0) for k in
                  ('okuma', 'yazma', 'sektor', 'bosalt')))
            sirali = [sayilan(r).most_common(10) for r in (a, b)]
            for i, ((x, m), (y, n)) in enumerate(zip(*sirali, strict=True), 1):
                siralar.append(f'{aygit}\t{islem}\t{i}\t{x}\t{m}\t{y}\t{n}')
        for isim in sorted(set().union(*sayaclar)):
            dokum.append('\t'.join([aygit, isim, *(str(r[isim]) for r in sayaclar)]))
    for ad, satirlar in [('komut', dokum), ('ilk10', siralar)]:
        (cikti/f'codex229_{ad}.tsv').write_text('\n'.join(satirlar)+'\n', encoding='utf-8', newline='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    _, kok, eski, yeni, cikti = sys.argv
    rapor(oku(Path(kok), eski), oku(Path(kok), yeni), Path(cikti))
