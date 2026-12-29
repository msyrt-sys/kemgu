"""Ölçülen tabloyu ve iz toplayan tarayıcıyı ayrı ayrı boz."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def kirmizi(ad, dogrula, beklenen, gelen):
    try:
        dogrula(beklenen, gelen)
    except ValueError as hata:
        if "Tablo farkı" not in str(hata):
            raise
        print(f"Geçişli sabotaj {ad} reddedildi. {str(hata).splitlines()[0]}")
        return str(hata)
    raise ValueError(f"Sessiz sabotaj {ad}")


def sına(td, der, noktalar, durum, tablo, dogrula):
    # Ölçülmüş bir açığı tablodan silmek ve yakalanan bir noktayı
    # tarayıcıda görünmez yapmak farkın iki yönünü de sınar.
    satirlar = tablo.splitlines(keepends=True)
    satir = next(s for s in satirlar if s.endswith("\tizsiz\n"))
    bozuk = td / "eksik.tsv"
    bozuk.write_text(tablo.replace(satir, "", 1), encoding="utf-8")
    kirmizi("tablo", dogrula, bozuk.read_text(encoding="utf-8"), tablo)

    n, d = next((n, d) for n, liste in durum.items() for d, h in liste.items()
                if h == "yakalandı" and d.ad.startswith("test/kural_korpus/")
                and len(liste) == 1)
    dosya = td / "tarayici.py"
    kaynak = Path("tools/kural/olc.py").read_text(encoding="utf-8")
    hedef = "if iz - noktalar.keys():"
    if kaynak.count(hedef) != 1:
        raise ValueError("Tarayıcı sabotajı uygulanamadı")
    dosya.write_text(kaynak.replace(hedef, f"iz.discard({n})\n        {hedef}"), encoding="utf-8")
    spec = spec_from_file_location("tarayici", dosya)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    _, yeni = mod.tara(der, noktalar, [d], 1)
    if yeni[n]:
        raise ValueError("Bozuk tarayıcı noktayı hâlâ görüyor")
    kopya = durum.copy()
    kopya[n] = yeni[n]
    mesaj = kirmizi("tarayıcı", dogrula, tablo, mod.rapor(noktalar, kopya))
    p = noktalar[n]
    if f"{p.kod} {p.islev} #{p.sira} ({p.tur}, {n}) yakalandı → izsiz" not in mesaj:
        raise ValueError("Tarayıcı kaybı adıyla bildirilmedi")
