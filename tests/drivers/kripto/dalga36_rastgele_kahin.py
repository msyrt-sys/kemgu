"""RDRAND bulunan/bulunmayan iki QEMU konuğunda üreticiyi doğrula."""

import argparse
import hashlib
from pathlib import Path
import subprocess

from dalga36_kripto_kahin import KONUK, STDLIB, arm_komutu, chacha


def kos(w, derleyici, sabotaj, arm):
    w.mkdir(parents=True, exist_ok=True)
    kod = (STDLIB / 'drbg_chacha20.kem').read_text(encoding='utf-8')
    if sabotaj:
        gercek = 'akim(d.anahtar,d.sayac,d.nonce,blok)'
        assert kod.count(gercek) == 1
        kod = kod.replace(gercek, 'akim(drbg_kelime_sifir(8),0,d.nonce,blok)')
    sabit = KONUK.with_name('dalga36_rastgele_sabit.kem.in').read_text(encoding='utf-8')
    konuk = KONUK.with_name('dalga36_rastgele_konuk.kem.in').read_text(encoding='utf-8')
    if arm:
        konuk = 'işlev main() -> tam32 { k36_rastgele_sabit(); k36_cikti("RNG BITTI"); kem_qemu_cik(0); ver 0; }'
    kaynak = w / 'rastgele.kem'
    ortak = '\n'.join((STDLIB / ad).read_text(encoding='utf-8') for ad in ('sifre.kem', 'karma.kem'))
    kaynak.write_text(ortak + '\n' + kod + '\n' + KONUK.read_text(encoding='utf-8') + '\n' +
                      sabit + '\n' + konuk, encoding='utf-8')
    if arm:
        komut = arm_komutu(w, derleyici, kaynak)
    else:
        subprocess.run(['bash', str(KONUK.with_name('dalga36_kripto_derle.sh')), str(w), derleyici,
                        str(kaynak)], check=True, timeout=120)
    ozet = hashlib.sha256(bytes(range(32))).digest()
    anahtar = b''.join(ozet[i:i+4][::-1] for i in range(0, 32, 4))
    ilk = chacha(anahtar, bytes(12), 0, bytes(64))
    ikinci = chacha(ilk[32:], bytes(12), 1, bytes(64))
    bilinen = (ilk[:32]+ikinci[:32]).hex()
    if arm:
        r = subprocess.run([*komut, '-display', 'none', '-monitor', 'none', '-serial', 'stdio', '-nic', 'none'],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=45, check=True)
        (w / 'seri.log').write_bytes(r.stdout)
        satirlar = r.stdout.decode('utf-8', errors='replace').splitlines()
        assert 'RNG BITTI' in satirlar and 'RNG/KISA RED' in satirlar, satirlar
        if sabotaj:
            assert 'RNG/BILINEN RED rastgele blok tekrari' in satirlar, satirlar
            assert 'RNG/BILINEN KILIT rastgele saglik' in satirlar, satirlar
        else:
            assert f'RNG/BILINEN {bilinen}' in satirlar, satirlar
        print(f'{derleyici} ARM64 DRBG sabit tohum {"tekrar reddi" if sabotaj else "birebir"}', flush=True)
        return int(sabotaj)
    for acik in (False, True):
        model = f'max,rdseed=off,rdrand={"on" if acik else "off"}'
        q = subprocess.run(['qemu-system-x86_64', '-M', 'q35', '-cpu', model, '-m', '256M',
                            '-display', 'none', '-monitor', 'none', '-serial', 'stdio', '-nic', 'none',
                            '-no-reboot', '-device', 'isa-debug-exit,iobase=0xf4,iosize=0x04', '-kernel', str(w/'k.elf')],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=12, check=False)
        (w / f'kaynak-{int(acik)}.seri').write_bytes(q.stdout)
        satirlar = q.stdout.decode('utf-8', errors='replace').splitlines()
        assert q.returncode == 1 and 'RNG BITTI' in satirlar, (q.returncode, satirlar)
        assert f'RNG/KAYNAK 0{int(acik)}' in satirlar and 'RNG/KISA RED' in satirlar, satirlar
        if sabotaj:
            assert 'RNG/BILINEN RED rastgele blok tekrari' in satirlar, satirlar
            assert 'RNG/CANLI RED rastgele blok tekrari' in satirlar, satirlar
            assert 'RNG/BILINEN KILIT rastgele saglik' in satirlar, satirlar
            assert 'RNG/CANLI KILIT rastgele saglik' in satirlar, satirlar
        else:
            assert f'RNG/BILINEN {bilinen}' in satirlar, satirlar
            canli, = [bytes.fromhex(x.split()[-1]) for x in satirlar if x.startswith('RNG/CANLI ')]
            assert len(canli) == 64 and canli[:32] != canli[32:] and canli != bytes(64), satirlar
        print(f'{derleyici} RDRAND={int(acik)} {"tekrar reddedildi" if sabotaj else "DRBG ve yeniden anahtarlama doğrulandı"}', flush=True)
    return int(sabotaj)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    p.add_argument('--arm64', action='store_true')
    a = p.parse_args()
    raise SystemExit(kos(a.dizin, a.derleyici, a.sabotaj, a.arm64))
