"""İki uçta da ölçüm yap. Git'in ikiye bölme kaydı ve her derleme geçicidir."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


def git(depo, *args):
    # Dış çalışma ağacının dizini ya da indeksi geçici depoya sızmasın.
    ortam = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")
             or k.startswith(("GIT_AUTHOR_", "GIT_COMMITTER_"))}
    return subprocess.check_output(["git", *args], cwd=depo, text=True, encoding="utf-8",
                                   errors="replace", env={**ortam, "LC_ALL": "C"}).strip()


def karar(rapor, imza):
    if len(rapor["turlar"]) != rapor["istenen"]:
        raise ValueError("Eksik tur")
    kirmizi = False
    for t in rapor["turlar"]:
        log = Path(t["log"])
        metin = log.read_text(encoding="utf-8", errors="replace")
        if t["atlama"] or t["rc"] < 0 or t["rc"] == 124 or "No rule to make target" in metin:
            raise ValueError(f"Karar verilemedi: {log}")
        if t["rc"]:
            if imza and imza not in metin:
                raise ValueError(f"Başka hata: {log}")
            kirmizi = True
    return kirmizi


def ikiye_bol(iyi, kotu, olc, *, imza=None, depo=Path("."), kok=Path("build/yuk")):
    """olc her adayda aynı hedef, tohum, tur sayısı ve yük profilini kullanır."""
    iyi, kotu = [git(depo, "rev-parse", "--verify", "--end-of-options", ad+"^{commit}")
                 for ad in (iyi, kotu)]
    if iyi == kotu:
        raise ValueError("Uçlar aynı")
    git(depo, "merge-base", "--is-ancestor", iyi, kotu)
    nesneler = git(depo, "rev-parse", "--path-format=absolute", "--git-path", "objects")
    kok.mkdir(parents=True, exist_ok=True)
    iz = Path(tempfile.mkdtemp(prefix="bol-", dir=kok))
    print(iz, flush=True)

    def gecici_depo(dizin, kimlik):
        git(dizin, "init", "--quiet", "--template=")
        # Yalnız yerel nesneleri paylaş. HEAD, dizin ve bisect kayıtları ayrı kalır.
        (dizin / ".git/objects/info/alternates").write_text(nesneler+"\n", encoding="utf-8")
        git(dizin, "update-ref", "--no-deref", "HEAD", kimlik)

    def dene(kimlik):
        with tempfile.TemporaryDirectory(prefix="b-", dir=kok.parent) as td:
            d = Path(td)
            gecici_depo(d, kimlik)
            git(d, "read-tree", kimlik)
            git(d, "checkout-index", "--all")
            rapor = olc(d)
            hata = karar(rapor, imza)
            with (iz / "adimlar.jsonl").open("a", encoding="utf-8") as f:
                print(json.dumps(dict(commit=kimlik, kirmizi=hata, rapor=rapor),
                                 ensure_ascii=False), file=f)
            return hata

    if dene(iyi):
        raise ValueError("İyi uçta da kırmızı var")
    if not dene(kotu):
        raise ValueError("Kötü uçta kırmızı üretilemedi")
    gorulen = {iyi, kotu}
    with tempfile.TemporaryDirectory(dir=iz) as td:
        d = Path(td)
        gecici_depo(d, kotu)
        cikti = git(d, "bisect", "start", "--no-checkout", kotu, iyi, "--")
        while True:
            ilk = re.search(r"^([0-9a-f]+) is the first bad commit$", cikti, re.M)
            if not ilk:
                # Git 2.56 (CI) bitişi bu satırla stdout'a basmıyor; 2.43'te basıyordu. `bisect log`daki
                # "# first bad commit: [sha]" satırı sürümler arasında kararlı.
                ilk = re.search(r"^# first bad commit: \[([0-9a-f]+)\]",
                                git(d, "bisect", "log"), re.M)
            if ilk:
                (iz / "ilk.txt").write_text(ilk[1]+"\n", encoding="utf-8")
                return ilk[1]
            aday = git(d, "rev-parse", "--verify", "BISECT_HEAD")
            if aday in gorulen:
                raise ValueError("Git aynı adayı yeniden seçti")
            gorulen.add(aday)
            cikti = git(d, "bisect", "bad" if dene(aday) else "good")
