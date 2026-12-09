"""Dalga 27–31 kılavuzundaki işaretli örnekleri QEMU kapısının girdisiyle eşleştir."""
import ast
import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
KILAVUZ = KOK/'belgeler/KEMGU_OS_Kullanici_Kilavuzu.md'
ISARET = re.compile(r'<!-- dalga(?:27|28|29|30|31)-kapi: (tests/[\w/]+\.py) -->\n```text\n(.*?)\n```', re.S)


def main():
    metin = KILAVUZ.read_text(encoding='utf-8')
    bloklar = ISARET.findall(metin)
    assert bloklar and len(bloklar) == sum(metin.count(f'<!-- dalga{d}-kapi:') for d in (27, 28, 29, 30, 31))
    for yol, ornek in bloklar:
        agac = ast.parse((KOK/yol).read_text(encoding='utf-8'))
        girdiler = [n.value.decode(errors='replace') if isinstance(n.value,bytes) else n.value
                   for n in ast.walk(agac) if isinstance(n,ast.Constant)
                   and isinstance(n.value,(str,bytes))]
        assert (any(ornek in s for s in girdiler)
                or all(any(s in g.splitlines() for g in girdiler) for s in ornek.splitlines())), (yol,ornek)
    print(f'Kılavuz doğrulandı, {len(bloklar)} örnek ve {len({y for y,_ in bloklar})} kâhin')


if __name__ == '__main__':
    main()
