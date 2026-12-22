"""Dondurulmuş LSP oturumlarını seçilen derleyiciyle karşılaştır.

`test/lsp_korpus/kemgu/`: yalnız KEMGU sunucusunun yaptığı işler (`--self`). C sunucusu `kullan` modüllerini
yüklemez (her ithal adı T040/T002 verir) ve gerçek zaman kurallarını koşmaz; C emekli olacağı için oraya taşınmadı."""
import argparse
import json
from pathlib import Path
from istemci import oturum


def ayni(beklenen, gercek):
    if beklenen == {"$joker": True}:
        return True
    if type(beklenen) is not type(gercek):
        return False
    if isinstance(beklenen, dict):
        return beklenen.keys() == gercek.keys() and all(
            ayni(v, gercek[k]) for k, v in beklenen.items())
    if isinstance(beklenen, list):
        return len(beklenen) == len(gercek) and all(map(ayni, beklenen, gercek))
    return beklenen == gercek


def dene(derleyici, dosya):
    veri = json.loads(dosya.read_text(encoding="utf-8"))
    yanit, rc, hata, rss = oturum(derleyici, veri)
    beklenen = [y for a in veri["adimlar"] for _ in range(a.get("tekrar", 1))
                for y in a["bekle"]]
    for i, (b, g) in enumerate(zip(beklenen, yanit, strict=True)):
        if not ayni(b, g):
            raise ValueError(f"yanıt {i+1}: {str(b)[:220]} ≠ {str(g)[:220]}")
    if (rc, hata) != (veri["rc"], veri["hata"]):
        raise ValueError(f"rc={rc}, stderr={hata[:160]!r}")
    if any(a.get("bellek") for a in veri["adimlar"]):
        if not Path("/proc/self/status").exists():
            print("ATLANDI: yalnız RSS ölçümü (/proc yok)")
        elif len(rss) != 180 or max(rss) - min(rss) > 2048:
            raise ValueError(f"RSS değişimi: {rss[:3]} … {rss[-3:]} KiB")
        else:
            print(f"RSS: {len(rss)} örnek, {min(rss)}–{max(rss)} KiB")


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--derleyici", required=True)
    a.add_argument("--self", action="store_true", help="KEMGU sunucusuna özgü oturumlar da koşsun")
    sec = a.parse_args()
    dosyalar = sorted(Path("test/lsp_korpus").glob("*.json"))
    if len(dosyalar) < 40:
        raise SystemExit("LSP korpusu eksik")
    if sec.self:
        dosyalar += sorted(Path("test/lsp_korpus/kemgu").glob("*.json"))
    kalan = 0
    for dosya in dosyalar:
        try:
            dene(sec.derleyici, dosya)
            print(dosya.stem, "GEÇTİ", sep="\t")
        except (OSError, EOFError, ValueError) as hata:
            kalan += 1
            print(dosya.stem, "KALDI", hata, sep="\t")
    print(f"LSP {len(dosyalar)-kalan}/{len(dosyalar)}")
    return int(bool(kalan))


if __name__ == "__main__":
    raise SystemExit(main())
