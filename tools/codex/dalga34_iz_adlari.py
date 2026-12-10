"""x86 sistem çağrısı adlarını ABI tablosundan üret."""
import argparse
from pathlib import Path
import re
from struct import pack

ROOT = Path(__file__).resolve().parents[2]
ABI = ROOT / 'belgeler/KEMGU_OS_Syscall_ABI.md'
TABLO = ROOT / 'boot/iz_adlari.dat'
SINIR = 120


def uret():
    adlar = {}
    for satir in ABI.read_text(encoding='utf-8').splitlines():
        m = re.fullmatch(r'\| (\d+) \| ([a-z_]+) \| .+ \| (.+) \|', satir)
        if m is None or 'x86_64' not in m[3]:
            continue
        no = int(m[1])
        if not 0 <= no < SINIR or no in adlar:
            raise ValueError(f'Geçersiz x86 çağrı numarası {no}')
        adlar[no] = m[2]
    assert adlar.get(40) == 'abi_surumu' and adlar.get(44) == 'yaz'
    veri = bytearray(SINIR * 2)
    for no, ad in sorted(adlar.items()):
        veri[2*no:2*no+2] = pack('<H', len(veri))
        veri.extend(ad.encode('ascii') + b'\0')
    return bytes(veri)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--yaz', action='store_true')
    a = p.parse_args()
    veri = uret()
    if a.yaz:
        TABLO.write_bytes(veri)
    elif TABLO.read_bytes() != veri:
        raise SystemExit('İz adları kullanıcı ABI tablosundan farklı')
