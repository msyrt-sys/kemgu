"""Sabit süreli eşitliğin kaynak yapısını denetle. Süre ölçmez."""
from pathlib import Path
import re

kaynak = Path("drivers/kripto/gizli_kdf.kem").read_text(encoding="utf-8")
govde = kaynak.split("işlev kripto_esit_sabit(", 1)[1].split("{", 1)[1].split("\n}", 1)[0]
assert len(re.findall(r"\bver\b", govde)) == 1
assert not re.search(r"\b(eğer|eşleş|kır|devam)\b", govde)
assert govde.count("ifşa") == 1
assert re.search(r"iken i<n ve i<m\s*{\s*fark=fark\|\(a\[i\]\^b\[i\]\);\s*i=i\+1;\s*}\s*ver n==m ve ifşa\(fark\)==0;\s*$", govde)
print("kripto_esit_sabit tek dönüş, tam tarama OK")
