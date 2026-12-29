"""Ana birimin beş dizisinin boyutunu ve kapasitesini üç noktada yazdır."""
from pathlib import Path

DIZILER = ("t_ad", "a_ad", "a_tk", "cocuk", "fn_ad")
NOKTALAR = (("p.ckok = kok;   // [D-883]", "giris"),
            ("    bag_cakismalari(p);", "ithal"),
            ("    kd_pas(p, kok);", "son"))


def sayac(s):
    for satir, etiket in NOKTALAR:
        if s.count(satir) != 1:
            raise ValueError(satir)
        rapor = [f'    eğer dizi_boyut(p.t_ad) > 100000 {{ yazdir("{etiket}");']
        for ad in DIZILER:
            rapor.append(f"        yazdir_tam(dizi_boyut(p.{ad})); yazdir_tam(dizi_kapasite(p.{ad}));")
        rapor.append("    }")
        son = s.index("\n", s.index(satir))
        s = s[:son] + "\n" + "\n".join(rapor) + s[son:]
    return s


if __name__ == "__main__":
    d = Path("build/oneri/iz121")
    d.mkdir(parents=True, exist_ok=True)
    with Path("selfhost/codegen.kem").open(encoding="utf-8", newline="") as f:
        (d / "iz.kem").write_text(sayac(f.read()), encoding="utf-8", newline="")
