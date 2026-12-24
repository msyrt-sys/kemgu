"""Dört vCPU'lu UEFI konuğunda ağdan açılıştan yeniden başlatmaya seri döngü."""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess

from dalga36_ag_acilis_qemu import ovmf_http_ayar
from dalga36_donanim_qemu import qmp_aygitlari
from dalga36_pty_qemu import bekle, qemu_pty, uefi_komutu
from ag_acilis_imaj import uret
from ag_acilis_sunucu import sun
from dalga12_fat import Fat
from dalga12_imaj import KEMGU, gpt
from seri_kosucu import HAZIR, SeriKosucu
from surec_elf import derle
from surec_imaj import dosyali_fat


def kimligi_dogrula(qmp, rapor, sata):
    aygitlar = qmp_aygitlari([a for b in qmp.call('query-pci') for a in b['devices']])
    idler = {'intel': b'Ethernet e1000e', 'hda': b'HDA hda'}
    for a in aygitlar:
        if a['qdev_id'] not in idler:
            continue
        onek = (f"PCI_AYGIT 0000:{a['bus']:02x}:{a['slot']:02x}.{a['function']} "
                f"{a['id']['vendor']:04x}:{a['id']['device']:04x} ").encode()
        satir, = [s for s in rapor.splitlines() if s.startswith(onek)]
        assert satir.endswith(idler.pop(a['qdev_id'])), satir
    assert not idler, idler
    for isaret in (b'KLAVYE USB\n', b'FARE USB\n', b'DISK ahci0\n', f'BOLUM /diskler/sata0p1 {sata.start} {sata.count}\n'.encode(),
                   b'GOP_KIP ', b' AHCI ahci | Intel SATA AHCI\n'):
        assert isaret in rapor, (isaret, rapor[-1000:])


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], env={**os.environ, 'UEFI_YALNIZ_DERLE': '1',
                   'UEFI_CALISMA_DIZINI': str(w), 'UEFI_DERLEYICI': derleyici,
                   'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem'}, check=True, timeout=120)
    imaj = w / 'net'
    uret(w / 'k.elf', imaj)
    icerik = (imaj / 'CEKIRDEK.ELF').read_bytes()
    if sabotaj:
        (imaj / 'CEKIRDEK.ELF').write_bytes(icerik[:-1] + bytes([icerik[-1] ^ 1]))
    indir = w / 'indir.elf'
    derle(derleyici, 'test/kullanici/indir.kem', indir)
    fat = w / 'bos.fat'
    dosyali_fat(fat, {'bin': {'indir.elf': indir.read_bytes()}})
    sata, = gpt(w / 'sata.img', [(fat, 0, KEMGU)])
    with sun(imaj, tftp_port=0, http_port=0) as (_, http):
        port = http[1]
        qemu = uefi_komutu(w, '4G')
        qemu[qemu.index('q35')] = 'q35,i8042=off'
        qemu[qemu.index('tcg')] = 'tcg,thread=multi'
        qemu[qemu.index('-vga')+1] = 'std'
        ovmf_http_ayar(w / 'vars.fd', f'http://10.0.2.100:{port}/BOOTX64.EFI')
        qemu += ['-smp', '4', '-audiodev', 'none,id=ses', '-device', 'ich9-intel-hda,id=hda',
                 '-device', 'hda-duplex,audiodev=ses,bus=hda.0', '-device', 'qemu-xhci,id=x',
                 '-device', 'usb-kbd,bus=x.0', '-device', 'usb-mouse,bus=x.0',
                 '-netdev', f'user,id=lan,restrict=on,guestfwd=tcp:10.0.2.100:{port}-tcp:127.0.0.1:{port}',
                 '-device', 'e1000e,id=intel,netdev=lan,bootindex=1',
                 '-drive', f'file={sata.disk},if=none,id=veri,format=raw', '-device', 'ide-hd,drive=veri,bus=ide.0']
        with qemu_pty(w, qemu) as (p, qmp, hedef), (w / 'seri.jsonl').open('w', encoding='utf-8') as gunluk:
            with SeriKosucu(hedef, gunluk) as seri:
                islemciler = qmp.call('query-cpus-fast')
                bellek = qmp.call('query-memory-size-summary')
                assert len(islemciler) == 4 and bellek['base-memory'] == 4 * 1024**3, (islemciler, bellek)
                qmp.call('cont')
                ilk = seri.bekle(sure=75)
                assert b'KEMGU EFI AG IMI' in ilk and b'Start HTTP Boot over IPv4' in ilk, ilk[-500:]
                rapor = seri.komut('donanim rapor')
                (w / 'donanim.txt').write_bytes(rapor)
                kimligi_dogrula(qmp, rapor, sata)
                bekle('4 vCPU konuğunda DHCP', lambda: seri.komut('ag durum'),
                      lambda b: b'\nDHCP 3 ip 10.0.2.15 ' in b, sure=25, surec=p)
                bagla = seri.komut('bagla --yazilabilir sata0p1')
                assert b'\nHATA ' not in bagla, bagla[-400:]
                url = f'http://10.0.2.100:{port}/CEKIRDEK.ELF'
                indirme = seri.komut(f'calistir /diskler/sata0p1/bin/indir.elf {url} /diskler/sata0p1/indir.bin', sure=90)
                assert f'\nindir tamam {len(icerik)}\n'.encode() in indirme, indirme[-700:]
                seri.komut('sync')
                qmp.call('query-status')
                bas = len(qmp.olaylar)
                ikinci = seri.komut('yeniden', sure=75)
                assert b'Start HTTP Boot over IPv4' in ikinci and b'KEMGU EFI AG IMI' in ikinci and ikinci.endswith(HAZIR)
                qmp.call('query-status')
                reset = [o for o in qmp.olaylar[bas:] if o['event'] == 'RESET' and o['data'].get('guest')]
                assert len(reset) == 1 and reset[0]['data']['reason'] == 'guest-reset', reset
                assert b'\nikinci-kabuk\n' in seri.komut('echo ikinci-kabuk')
    veri = Fat(sata.read())
    ozet = hashlib.sha256(veri.get('/indir.bin')).hexdigest()
    assert ozet == hashlib.sha256(icerik).hexdigest(), f'AHCI HTTP SHA-256 uyuşmadı: {ozet}'
    veri.verify_info()
    print(f'{derleyici} 4 vCPU/4 GiB HTTP Boot, donanım, DHCP, AHCI SHA-256 {ozet} ve RESET OK', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
