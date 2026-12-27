#!/usr/bin/env bash
# Depodaki tohumları güncel KEMGU derleyicisinden yeniden üretir (üç üçlü) ve karmaları sabitler.
# Ne zaman: selfhost/codegen.kem, bugünkü tohumun derleyemediği bir dil özelliği kullanacaksa. Önce o özelliği taşıyan
# derleyici birleşir, tohum yenilenir, sonra kaynak özelliği kullanır.
# Bir de üretilen kod hızlandığında: derleyici, tohumun ürettiği kodla koşar; kazanç ancak tohum yenilenince görünür (G211).
set -euo pipefail
cd "$(dirname "$0")/../.."
W=$(mktemp -d build/tohum-yeni.XXXXXX)
tools/tohum/uret.sh --cikti "$W"
python3 -B -X utf8 - "$W" <<'P'
import gzip
import hashlib
from pathlib import Path
import sys

satirlar = ["# sha256 (açılmış IR)  dosya. Üretim: tools/tohum/yenile.sh"]
for p in sorted(Path(sys.argv[1]).glob("codegen.*.ll")):
    v = p.read_bytes()
    Path("tohum", p.name + ".gz").write_bytes(gzip.compress(v, 9, mtime=0))
    satirlar.append(f"{hashlib.sha256(v).hexdigest()}  {p.name}")
assert len(satirlar) == 4, "üç üçlü bekleniyor"
Path("tohum/SHA256").write_text("\n".join(satirlar) + "\n", encoding="utf-8")
print("\n".join(satirlar[1:]))
P
