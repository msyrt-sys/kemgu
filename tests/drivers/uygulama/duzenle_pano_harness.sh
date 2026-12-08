#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
source test/calisma_dizini.sh

w=$(calisma_ac build/duzenle-pano)
calisma_izle "$w"
python3 - tests/drivers/uygulama/duzenle_pano_test.kem.in "$w/duzenle_pano_test.kem" <<'PY'
from pathlib import Path
import sys

ilk, ikinci = 'ğ'.encode()
sablon, hedef = map(Path, sys.argv[1:])
metin = sablon.read_text(encoding='utf-8')
hedef.write_text(metin.replace('@ILK@', str(ilk)).replace('@IKINCI@', str(ikinci)), encoding='utf-8')
PY
bash otomasyon/chatgpt/dogrula.sh "$w/duzenle_pano_test.kem"
