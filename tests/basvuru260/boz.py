"""Girdi ve çıktı kurallarını geçici kopyalarla ayırt et."""
from dataclasses import replace
from pathlib import Path
import tempfile

from kosum import belge, calistir, derle, dogrula, ir_kontrol
import sayfalar
import iz


def kirmizi(neden, f, *args):
    try:
        f(*args)
    except ValueError as hata:
        if neden not in str(hata):
            raise
    else:
        raise AssertionError(f"Sessiz bozma {neden}")


def dene(ms, tum):
    m = next(m for m in ms if m.ad == "stdlib::bit")
    ek = next(e for y, _, _, e in belge.kaynaklar() if y == m.yol)
    kirmizi("adlar uyuşmuyor", belge.denetle, replace(m, bilgi={}))
    kirmizi("çift açıklama", belge.yorumlar, m.yol, [ek[0], *ek])
    kirmizi("bozuk", belge.yorumlar, m.yol, [ek[0].split(" | ")[0], *ek[1:]])
    kirmizi("çıktı işareti", belge.yorumlar, m.yol, [s for s in ek if s != "@çıktı"])
    kirmizi("boş program", belge.yorumlar, m.yol, [*ek[:ek.index("@çıktı")+1], "@son"])
    o = m.ornekler[0]
    cagri = "bit_al(9, 3)"
    if o.kod.count(cagri) != 1:
        raise ValueError(cagri)
    sahte = o.kod.replace(cagri, "doğru") + f'// {cagri}\n'
    kirmizi("örneksiz bit_al", belge.denetle, replace(m, ornekler=[replace(o, kod=sahte)]))
    with tempfile.TemporaryDirectory(dir="build", prefix="boz260-") as td:
        d = Path(td)
        r = calistir(derle(d, sahte), False)
        dogrula(o, r)
        kirmizi("beklenen", dogrula, replace(o, cikti=o.cikti + "9\n"), r)
        r.returncode = 1
        kirmizi("beklenen", dogrula, o, r)
        r.returncode, r.stderr = 0, b"hata"
        kirmizi("beklenen", dogrula, o, r)
        # Derlenebilir bir gövde eklenirse sonuç artık yalnız belge olamaz.
        kaynak = d / "degisik.kem"
        kaynak.write_bytes(m.yol.read_bytes() + b"\n" + "işlev ek() -> tam32 { ver 2; }\n".encode())
        alt = d / "ir"
        alt.mkdir()
        kirmizi("IR değişti", ir_kontrol, kaynak, alt)
    dizin = sayfalar.sayfa260.DIZIN
    ana = tum[dizin / "index.html"]
    ana.baglar.append("bit.html#olmayan")
    kirmizi("kırık bağ", sayfalar.dogrula, ms, tum)
    ana.baglar.pop()
    bit = tum[dizin / "bit.html"]
    bit.ornekler[0] += " "
    kirmizi("program veya çıktı farklı", sayfalar.dogrula, ms, tum)
    bit.ornekler[0] = o.kod
    ana.baglar.remove("bit.html#bit_al")
    kirmizi("dizinde eksik", sayfalar.dogrula, ms, tum)
    kirmizi("Çift çapa", sayfalar.Sayfa, '<p id="a"></p><p id="a"></p>')
    kirmizi("Bayat başvuru", sayfalar.sayfa260.denetle, ms[:-1])
    # Değer kolu bu girdide çalışmıyor. Çıktı ve yazılı çağrı tek başına geçer.
    metin = next(m for m in ms if m.ad == "stdlib::metin")
    bos = next(o for o in metin.ornekler if o.baslik == "Boş metni seçimliğe çevirme")
    olu = bos.kod.replace("yazdir_metin(s);", "yazdir_tam(uzunluk(s));")
    with tempfile.TemporaryDirectory(dir="build", prefix="olu260-") as td:
        kirmizi("çalışmayan çağrı ['uzunluk']", iz.izle, metin, replace(bos, kod=olu), Path(td))
    print("16 bozma kırmızı")


if __name__ == "__main__":
    moduller = belge.moduller()
    dene(moduller, sayfalar.dene(moduller))
