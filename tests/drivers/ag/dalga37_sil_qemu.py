"""Oturum kapanırken aynı fiziksel anahtar tamponlarının sıfırlandığını ölç."""

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import socket
import struct
import subprocess
from tempfile import TemporaryDirectory

from dalga37_openssh_qemu import sshd, uret
from dalga37_ssh_qemu import SurecConsole, boot, derle, imajlar, sunucu, wait_for
from surec_kahin import ADRES, SAYFA


def sanal_oku(c, kok, adres, boy):
    veri = bytearray()
    while boy:
        sayfa = kok
        for bit in (39, 30, 21, 12):
            pte, = struct.unpack('<Q', c.mem(sayfa + ((adres >> bit) & 511) * 8, 8))
            assert pte & 7 == 7
            sayfa = pte & ADRES
        ofset = adres % SAYFA
        n = min(boy, SAYFA - ofset)
        veri.extend(c.mem(sayfa + ofset, n))
        adres += n
        boy -= n
    return veri


def tamponlar(c, kok, oturum, kip):
    # SshOturum fd/tampon ile başlar. İki SshSifre yapısının her biri
    # kip, hizalama ve beş dizi işaretçisi taşır.
    alanlar = []
    for ofset in (16, 64):
        sayi, *diziler = struct.unpack('<i4x5Q', sanal_oku(c, kok, oturum + ofset, 48))
        assert sayi == kip
        # (öğe, bayt): ChaCha20 ana ve başlık anahtarları, AES sayacı, HMAC durumu ve 11 turun dilimleri.
        bos = (0, 0)
        boylar = ((8, 4), (8, 4), bos, bos, bos) if kip == 1 else (bos, bos, (2, 8), (16, 4), (88, 8))
        alanlar.extend(zip(diziler, boylar))
    alanlar.extend((struct.unpack('<Q', sanal_oku(c, kok, oturum + o, 8))[0], (32, 1))
                   for o in (152, 168))
    sonuc = []
    for dizi, beklenen in alanlar:
        if beklenen[0]:
            veri, boy, kapasite, genislik = struct.unpack('<Q3I', sanal_oku(c, kok, dizi, 20))
            assert (boy, genislik) == beklenen and kapasite >= boy, (boy, genislik, beklenen)
            sonuc.append((veri, boy * genislik))
    assert len(set(sonuc)) == len(sonuc)
    return sonuc


def denetle(c, port, acik, kip):
    bas = c.ser.stat().st_size
    c.input(f'ssh_kex {port} {base64.b64decode(acik)[-32:].hex()}')
    once = wait_for(c.p, lambda: re.search(r'SSH SİL ÖNCE (\d+)\n'.encode(),
                                           c.ser.read_bytes()[bas:]), seconds=35)
    oturum = int(once[1])
    # Tek kullanıcı süreci olan kâhin klavye beklerken gerçek CR3'ünü al.
    def bekleyen_kok():
        tablo = c.mem(c.symbols['kdl_dilim_tablo'], 8 * 272)
        for yuva in range(8):
            durum, _, _, _, kok = struct.unpack_from('<5Q', tablo, yuva * 272 + 160)
            if durum == 7:
                return kok

    kok = wait_for(c.p, bekleyen_kok, seconds=5)
    alanlar = tamponlar(c, kok, oturum, kip)
    assert all(any(sanal_oku(c, kok, p, n)) for p, n in alanlar), 'Anahtarlar önceden dolu olmalı'
    c.vurus('spc')
    sonra = wait_for(c.p, lambda: re.search(r'SSH SİL SONRA (\d+)\n'.encode(),
                                            c.ser.read_bytes()[bas:]), seconds=15)
    assert oturum == int(sonra[1])
    kalan = [i for i, (p, n) in enumerate(alanlar) if any(sanal_oku(c, kok, p, n))]
    c.vurus('spc')
    wait_for(c.p, lambda: re.search(rb'\[ssh_kex\.elf pid=\d+ cikis=0\]', c.ser.read_bytes()[bas:]))
    if not kalan:
        print(f'QMP: kip {kip}, {len(alanlar)} dolu anahtar tamponu kapatınca tamamen sıfır', flush=True)
    return kalan


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    kaynak = w / 'ssh_kex.kem'
    kaynak.write_bytes(Path(__file__).with_name('dalga37_sil_konuk.kem.in').read_bytes())
    ulasim = None
    if sabotaj:
        ulasim = w / 'kem_ssh_sil_sabotaj.kem'
        kod = Path('runtime/kullanici/x86_64/kem_ssh_ulasim.kem').read_text(encoding='utf-8')
        once = 'işlev ssh_kapat(s: &değişken SshOturum) {\n    ssh_sifre_sil(&değişken s.giden);'
        assert kod.count(once) == 1
        ulasim.write_text(kod.replace(once, once.split('\n')[0]), encoding='utf-8')
    elf = w / 'ssh_kex.elf'
    derle(derleyici, kaynak, elf, ssh_ulasim=ulasim)
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
        **os.environ, 'UEFI_DERLEYICI': derleyici, 'UEFI_CALISMA_DIZINI': str(w),
        'UEFI_YALNIZ_DERLE': '1', 'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem',
    })
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()})
    net = ('-netdev', 'user,id=n0', '-device', 'e1000,id=nic0,netdev=n0')
    with TemporaryDirectory(prefix='sil-', dir=w) as gecici, ThreadPoolExecutor(max_workers=1) as havuz:
        dizin = Path(gecici)
        host = dizin / 'paramiko'
        acik = uret(host).split()[1]
        with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli='max,+rdrand') as (q, p, seri):
            c = SurecConsole(w, q, p, seri)
            wait_for(p, lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little') == 3, seconds=15)
            with socket.socket() as s:
                s.bind(('127.0.0.1', 0))
                s.listen(1)
                s.settimeout(35)
                es = havuz.submit(sunucu, s, host, False, False)
                aes_kalan = denetle(c, s.getsockname()[1], acik, 2)
                es.result(timeout=25)
            with sshd(dizin) as (port, _, acik, _, _):
                chacha_kalan = denetle(c, port, acik, 1)
            c.expected = c.output()
            c.shutdown()
    assert not (aes_kalan or chacha_kalan), f'QMP: sıfırlanmayan tamponlar AES={aes_kalan}, ChaCha20={chacha_kalan}'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
