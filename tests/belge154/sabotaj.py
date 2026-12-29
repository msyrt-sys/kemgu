"""İzlenen dosyalara yazmadan aynı denetçiye sağlam ve bozuk metni ver."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/belge"))
from denetle154 import (DIZIN_MD, KOK_MD, OKURLAR, Kaynak, belge_hatalari,
                        dizin_hatalari)


def bekle(ad, hatalar, neden=None):
    sonuc = list(hatalar)
    if neden is None:
        if sonuc:
            raise SystemExit(f"{ad}: sağlam örnek reddedildi: {sonuc}")
    elif len(sonuc) != 1 or neden not in sonuc[0]:
        raise SystemExit(f"{ad}: beklenen {neden!r}, gelen {sonuc}")
    else:
        print(f"154 kırmızı · {ad} · {sonuc[0].splitlines()[0]}")


def dizin():
    p = Path("belgeler/BASLAMAK.md")
    eski = Path("belgeler/eski.md")
    arsiv = Path("belgeler/arsiv/yeni.md")
    satir = "- [Başla](BASLAMAK.md)\n"
    s = "".join("## " + ad + "\n" for ad in OKURLAR) + satir + "- [İlk](../README.md)\n"
    metinler = {DIZIN_MD: s, KOK_MD: "[Dizin](belgeler/README.md)", p: "# Başla",
                eski: "> Tarihî belge; geçerlisi: [Başla](BASLAMAK.md).",
                arsiv: "> Tarihî belge; geçerlisi: [Başla](../BASLAMAK.md)."}
    bekle("dizin", dizin_hatalari(metinler, {eski}))
    for ad, yol, bozuk, neden in [
        ("eksik", DIZIN_MD, s.replace(satir, ""), "kayıt sayısı 0"),
        ("gizli", DIZIN_MD, s.replace(satir, "<!-- " + satir.strip() + " -->\n"), "kayıt sayısı 0"),
        ("çift", DIZIN_MD, s + satir, "kayıt sayısı 2"),
        ("okur", DIZIN_MD, s.replace(OKURLAR[0], "Başka"), "okur başlığı"),
        ("kök", KOK_MD, "# KEMGU", "kök README"),
        ("yerinde", eski, "# Taslak", "tarihî belge işareti"),
        ("arşiv", arsiv, "# Taslak", "tarihî belge işareti"),
        ("karşılık", eski, metinler[eski].replace("BASLAMAK", "eski"), "karşılık geçersiz"),
    ]:
        bekle(ad, dizin_hatalari({**metinler, yol: bozuk}, {eski}), neden)


def ornekler():
    k = Kaynak()
    p = Path("belgeler/deneme.md")
    imza = Path("belgeler/stdlib/dizi.md")
    kod = '```kemgu\nişlev main() -> tam32 { ver 0; }\n```\n'
    ret = '<!-- ret T020 satir=1 -->\n' + kod.replace("ver 0", 'ver "örnek"')
    ornek = '```imza\ngenel işlev uzunluk<T>(xs: Dizi<T>) -> tam32\n```'
    for ad, yol, saglam, ara, yerine, neden in [
        ("yol", p, "Oku: selfhost/codegen.kem", "codegen", "yok154", "yol yok"),
        ("klasör", p, "`tools/belge/`", "belge", "belge154", "yol yok"),
        ("oturum", p, "```oturum\n> yardim pwd\n```", "yardim", "yardim154", "konuk komutu yok"),
        ("hedef", p, "true && make -j1 all", "all", "olmayan154", "hedef yok"),
        ("çok satırlı", p, "```sh\nmake -j1 \\\n  all\n```", "all", "yok154", "hedef yok"),
        ("yalın hedef", p, "İşlem calistir_kitap ile biter.", "kitap", "kitap154", "hedef yok"),
        ("bayrak", p, "`build/kemgu --check x.kem`", "--check", "--chcek", "bayrak yok"),
        ("başka araç", p, "./build/kemgu --llvm", "--llvm", "--output-sync", "bayrak yok"),
        ("anahtar", p, "`ver` bir anahtar sözcüktür.", "ver", "ver154", "anahtar yok"),
        ("sayı", p, f"{len(k.anahtar)} anahtar sözcük", str(len(k.anahtar)), "0", "sayım yok"),
        ("tanı", p, "Tanı kodu T020", "T020", "T999", "tanı yok"),
        ("kısa tanı", p, "Tanı kodu G42", "G42", "G99", "tanı yok"),
        ("örnek", p, kod, "ver 0", 'ver "örnek"', "hata[T020]"),
        ("düzelen ret", p, ret, 'ver "örnek"', "ver 0", "beklenen T020, rc=0"),
        ("ret kodu", p, ret, "T020", "T001", "beklenen T001, rc=1"),
        ("ret konumu", p, ret, "satir=1", "satir=2", "ret satırı 2"),
        ("kapanış", p, kod, "\n```\n", "\n", "kod bloğu kapanmadı"),
        ("imza", imza, ornek, "tam32", "tam64", "modülde imza yok"),
    ]:
        bekle(ad, belge_hatalari(yol, saglam, k, Counter()))
        if saglam.count(ara) != 1:
            raise SystemExit(f"{ad}: tek değişiklik bekleniyordu")
        bozuk = saglam.replace(ara, yerine)
        bekle(ad, belge_hatalari(yol, bozuk, k, Counter()), neden)


if __name__ == "__main__":
    dizin()
    ornekler()
