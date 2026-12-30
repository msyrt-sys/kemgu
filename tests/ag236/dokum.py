"""Bağ erişimlerini LLVM satırı ve bağlı çekirdeğin komut adresiyle eşle."""
from collections import Counter, defaultdict
from pathlib import Path
import re
import subprocess
import sys


def dokum(ir, elf):
    alanlar = defaultdict(Counter)
    satirlar = defaultdict(list)
    for i, satir in enumerate(ir.read_text(encoding='utf-8').splitlines(), 1):
        if satir.startswith('define '):
            ad = satir.split('@', 1)[1].split('(', 1)[0].strip('"')
        m = re.search(r'\b(load|store) (volatile )?%TcpBag\b', satir)
        if m:
            alanlar[ad][m[1], bool(m[2])] += 1
            satirlar[ad].append(str(i))
    kod = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn', elf],
                                  encoding='utf-8')
    komut = Counter()
    giris = {}
    for satir in kod.splitlines():
        m = re.fullmatch(r'([0-9a-f]+) <(.*)>:', satir)
        if m:
            ad = m[2]
            giris[ad] = hex(int(m[1], 16))
        elif re.match(r'\s*[0-9a-f]+:', satir):
            komut[ad] += 1
    if not alanlar or not any(komut[x] for x in ('ag_tcp_girdi', 'arm_ag_tcp_girdi')):
        raise ValueError('Çekirdek dökümü eksik')
    print('işlev', 'adres', 'komut', 'volatile yükle', 'volatile yaz', 'yükle', 'yaz',
          'IR satırları', sep='\t')
    for ad, say in sorted(alanlar.items()):
        print(ad, giris.get(ad, '-'), komut[ad],
              *(say[op, v] for v in (True, False) for op in ('load', 'store')),
              ','.join(satirlar[ad]), sep='\t')


if __name__ == '__main__':
    dokum(*map(Path, sys.argv[1:]))
