"""Yorum ve ölü daldaki çağrı, gerçek kullanımı kanıtlamaz."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from kosum import belge, calistir, derle, dogrula

ISARET = b"basvuru260/"
GOVDE = re.compile(r"^genel\s+işlev\s+(\w+)[^{]*\{", re.M)


def izle(m, o, dizin):
    # Asıl program önce olduğu gibi sınanır. İkinci koşum yalnız geçici
    # modül kopyasında her genel işlevin girişini stderr üzerinde işaretler.
    kod = belge.oku(m.yol).partition(belge.AYRAC)[0]

    def ekle(es):
        return es[0] + f' yazdir_hata("basvuru260/{es[1]}");'

    kod, n = GOVDE.subn(ekle, kod)
    if n != sum(t == "işlev" for t, _, _ in m.bildirim):
        raise ValueError(f"{m.ad} işaret sayısı {n}")
    (dizin / "denek.kem").write_text(kod, encoding="utf-8", newline="")
    program = o.kod.replace(f"kullan {m.ad}::*;", "kullan denek::*;")
    r = calistir(derle(dizin, program), m.ad == "stdlib::ag", o.panik)
    satirlar = r.stderr.splitlines(keepends=True)
    girilen = {s[len(ISARET):].strip().decode() for s in satirlar if s.startswith(ISARET)}
    r.stderr = b"".join(s for s in satirlar if not s.startswith(ISARET))
    dogrula(o, r)
    gereken = {ad for tur, ad, _ in m.bildirim if tur == "işlev" and o.kullanim(tur, ad)}
    if gereken - girilen:
        raise ValueError(f"{o.baslik} çalışmayan çağrı {sorted(gereken - girilen)}")
    return gereken


def dene(ms):
    toplam = 0
    for m in ms:
        adlar = set()
        for o in m.ornekler:
            with TemporaryDirectory(dir="build", prefix="iz260-") as td:
                adlar.update(izle(m, o, Path(td)))
        toplam += len(adlar)
    print(f"{toplam} farklı genel işlevin girişine ulaşıldı")


if __name__ == "__main__":
    dene(belge.moduller())
