"""İki uçta da ölçüm yap. Git'in ikiye bölme kaydı ve her derleme geçicidir."""
import json
import os
from pathlib import Path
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
        # Yalnız yerel nesneleri paylaş. HEAD ve dizin ayrı kalır.
        # Windows: metin kipi "\r\n" yazar, git yolun sonundaki "\r"yi okur → nesne yok (update-ref rc=128, CI).
        (dizin / ".git/objects/info/alternates").write_text(nesneler+"\n", encoding="utf-8", newline="\n")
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
    # İkiye bölme `iyi..kotu` İLK-EBEVEYN soy yolu üzerinde burada yapılır. Önceden `git bisect
    # --no-checkout` + BISECT_HEAD kullanılıyordu: yerel git 2.43'te geçti, CI'nın git 2.56.1'inde aday
    # ilerlemedi ("Git aynı adayı yeniden seçti", PR #506; bitiş satırını `bisect log`dan okumak da
    # yetmedi). Sonuç artık git'in bisect durum dosyalarına bağlı değil; yol doğrusal olduğundan ilk
    # kırmızı commit tektir. `yol[-1] == kotu` ve `iyi` yolun hemen öncesindedir.
    yol = git(depo, "rev-list", "--reverse", "--first-parent", "--ancestry-path",
              "--end-of-options", f"{iyi}..{kotu}").split()
    if not yol or yol[-1] != kotu:
        raise ValueError("Kötü uç iyi ucun ilk-ebeveyn soyunda değil")
    alt, ust = -1, len(yol) - 1   # yol[alt] (alt == -1 ise iyi) yeşil, yol[ust] kırmızı
    while ust - alt > 1:
        orta = (alt + ust) // 2
        if dene(yol[orta]):
            ust = orta
        else:
            alt = orta
    (iz / "ilk.txt").write_text(yol[ust]+"\n", encoding="utf-8")
    return yol[ust]
