"""İzlenen dosyalara dokunmadan üretimdeki denetimleri yanlış girdilerle çalıştır."""
from dataclasses import replace
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kapi import belge, tani_dizini
from ornekler import NOT, gecisler, sina


def bekle(ad, neden, denetim, *girdiler):
    try:
        denetim(*girdiler)
    except ValueError as hata:
        if neden not in str(hata):
            raise AssertionError(f"{ad} beklenmeyen nedenle reddedildi. {hata}") from hata
        print(f"169 kırmızı · {ad} · {str(hata).splitlines()[0]}")
        return
    raise AssertionError(f"{ad} yakalanmadı.")


def dene():
    g = next(g for g in gecisler() if g.yol.name == "daralt.kem")
    ders = g.ders.read_text(encoding="utf-8")
    notlar = NOT.read_text(encoding="utf-8")
    dizin = tani_dizini()
    belge(g, ders, notlar, dizin)
    sina(g)
    bekle("yanlış kod", "E002 bekleniyor. Gelen E004", sina, replace(g, kod="E002"))
    bekle("derste yanlış kod", "E004 satırı yanlış", belge, g,
          ders.replace("| E004 |", "| E002 |"), notlar, dizin)
    bekle("eksik ret", "E004 geçişi eksik", belge, g, ders,
          notlar.replace(f"E004 `{g.eski}` → `{g.yeni}`", ""), dizin)
    # 298 % 256 = 42. Yanlış çıktı, derlenmeyen kaynaktan ayrı sınanır.
    bekle("yanlış çıktı", "beklenen (0, '43", sina, replace(g, cikti="43"))
    with tempfile.TemporaryDirectory(dir="build") as td:
        yol = Path(td) / g.yol.name
        bozuk = g.yeni.replace("dtam32", "dtam16")
        yol.write_text(g.metinler()[1].replace(g.yeni, bozuk), encoding="utf-8", newline="")
        bekle("derlenmeyen öneri", "önerisi başarısız. kontrol rc=1 hata[E004]",
              sina, replace(g, yol=yol, yeni=bozuk))


if __name__ == "__main__":
    dene()
