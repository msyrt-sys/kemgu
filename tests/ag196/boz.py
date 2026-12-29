"""Üretim gövdesinin ayrı kopyasında derlenen bozmalar. Yalnız beklenen çıkışı kabul et."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def dene(w, ad, kod, cikis=0):
    yol = w/(ad+'.kem')
    yol.write_text(kod, encoding='utf-8', newline='')
    p = subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', yol], capture_output=True,
                       text=True, timeout=30)
    beklenen = f'HATA[çalıştır] {yol} exit={cikis}' if cikis else f'CHATGPT_DOGRULA OK {yol}'
    assert p.returncode == int(bool(cikis)) and beklenen in p.stdout.splitlines(), (p, beklenen)
    print(ad, 'çıkış', cikis)


def boz(w, ad, kod, kurallar):
    dene(w, ad, kod)
    for k, eski, yeni, rc in kurallar:
        assert kod.count(eski) == 1 and eski != yeni, eski
        dene(w, k, kod.replace(eski, yeni), rc)


def kos():
    with TemporaryDirectory(dir='build', prefix='boz196-') as d:
        w = Path(d)
        tcp = Path('drivers/ag/tcp.kem').read_text(encoding='utf-8')
        test = Path('tests/drivers/ag/tcp_akis196_test.kem').read_text(encoding='utf-8')
        boz(w, 'akis', tcp+'\n'+test.split('\n', 1)[1], [
            ('tam', 've s.kisa_son>=0 ve n<en_cok', 've n<en_cok', 2),
            ('kisa', 's.kisa_son=tcp_sira(seq+(n olarak tam64))', 's.kisa_son= -1', 3),
            ('onay', 's.onay veya s.sira_disi veya atla>0', 's.sira_disi veya atla>0', 7),
            ('delik', 's.onay veya s.sira_disi veya atla>0', 's.onay veya atla>0', 9),
        ])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kos()
