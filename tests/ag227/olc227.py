"""Dalga 207 sayacı ile tek vCPU KEMGU-OS kullanıcı ELF'ini ölç."""
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/cekirdek207')
import olc207 as q
from olc import parca

D = Path(__file__).resolve().parent
OKU = q.oku
IS = 'blok ctr gcm poly aead ssh_y ssh_a tls_y tls_a cha_y cha_a'.split()


def kaynak(arm):
    if arm:
        saat = parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
    else:
        saat = parca('runtime/mimari/x86_64/kem_pci_hw.kem', 'bm_tsc_oku').replace('bm_tsc_oku', 'masa_profil_saat')
    return saat + q.govde(OKU(q.KOK/'is.kem.in'), 'bildir')


def kos(w, pc, arm, kod, isler, ag=('-nic', 'none'), sure=45):
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    elf = q.derle207(w, arm, {'is': kaynak(arm)+kod})
    q.IS = isler
    imaj = Path('build/kem_os.img')
    ek, say = q.sayac(w, imaj.with_suffix('.elf') if arm else pc/'k.elf')
    d = w/'q'
    if arm:
        with q.kabuk_ac(d, imaj, dosyalar={'bin': elf}, ek=['-no-reboot', *ek], ag=ag) as (c, m, _):
            assert len(m.call('query-cpus-fast')) == 1 and not m.call('query-kvm')['enabled']
            ham = c.komut('baslat is', sure=sure)
            assert c.komut('sonuc') == b'0\n', (ham, c.seri.read_bytes()[-500:])
    else:
        with q.pc_ac(d, pc, elf, 1, ek, ag) as (m, p, seri), seri.open('rb') as f:
            c = q.Console(d, m, p, seri)
            assert len(m.call('query-cpus-fast')) == 1 and not m.call('query-kvm')['enabled']
            f.seek(0, 2)
            uart = q.SeriAkis(p, f)
            if 'none' not in ag:
                assert b'AG AYAR OK' in q.seri_komut(uart, 'ag ayarla 10.0.2.15/24 10.0.2.2')
            uart.gonder(b'calistir /diskler/usb0p2/bin/is.elf\r')
            ham = uart.bekle(b'KABUK_HAZIR\n', sure)
            assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$', ham), ham[-500:]
            c.expected = c.output()
            c.shutdown()
    sonuc = {}
    for ad, (k, u, agir) in say():
        assert u > 0 and k >= 0 and ad.encode()+b' ' in ham, (ad, ham)
        sonuc[ad] = (k+u)/isler[ad]
        print('arm64' if arm else 'x86_64', ad, k, u, round(sonuc[ad], 3), agir, flush=True)
    return sonuc


def mikro(arm, pc):
    with TemporaryDirectory(dir='build', prefix='a227-') as td:
        kod = OKU(D/'olc.kem.in')
        return kos(Path(td).resolve(), pc, arm, kod, dict.fromkeys(IS, 2048))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    for arm in (True, False):
        mikro(arm, Path('build/onbellek197_pc'))
