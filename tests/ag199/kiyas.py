"""Aynı slirp, aygıt, uygulama onayı ve CPU ile yalın TCP karşılaştırması."""
import argparse
import os
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory

import alis
from bekle import bekle, qmp_baglan
from dalga12_kahin import Qmp
from olcum import AG, konuk, program, sunucu
from qemu_arm import komut, qemu_ac


def yalin(w, cpu, veri):
    with (alis.sunucu(veri, None) if veri else sunucu(True)) as t:
        port = t.server_address[1]
        imaj = w/'yalin.img'
        betik = w/'yalin.ld'
        betik.write_text('SECTIONS { . = 0x40080000; .text : { *(.text.start) *(.text*) } }',
                         encoding='utf-8', newline='')
        subprocess.run(['clang', '-target', 'aarch64-none-elf', '-nostdlib', '-ffreestanding',
                        f'-DTERS={int(bool(veri))}', '-O3', '-mgeneral-regs-only', '-Wall', '-Werror', f'-DPORT={port}',
                        '-Wl,--oformat=binary', '-T', betik, 'tests/ag199/yalin.c', '-o', imaj], check=True)
        seri, soket = w/'seri', w/'qmp'
        disk = w/'disk.img'
        with disk.open('wb') as f:
            f.truncate(1024*1024)
        argv = komut(['-display', 'none', '-kernel', str(imaj), '-monitor', 'none', '-S',
                      '-qmp', f'unix:{soket},server=on,wait=off', *AG,
                      '-global', 'virtio-mmio.force-legacy=false', '-drive', f'file={disk},format=raw,if=none,id=d0',
                      '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio', '-no-reboot'])
        with seri.open('wb') as f, qemu_ac(argv, stdout=f, stdin=subprocess.DEVNULL) as proc:
            with qmp_baglan(soket, proc) as s, s.makefile('wb', buffering=0) as fw, s.makefile('rb') as fr:
                q = Qmp(fw, fr)
                assert q.call('query-kvm')['enabled']
                vcpu, = q.call('query-cpus-fast')
                os.sched_setaffinity(vcpu['thread-id'], {cpu})
                q.call('cont')
                bekle('yalın', seri.read_bytes, lambda b: b'!' in b or b'999\n' in b,
                      sure=12, surec=proc, bildirim=seri)
            b = seri.read_bytes()
            print('Yalın', b)
            assert b.endswith(b'!')
            ozellik, hz, kisa, uzun = map(int, b[:-1].splitlines())
            print('Özellik', hex(ozellik))
            return dict(tcp_akis=kisa*1e9/hz, buyuk=uzun*1e9/hz)


def ana():
    p = argparse.ArgumentParser()
    p.add_argument('--ters', action='store_true')
    p.add_argument('--cpu', type=int, default=min(os.sched_getaffinity(0)))
    p.add_argument('--tekrar', type=int, default=1)
    p.add_argument('imaj', nargs='*', type=Path)
    a = p.parse_args()
    assert a.tekrar > 0 and a.cpu in os.sched_getaffinity(0)
    os.environ['KEMGU_ARM_HIZ'] = 'kvm'
    with TemporaryDirectory(dir='build', prefix='a199-') as d:
        w = Path(d).resolve()
        veri = alis.desen(alis.UZUN) if a.ters else None
        girdi = alis.istemci(w, True) if veri else program(w, True)
        tablo = {k: [] for k in ['yalin', *a.imaj]}
        for i in range(a.tekrar):
            for j, k in enumerate(list(tablo)[::1 if i % 2 == 0 else -1]):
                yer = w/f't{i}-{j}'
                yer.mkdir()
                if k == 'yalin':
                    olcu = yalin(yer, a.cpu, veri)
                elif veri:
                    kisa, uzun = alis.al(yer, k, girdi, veri, a.cpu)
                    olcu = dict(tcp_akis=kisa*1e6, buyuk=uzun*1e6)
                else:
                    olcu = konuk(yer, k, girdi, a.cpu, False)
                tablo[k].append(olcu)
        for ad in ('tcp_akis', 'buyuk'):
            print(ad, {str(k): median(x[ad] for x in satir)/1e6 for k, satir in tablo.items()})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    ana()
