#!/usr/bin/env bash
# İzlenen ürünler için nitelik önerisini bas veya birleşen ağacı yenile.
set -eu
cd "$(dirname "$0")/../.."
if [ "${1:-}" = --nitelikler ]; then
    python3 -B - <<'PY'
from pathlib import Path
for satir in Path("tools/kapi/uretilenler.tsv").read_text(encoding="utf-8").splitlines():
    if satir and not satir.startswith("#"):
        hedef = satir.split("\t")[0]
        # Tavanın iki dalda da değişmesi insan incelemesi gerektirir.
        if hedef != "tools/kapi/guvensiz.tsv":
            print("/" + hedef + " merge=kemgu-uret")
PY
    exit
fi
if [ "$#" -gt 0 ]; then echo "Kullanım: $0 [--nitelikler]" >&2; exit 2; fi
if [ -n "$(git ls-files -u)" ]; then
    echo 'Önce kaynak çakışmalarını çözün.' >&2
    exit 1
fi
# Çift deseni yeniden üretimle gizlemeden önce yakala.
python3 -B - <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, str(Path("tools/kapi").resolve()))
from kapi_haritasi import harita_oku
from kapi_secici import kurallari_oku
kurallari_oku(Path("test/kapi_haritasi.tsv").read_text(encoding="utf-8"))
kurallari_oku(harita_oku())
PY
"${MAKE:-make}" uretilenler_yenile
"${MAKE:-make}" calistir_kapi_secici calistir_kapi_kayit
