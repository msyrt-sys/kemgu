"""Eksik, fazla, bayat kaynak ve çıktı farkını ayırır."""
import csv
import difflib
from pathlib import Path
import subprocess

from uret import BASLIK, HEDEF, KIPLER, calistir, kaynaklar, dosyalari_olc, ozet, satir, secenekler


def oku(tablo):
    with tablo.open(encoding="utf-8", newline="") as f:
        satirlar = csv.reader(f, delimiter="\t", strict=True)
        if tuple(next(satirlar, [])) != BASLIK:
            raise ValueError("boş tablo veya geçersiz başlık")
        veri = {}
        for s in satirlar:
            if len(s) != len(BASLIK) or s[3] != HEDEF or s[2] not in KIPLER:
                raise ValueError(f"geçersiz satır {satirlar.line_num}")
            k = (s[0], s[2])
            if k in veri:
                raise ValueError(f"çift satır {k}")
            veri[k] = s
    if not veri:
        raise ValueError("boş tablo")
    return veri


def fark_yaz(b, g, referans, aday):
    yol, kaynak, kip = b[:3]
    print(f"çıktı farkı: {yol} {kip}")
    for ad, eski, yeni in zip(BASLIK, b, g):
        if eski != yeni:
            print(f"{ad}\n- {eski}\n+ {yeni}")
    if referans:
        once = calistir(referans, yol, kip)
        sonra = calistir(aday, yol, kip)
        if satir(yol, kaynak, kip, once) != b or satir(yol, kaynak, kip, sonra) != g:
            raise ValueError("tekrar ölçüm tabloyla uyuşmadı")
        for ad, x, y in zip(("stdout", "stderr"), once[1:], sonra[1:]):
            eski, yeni = (v.decode("utf-8", "replace").splitlines(True) for v in (x, y))
            for i, sat in enumerate(difflib.unified_diff(eski, yeni, "altın/"+ad, "aday/"+ad)):
                if i == 24:
                    break
                print(sat[:240].rstrip("\n"))


def denetle(ikili, korpus, tablo, referans=None, is_sayisi=4):
    veri = oku(tablo)
    yollar = kaynaklar(korpus)
    beklenen = {yol for yol, _ in veri}
    for ad, fark in (("eksik", beklenen - set(yollar)), ("fazla", set(yollar) - beklenen)):
        if fark:
            raise ValueError(f"{ad} dosya: {min(fark)}")
    for yol in yollar:
        kaynak = ozet(Path(yol).read_bytes())
        for kip in KIPLER:
            if (yol, kip) not in veri:
                raise ValueError(f"eksik kip: {yol} {kip}")
            if veri[yol, kip][1] != kaynak:
                raise ValueError(f"bayat kaynak: {yol}")
    for grup in dosyalari_olc(ikili, yollar, is_sayisi):
        for g in grup:
            yol = g[0]
            b = veri[yol, g[2]]
            if b != g:
                fark_yaz(b, g, referans, ikili)
                raise ValueError("altın denetimi KALDI")
    print(f"Altın GEÇTİ: {len(yollar)} dosya, {len(veri)} satır")


if __name__ == "__main__":
    p = secenekler(__doc__)
    p.add_argument("--referans", help="İlk ayrışmada doğrulanmış satır farkını da göster")
    a = p.parse_args()
    try:
        denetle(a.derleyici, a.korpus, a.tablo, a.referans, a.is_sayisi)
    except (ValueError, OSError, csv.Error, subprocess.TimeoutExpired) as hata:
        raise SystemExit(str(hata))
