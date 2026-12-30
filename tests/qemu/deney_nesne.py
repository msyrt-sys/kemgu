"""ARM deneylerinde ve aynı çekirdeği kuran kapılarda clang nesnesini paylaş."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.append(str(Path(__file__).resolve().parents[2] / "test"))
from cekirdek_modulleri import modul_ozeti


@contextmanager
def _kilit(kayit, ortak):
    if not ortak:
        yield
        return
    # Ağ ve parite ayrı make süreçlerinde, her iki sırada da başlayabilir.
    import fcntl
    with kayit.with_suffix(".lock").open("ab") as kilit:
        fcntl.flock(kilit, fcntl.LOCK_EX)
        yield


def derle(kaynak, derleyici, secenekler, ir, nesne, komut, *, ortak=False):
    # Her seferinde KEMGU ve süzgeçler yeniden çalışır. Yalnız clang -c paylaşılır.
    dizin = os.environ.get("KEMGU_ARM_DENEY_DEPO")
    # Bağımsız kapılar arasında yalnız süzülmüş IR'dan üretilen nesneyi
    # paylaş. Kaynak üretimi ve bağlama her çağrıda yeniden yapılır.
    if dizin and os.name == "posix" and os.getenv("KEMGU_ARM_NESNE_PAYLAS") == "1":
        dizin = Path(os.getenv("KEMGU_CEKIRDEK_ONBELLEK_KOK", "build/cekirdek_onbellek")) / "arm243"
    if ortak and os.name == "posix" and os.environ.get("KEMGU_TAM_TAKIM") == "1":
        dizin = Path(os.environ.get("KEMGU_CEKIRDEK_ONBELLEK_KOK", "build/cekirdek_onbellek")) / "arm"
    else:
        ortak = False
    if not dizin or os.environ.get("KEMGU_CEKIRDEK_ONBELLEK") == "0":
        subprocess.run(komut, check=True)
        return
    veri = ir.read_bytes()
    # Tam çekirdek bu iki veriyi asm içinde gömer. Tanınmayan başvuru
    # (farklı yazım dahil) varsa önbelleğe güvenme.
    kalan = veri
    ekler = []
    if ortak:
        for yol in ("boot/kabuk_yardim.dat", "boot/kilavuz.dat"):
            ifade = rb'.incbin \22' + yol.encode("ascii") + rb'\22'
            if ifade in kalan:
                ekler.append(Path(yol))
                kalan = kalan.replace(ifade, b"")
    if b".incbin" in kalan.lower() or b".include" in kalan.lower():
        subprocess.run(komut, check=True)
        return
    # -c için geçici üst dizinler önemli değil. Dosya adı ELF'in FILE kaydında kalır.
    arg = [str(a) if a not in (ir, nesne) else a.name for a in komut]
    araclar = [Path(shutil.which(str(a)) or a).resolve() for a in (derleyici, komut[0])]
    girdi = [arg, list(secenekler), [str(a) for a in araclar], modul_ozeti(Path(kaynak))]
    ozet = hashlib.sha256(json.dumps(girdi).encode("ascii"))
    for yol in [*araclar, Path(__file__), Path(kaynak), Path("test/strip_defined_declares.awk"), *ekler]:
        ozet.update(hashlib.sha256(yol.read_bytes()).digest())
    ozet.update(hashlib.sha256(veri).digest())
    ad = ozet.hexdigest()
    kayit = Path(dizin) / (ad + ".o")
    kayit.parent.mkdir(parents=True, exist_ok=True)
    with _kilit(kayit, ortak or os.name == "posix"):
        damga = kayit.with_suffix(".sha256")
        if kayit.is_file() and damga.is_file():
            ham = kayit.read_bytes()
            # Başka bir anahtarın nesnesi damgasıyla birlikte taşınsa bile reddet.
            if damga.read_bytes() != hashlib.sha256(ozet.digest() + ham).digest():
                raise ValueError(f"Bozuk ARM deney nesnesi {ir.name}")
            # objcopy sonraki adımda nesneyi yerinde değiştirebilir.
            nesne.write_bytes(ham)
            return
        subprocess.run(komut, check=True)
        ham = nesne.read_bytes()
        # Yarım yazılmış bir çift isabet sayılamaz. Damga en son yayımlanır.
        damga.unlink(missing_ok=True)
        kayit.write_bytes(ham)
        damga.write_bytes(hashlib.sha256(ozet.digest() + ham).digest())
