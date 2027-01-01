"""Derlenebilir bozmalar yalnız geçici dizinde. Hiçbir kurulum hatası başarı sayılmaz."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cift
from puan import BURADA, olc, satirlar


# Her parça ayrı bir ileti yolunda, tek kez geçmeli. Birleşik bozmanın
# etkisini her programda ayrıca ara. Yanlış kod ve konum ölçümü keser.
METIN = (
    "Tekrar bildirmek yerine atama yapın", "yöntemi çakışıyor. Aynı tip",
    "Alanı yalnız bir kez yazın", "yerleşik bir işlevdir. İşlevinize",
    "yerleşik bir tiptir. Tanımınıza", "başka bir takma ad seçin",
    "için içe aktarma çakıştı", "Yazmak için değiştirilebilir",
    "'*' ile yazma güvensiz", "Eşittir işaretinin soluna",
    "sabittir. Yeni değeri bir değişkene", "İşleve yazılabilir bir dizi",
    "Öğeyi dizi_yaz ile güncelleyin", "Alıcıyı (*x) ile bir kat",
    "Şeridi vektor_eleman ile", "Tipin aralığında bir sayı",
    "Modüldeki üye adını", "Modülü burada 'kullan'", 'yol, " yolu kapalı.',
)
BOZ = {
    **{s: "BOZUK" for s in METIN[:-1]},
    "değeri tüketilmedi. Kapsamdan çıkmadan bir kez tüketin.": "değeri BOZUK.",
    "alanı atılıyor. Alanı bir ada": "BOZUK",
    "Geçici '": "BOZUK '",
    "varyantının lineer yükü": "BOZUK",
    "Genişliği koruyun.": "BOZUK.",
    "İki karakteri de tam32": "BOZUK",
    "Sayı yazarken tırnakları": "BOZUK",
    'tani_tip_cifti(p, bek, t);': 'tani_tip_cifti(p, t, bek);',
    'tani_tip_cifti(p, bekt, att);': 'tani_tip_cifti(p, att, bekt);',
    'vek_tip_kur(e, tvek_lane(t))': 'vek_tip_kur(vek_ic(t), tvek_lane(t))',
    'tani_tip_cifti(p, t, yol_cesit': 'tani_tip_cifti(p, "BOZUK", yol_cesit',
    'tani_tip_cifti(p, t, "seçimlik (hiç)")': 'tani_tip_cifti(p, t, "BOZUK")',
    'metin_baslar(ek, "Desen ") ve metin_biter': 'yanlış ve metin_biter',
    METIN[-1]: '"BOZUK", " yolu kapalı.',
    '"Bildirim: ", tam64_str': '"BOZUK: ", tam64_str',
    've (bayt(b, i) == bayt(a, i + 1))': 've yanlış',
    'aday = tani_modul_adayi(p, dizi_al(p.a_deg, sol))': 'aday = ""',
    'aday = tani_tip_adayi(p, ad)': 'aday = ""',
    'yad, fad, tani_alan_adayi(p, yad, fad)': 'yad, fad, ""',
    'eğer eksik == 1 {': 'eğer eksik == 0 {',
    'eğer yol_yuklenemedi_mi(p, idx) ve ay_metin_listede(p.th_kod, "T040")': 'eğer yanlış',
}


def kur(cg, d):
    yol = Path("selfhost/codegen.kem")
    s = yol.read_bytes().decode()
    for eski, yeni in BOZ.items():
        if s.count(eski) != 1:
            raise ValueError(f"Bozma yeri tek değil {eski}")
        s = s.replace(eski, yeni)
    (d / "selfhost").mkdir()
    shutil.copyfile("selfhost/konak.kem", d / "selfhost/konak.kem")
    (d / yol).write_bytes(s.encode())
    ll = d / "bozuk.ll"
    exe = d / ("bozuk.exe" if sys.platform == "win32" else "bozuk")
    with ll.open("wb") as f:
        subprocess.run([cg, "--llvm", "--tahliye", d / yol], stdout=f, check=True, timeout=180)
    subprocess.run(["clang", "-O0", ll, "build/kdl_runtime.o", "-o", exe], check=True, timeout=180)
    return exe


def denetle(cg, bozuk=False):
    puan = olc(cg)
    once = {a: (k, yer, int(ne), int(y), int(n)) for a, k, yer, ne, y, n in
            satirlar(Path("docs/drivers/codex269_once.tsv"))}
    secim = {a for a, *_ in satirlar(BURADA / "onarim.tsv")}
    ek = {a for a, *_ in satirlar(BURADA / "ayrinti.tsv")}
    if once.keys() != puan.keys():
        raise ValueError("Örnek kümesi değişti")
    for a, deger in puan.items():
        if deger[:2] != once[a][:2] or deger[3] != 2:
            raise ValueError(f"Kod veya konum değişti {a}")
        if a in secim | ek and bozuk:
            if sum(deger[2:]) == 6:
                raise ValueError(f"Sessiz bozma {a}")
        elif sum(deger[2:]) < (6 if a in secim | ek else sum(once[a][2:])):
            raise ValueError(f"Puan geriledi veya onarım eksik {a} {deger}")
    cift.belirsiz(cg)
    for grup, dene, neden in [(cift.TIP, cift.tip, "Tip veya bildirim eksik"),
                              (cift.AD, cift.ad, "Öneri eksik"), (["sel"], lambda x, _: cift.sel(x), "Modül seli")]:
        for ad in grup:
            try:
                dene(cg, ad)
            except ValueError as hata:
                if not bozuk or not str(hata).startswith("Konum T017" if ad == "kurulum" else neden):
                    raise
            else:
                if bozuk:
                    raise ValueError(f"Sessiz bozma {ad}")


if __name__ == "__main__":
    denetle(sys.argv[1])
    with TemporaryDirectory(dir="build") as td:
        denetle(kur(sys.argv[1], Path(td)), True)
    print(f"TANI269 OK · 264 ret, 40 onarım, {len(cift.TIP)} tip, {len(cift.AD)} ad, iki zincir, {len(BOZ)} bozma")
