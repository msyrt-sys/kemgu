"""KEMGU ARM konuğunu seçilen hızlandırıcıyla bir seri satırına kadar çalıştırır."""
from contextlib import contextmanager
import argparse
import math
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path


def hizlandirici(istek=None):
    istek = istek or os.environ.get('KEMGU_ARM_HIZ', 'auto')
    if istek not in ('auto', 'tcg', 'kvm'):
        raise ValueError(f'KEMGU_ARM_HIZ geçersiz: {istek}')
    kvm = (platform.system() == 'Linux' and platform.machine().lower() in ('aarch64', 'arm64')
           and os.access('/dev/kvm', os.R_OK | os.W_OK))
    if istek == 'kvm' and not kvm:
        raise ValueError('KVM istendi: Linux ARM64 ve okunabilir/yazılabilir /dev/kvm gerekli')
    return 'kvm' if kvm and istek != 'tcg' else 'tcg'


def komut(secenekler, *, hiz=None, gic=None):
    hiz = hizlandirici(hiz)
    if gic is None:
        gic = 3 if hiz == 'kvm' else 2
    if gic not in (2, 3) or (hiz == 'kvm' and gic != 3):
        raise ValueError(f'ARM {hiz} ile GICv{gic} desteklenmiyor')
    print(f'ARM QEMU {hiz} GICv{gic}', file=sys.stderr, flush=True)
    return ['qemu-system-aarch64', '-accel', hiz, '-M', f'virt,gic-version={gic}',
            '-cpu', 'host' if hiz == 'kvm' else 'cortex-a72', *secenekler]


@contextmanager
def qemu_ac(cmd, **ayar):
    """Seri ve QMP kapılarının QEMU sürecini aynı çıkış sözleşmesiyle yönetir."""
    bas = time.monotonic()
    hiz = cmd[cmd.index('-accel') + 1]
    with subprocess.Popen(cmd, **ayar) as p:
        try:
            yield p
        finally:
            once = p.poll()
            if once is None:
                p.terminate()
                try:
                    p.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
            print(f'ARM QEMU {hiz} rc={p.returncode} süre={time.monotonic()-bas:.3f} sn',
                  file=sys.stderr, flush=True)
        # Konuk kendiliğinden çıkmışsa gerçek rc geçerlidir. Linux SIGTERM ve
        # Windows TerminateProcess yalnız host başarıyı ölçüp durdurduğunda olağan.
        if once not in (None, 0) or (os.name != 'nt' and p.returncode not in (0, -15)):
            raise RuntimeError(f'QEMU başarısız: {p.returncode}')


def kos(secenekler, seri, son, sure, girdi=False, hiz=None, gic=None, istem=None, pass_fds=(), bekle=None):
    desen = re.compile(son.encode())
    cmd = komut([*secenekler, '-monitor', 'none', '-serial', 'stdio'], hiz=hiz, gic=gic)
    satirlar = iter(sys.stdin.buffer.readlines()) if istem else None
    giris = subprocess.PIPE if istem else (None if girdi else subprocess.DEVNULL)
    son_istem = -1
    bas = time.monotonic()
    # Ayrı dosya tanıtıcıları: konuk yazarken host yalnız yeni gelen baytları okur.
    with seri.open('wb') as cikti, seri.open('rb') as okunan:
        # [D-882] pass_fds: önceden BAĞLI soket uçları (ör. `-netdev stream,addr.type=fd`) QEMU'ya devredilir.
        with qemu_ac(cmd, stdin=giris, stdout=cikti, pass_fds=tuple(pass_fds)) as p:
            kalan_satir = b''
            bulundu = False
            while True:
                rc = p.poll()
                parcalar = (kalan_satir + okunan.read()).split(b'\n')
                kalan_satir = parcalar.pop()
                # İstem satır sonu içermez. Aynı dosya konumuna iki komut gönderme.
                if istem and rc is None and kalan_satir == istem and okunan.tell() != son_istem:
                    son_istem = okunan.tell()
                    satir = next(satirlar, None)
                    if satir is not None:
                        p.stdin.write(satir)
                        p.stdin.flush()
                    elif not p.stdin.closed:
                        p.stdin.close()
                if rc is not None and kalan_satir:
                    parcalar.append(kalan_satir)
                if any(desen.fullmatch(s.rstrip(b'\r')) for s in parcalar):
                    bulundu = True
                    break
                kalan = sure - (time.monotonic() - bas)
                if rc is not None or kalan <= 0:
                    break
                try:
                    p.wait(timeout=min(0.02, kalan))
                except subprocess.TimeoutExpired:
                    pass
            # [D-882] bekle: seri satır görüldükten sonra konak tarafında bitmesi gereken bir ölçüm (ör. QEMU'nun
            # soket arka ucuna iletilecek çerçeve) varsa QEMU, olay gelene kadar (üst sınır içinde) ÖLDÜRÜLMEZ.
            if bulundu and bekle is not None:
                bekle.wait(max(0.0, sure - (time.monotonic() - bas)))
            if not bulundu:
                raise RuntimeError(f'Beklenen seri satırı gelmedi (üst sınır {sure} sn, {seri}): {son}')



def main():
    if sys.argv[1:] == ['--matris']:
        try:
            secilen = hizlandirici()
        except ValueError as hata:
            sys.exit(str(hata))
        print('tcg:2 tcg:3' + (' kvm:3' if secilen == 'kvm' else ''))
        return
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--hiz', choices=('auto', 'tcg', 'kvm'))
    a.add_argument('--gic', choices=(2, 3), type=int)
    a.add_argument('--sure', type=float, required=True)
    a.add_argument('--son', required=True)
    a.add_argument('--seri', type=Path, required=True)
    giris = a.add_mutually_exclusive_group()
    giris.add_argument('--girdi', action='store_true')
    giris.add_argument('--istem', type=str.encode, help='Her seri isteminde stdin’den bir satır gönder')
    a.add_argument('qemu', nargs=argparse.REMAINDER)
    v = a.parse_args()
    if not math.isfinite(v.sure) or v.sure <= 0 or not v.qemu or v.qemu[0] != '--':
        a.error('Pozitif --sure ve -- sonrasında QEMU seçenekleri gerekli')
    try:
        kos(v.qemu[1:], v.seri, v.son, v.sure, v.girdi, v.hiz, v.gic, v.istem)
    except (ValueError, OSError, RuntimeError, re.error) as hata:
        a.exit(1, f'ARM QEMU hata: {hata}\n')


if __name__ == '__main__':
    main()
