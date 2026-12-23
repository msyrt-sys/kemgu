"""EBNF ile Tree-sitter kaynak taslağının ortak işleçlerini ve biçimlerini karşılaştır."""
import ast
import json
import re
from pathlib import Path

from dil_uret import DIZIN, oku

EDITOR = Path("tools/editor")
RAPOR = DIZIN / "editor.md"


def karsilastir(ebnf, katlar):
    js = oku(EDITOR / "tree-sitter-kemgu/grammar.js")
    soz = json.loads(oku(EDITOR / "kemgu_sozcukler.json"))
    ad = {v: k for k, v in soz["anahtar"].items()}
    js = re.sub(r"ad\('(\w+)'\)", lambda m: repr(ad[m[1]]), js)
    ikili = re.search(r"const ikili = (\[.*?\]);", js, re.S)
    if not ikili or ast.literal_eval(ikili[1]) != katlar:
        raise ValueError("Tree-sitter ve EBNF ikili işleçleri ayrıştı")
    parcalar = re.split(r"^    (\w+): [$_] => ", js, flags=re.M)
    kurallar = dict(zip(parcalar[1::2], parcalar[2::2]))
    uretimler = dict(re.findall(r'^(\w+) = (.*?);$', ebnf, re.M | re.S))
    if not kurallar or not uretimler:
        raise ValueError("Gramer kaynakları okunamadı")

    # EBNF'deki gösterge ve ilgili editör üretimindeki karşılığı.
    # Kaynak düzeyinde eksik/fazla biçimleri bildirir. JS yürütülmez.
    farklar = [
        ("öğe", "özellik", "_ust", "$.ozellik", "Özellik bildirimi eksik."),
        ("öğe", "uygulama", "_ust", "$.uygula", "Yöntem uygulaması eksik."),
        ("öğe", '"küresel" "değişken"', "sabit", "'değişken'", "Küresel bildirimde değişken sözcüğü eksik."),
        ("yapı", '"opak"', "yapi", "'opak'", "Opak yapı niteleyicisi eksik."),
        ("parametre", '"kendin"', "parametre", "'kendin'", "Alıcı parametresi eksik."),
        ("değiştirgen", '":" tip', "tip_listesi", "':'", "Özellik sınırı eksik."),
        ("alım", "seçim", "kullan", "'*'", "Yıldızla alım eksik."),
        ("seçim", '"{"', "kullan", "'{'", "Seçili adlarla alım eksik."),
        ("tip", '"işlev" "("', "tip", "'('", "İşlev tipi imzası eksik."),
        ("tip", '"," tam', "tip", "$.sayi", "Vektör uzunluğu için sayı beklenmiyor."),
        ("deyim", "blok |", "_deyim", "choice($.blok,", "Bağımsız blok seçeneği yok."),
        ("deyim", "asm", "_deyim", "'satıriçi_asm'", "Assembly deyimi eksik."),
        ("deyim", '"[" ad ":" normal', "_deyim", "'['", "Güvensiz blok açıklaması eksik."),
        ("kol", 'ifade ";"', "kol", "';'", "Kolda yalnız blok bekleniyor."),
        ("desen", "ad", "kol", "$.desen", "Desen yerine genel ifade bekleniyor."),
        ("atom", "lambda", "_ifade", "$.lambda", "Lambda eksik."),
        ("atom", "kurulum", "_ifade", "$.yapi_olusturma", "Yapı literali eksik."),
        ("atom", '"["', "_ifade", "'['", "Dizi literali eksik."),
        ("önek", '"değişken"', "onek", "'değişken'", "Değişebilir başvuru öneki eksik."),
        ("ham", "N adet", "ham_metin", "#{", "Ham metin sıfır veya bir # ile sınırlı."),
    ]
    satirlar = []
    for ad, gosterge, kural, beklenen, fark in farklar:
        if gosterge not in uretimler[ad]:
            raise ValueError(f"EBNF karşılaştırması güncellenmeli: {ad}, {gosterge}")
        if beklenen not in kurallar[kural]:
            satirlar.append((ad, kural, fark))
    if "'+='" in kurallar["atama"] and '"+="' not in uretimler["deyim"]:
        satirlar.append(("deyim", "atama", "Birleşik atamaları da kabul ediyor."))
    if "repeat(choice(" in kurallar["_ust"]:
        satirlar.append(("niteleme", "_ust", "Niteleyici sayısını ve sırasını sınırlamıyor."))
    return "\n".join([
        "# Editör gramerinin kapsamı", "",
        "[EBNF](gramer.md) ve [Tree-sitter taslağı](../../tools/editor/tree-sitter-kemgu/grammar.js)",
        "kaynak düzeyinde karşılaştırılır. İkili işleç kümeleri ve sıraları aynı.",
        "Aşağıdaki satırlar seçili üretimlerdeki sözcük ve düğüm farklarıdır.",
        "Bu denetim JavaScript çalıştırmaz ve tam dil eşdeğerliği kanıtlamaz.",
        "Yenilemek için `python3 -B tools/belge/dil_editor.py --yaz` çalıştırılır.",
        "Editörün kendi kapısı `make calistir_editor_gramer` ile çalışır.", "",
        "| EBNF | Editör | Taslaktaki fark |", "|---|---|---|",
        *(f"| `{a}` | `{b}` | {c} |" for a, b, c in satirlar),
    ]) + "\n"


if __name__ == "__main__":
    import argparse
    from dil_denetle import oncelikler

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    ebnf = oku(DIZIN / "gramer.md")
    rapor = karsilastir(ebnf, oncelikler(ebnf))
    if p.parse_args().yaz:
        RAPOR.write_text(rapor, encoding="utf-8")
    elif oku(RAPOR) != rapor:
        raise SystemExit("Editör raporu güncel değil")
