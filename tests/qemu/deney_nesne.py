"""Aynı ARM kapısındaki ardışık clang çağrıları için geçici nesne paylaşımı."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.append(str(Path(__file__).resolve().parents[2] / "test"))
from cekirdek_modulleri import modul_ozeti


def derle(kaynak, derleyici, secenekler, ir, nesne, komut):
    # Her seferinde KEMGU ve süzgeçler yeniden çalışır. Yalnız clang -c paylaşılır.
    dizin = os.environ.get("KEMGU_ARM_DENEY_DEPO")
    if not dizin or os.environ.get("KEMGU_CEKIRDEK_ONBELLEK") == "0":
        subprocess.run(komut, check=True)
        return
    veri = ir.read_bytes()
    if b".incbin" in veri.lower() or b".include" in veri.lower():
        subprocess.run(komut, check=True)
        return
    # -c için geçici üst dizinler önemli değil. Dosya adı ELF'in FILE kaydında kalır.
    arg = [str(a) if a not in (ir, nesne) else a.name for a in komut]
    araclar = [Path(shutil.which(str(a)) or a).resolve() for a in (derleyici, komut[0])]
    girdi = [arg, list(secenekler), [str(a) for a in araclar], modul_ozeti(Path(kaynak))]
    ozet = hashlib.sha256(json.dumps(girdi).encode("ascii"))
    for yol in [*araclar, Path(kaynak), Path("test/strip_defined_declares.awk")]:
        ozet.update(hashlib.sha256(yol.read_bytes()).digest())
    ozet.update(hashlib.sha256(veri).digest())
    ad = ozet.hexdigest()
    kayit = Path(dizin) / (ad + ".o")
    damga = kayit.with_suffix(".sha256")
    if kayit.is_file() and damga.is_file():
        ham = kayit.read_bytes()
        if hashlib.sha256(ham).hexdigest() != damga.read_text(encoding="ascii"):
            raise ValueError(f"Bozuk ARM deney nesnesi {ir.name}")
        # objcopy sonraki adımda nesneyi yerinde değiştirebilir.
        nesne.write_bytes(ham)
        return
    subprocess.run(komut, check=True)
    ham = nesne.read_bytes()
    kayit.write_bytes(ham)
    damga.write_text(hashlib.sha256(ham).hexdigest(), encoding="ascii")
