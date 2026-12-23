"""Gerçek donanım kılavuzundaki komutları aynı taşıma ile QEMU'da çalıştır."""

import argparse
import hashlib
from pathlib import Path
import re
import shlex
from string import Template
import subprocess

from dalga36_ag_acilis_qemu import http_kahin, ovmf_http_ayar, tftp_kahin
from dalga36_pty_qemu import bekle, qemu_pty, uefi_komutu

BELGE = Path('belgeler/Gercek_Donanim_Seri_Dongu.md')
ORNEK = re.compile(r'^<!-- dalga36-paket: (\w+) -->\n```sh\n(.*?)\n```$', re.M | re.S)


def komutlar(sabotaj):
    belge = BELGE.read_text(encoding='utf-8')
    if sabotaj:
        assert belge.count("--komut 'ag durum'") == 1
        belge = belge.replace("--komut 'ag durum'", "--komut 'ag durumm'")
    ornek = dict(ORNEK.findall(belge))
    assert set(ornek) == {'imaj', 'sunucu', 'seri'} and belge.count('<!-- dalga36-paket:') == len(ornek)
    return {ad: [Template(s) for s in shlex.split(ham.replace('\\\n', ' '))] for ad, ham in ornek.items()}


def argv(komut, **deger):
    return [k.substitute(deger) for k in komut]


def kos(w, derleyici, sabotaj):
    komut = komutlar(sabotaj)
    w.mkdir(parents=True, exist_ok=True)
    imaj = w / 'imaj'
    subprocess.run(argv(komut['imaj'], IMAJ=imaj, DERLEYICI=derleyici), check=True, timeout=100)
    ozet = hashlib.sha256((imaj / 'BOOTX64.EFI').read_bytes()).digest()
    yerel = argv(komut['sunucu'], IMAJ=imaj, SPARK_IPV4='127.0.0.1', TFTP_PORT=0, HTTP_PORT=0)
    with (w / 'sunucu.log').open('wb') as f:
        sun = subprocess.Popen(yerel, stdout=f, stderr=subprocess.STDOUT)
        try:
            isaret = re.compile(rb'^TFTP 127\.0\.0\.1:(\d+) HTTP 127\.0\.0\.1:(\d+)\n')
            m = bekle('Kılavuz sunucusu dinliyor', lambda: isaret.match((w / 'sunucu.log').read_bytes()), surec=sun)
            tftp, http = map(int, m.groups())
            tftp_kahin(('127.0.0.1', tftp), ozet)
            http_kahin(('127.0.0.1', http), ozet)
            qemu = uefi_komutu(w)
            ovmf_http_ayar(w / 'vars.fd', f'http://10.0.2.100:{http}/BOOTX64.EFI')
            qemu += ['-netdev', f'user,id=lan,restrict=on,guestfwd=tcp:10.0.2.100:{http}-tcp:127.0.0.1:{http}',
                     '-device', 'e1000e,netdev=lan,bootindex=1', '-device', 'qemu-xhci,id=x']
            gunluk = w / 'seri.jsonl'
            with qemu_pty(w, qemu) as (proc, qmp, hedef), (w / 'seri.txt').open('wb') as seri:
                with subprocess.Popen(argv(komut['seri'], HEDEF=hedef, SERI_GUNLUGU=gunluk),
                                      stdout=seri, stderr=subprocess.STDOUT) as kosucu:
                    try:
                        bekle('Kılavuz seri günlüğü', gunluk.is_file, surec=kosucu)
                        qmp.call('cont')
                        assert kosucu.wait(timeout=45) == 0, (w / 'seri.txt').read_bytes()[-500:]
                    finally:
                        if kosucu.poll() is None:
                            kosucu.kill()
                    qmp.call('query-status')
                    reset = [o for o in qmp.olaylar if o['event'] == 'RESET' and o['data'].get('guest')]
                    assert proc.poll() is None and len(reset) == 1 and reset[0]['data']['reason'] == 'guest-reset', reset
            sonuc = (w / 'seri.txt').read_bytes()
            assert sonuc.count(b'KEMGU EFI AG IMI') == 2 and b'\nikinci-acilis\n' in sonuc, sonuc[-500:]
            assert b'\nPCI_AYGIT ' in sonuc and b'\nACPI_TABLO FACP ' in sonuc, sonuc[-500:]
            assert b'\nDHCP 3 ip 10.0.2.15' in sonuc and b'\nHATA bilinmeyen komut\n' not in sonuc, 'Kılavuz ağ durumunu ölçemedi'
        finally:
            sun.terminate()
            sun.wait(timeout=5)
    print(f'{derleyici} kılavuz imaj, sunucu, seri rapor ve yeniden açılış OK', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    parser.add_argument('derleyici')
    parser.add_argument('--sabotaj', action='store_true')
    a = parser.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
