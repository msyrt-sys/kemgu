#!/usr/bin/env python3
"""Üretken sınamanın bulduğu AÇIK kusurların en küçük örnekleri (test/uretken_acik).

Her dosyanın ilk satırı doğru sonucu söyler: `// beklenen: RET` (reddedilmeli) ya da `// beklenen: <çıkış kodu> <çıktı sözcükleri>`.
İkinci satırdaki `// ölçülen:` bilgi içindir. Örnek doğru sonucu vermeye başlarsa kusur kapanmıştır ve kapı kırmızı olur:
LOOP maddesi kapatılır, dosya kalıcı korpusa taşınır, `uretken_karma.py` `ACIK`/`ACIK_IHLAL` listesindeki biçim silinir
(yoksa üretici o biçimi hiç sınamaz). Başlığı olmayan dosya, bir örneğin modülüdür."""
import argparse
from pathlib import Path
import sys

import sinirli


def olc(a, yol, is_dizini):
    c = sinirli.kos([a.derleyici, '--checkdump', yol], 10)
    h = c.cikti.decode('utf-8', 'replace').split()
    if c.durum or c.kod not in (0, 1) or not h:
        return f'DERLEYİCİ {c.durum or c.kod}'
    if h[0] != 'OK':
        return 'RET '+h[0]
    ll, ikili = is_dizini/f'{yol.stem}.ll', is_dizini/f'{yol.stem}.exe'
    with ll.open('wb') as f:
        c = sinirli.kos([a.derleyici, '--llvm', yol], 10, stdout=f)
    if c.kod:
        return f'ÜRETİM {c.durum or c.kod} '+c.hata.decode('utf-8', 'replace').strip()[:160]
    c = sinirli.kos(['clang', '-w', '-x', 'ir', ll, '-x', 'none', a.runtime, '-o', ikili, '-lm', '-lpthread'], 120)
    if c.kod:
        s = [x for x in c.hata.decode('utf-8', 'replace').split('\n') if 'error:' in x or 'undefined' in x]
        return 'IR '+(s[0].split('error: ')[-1][:160] if s else c.durum)
    c = sinirli.kos([ikili], 10)
    return ' '.join([str(c.durum or c.kod), *c.cikti.decode('utf-8', 'replace').split()])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--runtime', default='build/kdl_runtime.o')
    p.add_argument('--dizin', type=Path, default=Path('test/uretken_acik'))
    p.add_argument('--cikti', type=Path, default=Path('build/uretken_acik'))
    p.add_argument('--yaz', action='store_true', help='her örneğin ölçülen sonucunu yaz')
    a = p.parse_args()
    a.cikti.mkdir(parents=True, exist_ok=True)
    n = kapanan = 0
    for yol in sorted(a.dizin.glob('*.kem')):
        ilk = yol.read_text(encoding='utf-8').split('\n')[0]
        if not ilk.startswith('// beklenen: '):
            continue
        n += 1
        bek, olculen = ilk[13:].strip(), olc(a, yol, a.cikti)
        if a.yaz:
            print(f'{yol.stem}: beklenen {bek} | ölçülen {olculen}')
        if olculen == bek or bek == 'RET' and olculen.startswith('RET '):
            kapanan += 1
            print(f'KAPANDI {yol}: artık doğru ({olculen}). LOOP maddesini kapat, örneği kalıcı korpusa taşı, üreticinin açık listesinden biçimi sil.')
    if not n:
        sys.exit(f'{a.dizin}: örnek yok')
    print(f'üretken açık kusurlar: {n} örnek, {kapanan} kapanmış')
    sys.exit(kapanan > 0)


if __name__ == '__main__':
    main()
