"""Aynı iki hesap yüküyle seri yankıyı AP beklemesinde ve dışında ölç."""
from pathlib import Path
from statistics import median
import os
from tempfile import TemporaryDirectory
from time import monotonic_ns

from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from bekle import bekle
from sabotaj104 import degistir, imaj
from smp_kahin import sayac, semboller
from surec_elf import derle


def olc(w, img, veri, yeni):
    sim = semboller(img.with_suffix('.elf'))
    with kabuk_ac(w/'vm', img, dosyalar=veri, ek=('-smp', '4', '-no-reboot')) as (c, q, _):
        def oku(ad):
            return sayac(q, w, sim[ad] if isinstance(ad, str) else ad)

        assert len(q.call('query-cpus-fast')) == oku('kas_adet') == 4
        c.komut('baslat yanki109', b'')
        for pid in (2, 3):
            c.komut('baslat yanki109 &', f'pid={pid}\n'.encode())
        tablo = oku('ael_isler')
        isler = [r for i in range(8) if (r := oku(tablo+8*i))]
        assert len(isler) == 2
        for r in isler:
            bekle('Hesap dilimi', lambda: oku(r+32), lambda n: n >= 4, surec=c.surec)
        assert sorted(oku(oku(r+144)+96) for r in isler) == [2, 3]
        once = [oku(r+32) for r in isler]
        sureler = []
        yuk = [os.getloadavg()[0]]
        for ch in b'echo '+b'abcdefghij'*6:
            t = monotonic_ns()
            c.yaz(bytes([ch]))
            assert c.bekle(bytes([ch])) == bytes([ch])
            sureler.append((monotonic_ns()-t)/1e6)
            yuk.append(os.getloadavg()[0])
        c.yaz(b'X\x7f\r\n')
        assert c.bekle(ISTEM) == b'X\x08 \x08\n'+b'abcdefghij'*6+b'\n'+ISTEM
        assert all(oku(r+32) > n for r, n in zip(isler, once))
        yanki = oku('av_ap_yanki') if 'av_ap_yanki' in sim else 0
        print('Yeni' if yeni else 'Önce', 'AP sırasında yankı', yanki, 'tuş', len(sureler),
              'yük', max(yuk), 'ortanca ms', 'ÖLÇÜLEMEDİ' if max(yuk)>20 else median(sureler),
              flush=True)
        for pid in (2, 3):
            c.komut(f'sonlandir %{pid}', b'')
            assert b'SONLANDIRILDI' in c.komut(f'bekle %{pid}')
        assert oku('ael_bos') == 3584 and not oku('ael_dolu')
        return yanki


def dene(w):
    d = 'build/codegen'
    elf = w/'yanki109.elf'
    derle(d, Path('tests/qemu/yanki109.kem'), elf, arm=True)
    veri = {'bin': {elf.name: elf.read_bytes()}}
    kaynak = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    eski = degistir(kaynak, 'eğer ara==256 { av_ap_girdi(); ara=0; }', '')
    once = imaj(w, eski, d)
    assert olc(w, once, veri, False) == 0
    yeni = w/'yeni'
    yeni.mkdir()
    assert olc(yeni, Path('build/kem_os.img').resolve(), veri, True) > 0, 'AP beklerken yankı yok'


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='y109-') as td:
        dene(Path(td).resolve())
