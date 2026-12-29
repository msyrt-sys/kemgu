"""Aynı imajla iki bağımsız, sıralı ve dışa kapalı OVMF koşusu."""
from contextlib import contextmanager
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from dalga76 import DATA, ESP, gop_kipi, gpt, oku, oturum, pxe
from dalga73_pxe import karma


@contextmanager
def makine(d, imaj, nvme):
    (d/'bos').mkdir()
    fat = d/'bos.fat'
    fat.write_bytes(oku(d/'bos'))
    cmd = pxe(d, imaj)+['-no-reboot', '-smp', '2']
    cmd[cmd.index('q35')] = 'q35,i8042=off'
    cmd[cmd.index('-device')+1] = 'e1000e,netdev=lan,bootindex=1'
    cmd[cmd.index('-vga')+1] = 'std'
    cmd[cmd.index('-netdev')+1] += ',hostfwd=tcp:127.0.0.1:0-:9001'
    gop_kipi(d/'vars.fd', (1024, 768))
    diskler = {'u': ('usb-storage,bus=x.0,bootindex=2', ESP)}
    if nvme:
        diskler['n'] = ('nvme,serial=K157', DATA)
    once = {}
    for ad, (aygit, tur) in diskler.items():
        yol = d/(ad+'.img')
        gpt(yol, [(fat, 0, tur)])
        once[yol] = karma(yol)
        cmd.extend(['-drive', f'if=none,file={yol},format=raw,id={ad}',
                    '-device', f'{aygit},drive={ad}'])
    with oturum(d, cmd, True) as (q, s):
        ag = q.call('human-monitor-command', {'command-line': 'info usernet'})
        port = int(re.search(r'HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s+\S+\s+9001', ag)[1])
        q.call('cont')
        yield s, port
        sayac = {a['device']: a['stats'] for a in q.call('query-blockstats')}
        for ad in diskler:
            r = sayac[ad]
            assert r['rd_operations'] > 0
            assert not any(r.get(k, 0) for k in ('wr_operations', 'wr_bytes', 'failed_wr_operations',
                                                'invalid_wr_operations', 'unmap_operations', 'wr_merged'))
            print(ad, 'okuma', r['rd_operations'], 'yazma', r['wr_operations'])
    assert all(karma(yol) == ozet for yol, ozet in once.items())


def dene(d, imaj, nvme, commit):
    from datetime import date
    from tek_kosu import Gunluk, rapor
    from kanit157 import GECTI, YOK, ayikla, sonuc

    ayar = dict(beklenen=commit, tarih=date.today().isoformat(), fiziksel=False, dakika=5)
    g = Gunluk(d/'ham.jsonl', ayar)
    gorulen = set()
    with makine(d, imaj, nvme) as (s, port):
        while True:
            ham = s.bekle(b'\n', sure=180)
            if ham.startswith((b'DISK nvme0', b'DISK usb0')):
                gorulen.add(ham.split()[1])
            satir = ayikla(ham)
            if satir:
                g.ekle('seri', satir)
                if satir in ('M120 HATA', 'ACILIS HATASI') or satir.startswith('G157 SONRA '):
                    break
        assert b'usb0' in gorulen and (b'nvme0' in gorulen) == nvme, gorulen
        g.ag('127.0.0.1', port)
        r = sonuc(g.v, ayar, g.olay)
        rapor(g)
        assert g.olay.get('tcp') == GECTI
        assert all(r[k][0] == GECTI for k in ('H5.1', 'H5.6', 'H6.1', 'H6.2'))
        assert r['H6.5'][0] == YOK and r['H5.7'][1].startswith('DHCP 3')
        assert r == sonuc(Gunluk(g.yol).v, ayar, g.olay)
        assert len((d/'kayit_onerisi.tsv').read_bytes().splitlines()) == 1


def main():
    from imaj157 import kur
    with TemporaryDirectory(dir='build', prefix='q157-') as td:
        w = Path(td).resolve()
        imaj = w/'pxe'
        commit = kur(imaj, '10.0.2.2', 5)
        for nvme in (False, True):
            d = w/('nvme' if nvme else 'usb')
            d.mkdir()
            print('NVMe', nvme)
            dene(d, imaj, nvme, commit)
    print('G157 OVMF 2/2')


if __name__ == '__main__':
    main()
