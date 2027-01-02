"""Yalnız build altındaki ayrı kopyaları boz. Derlenmeyen varyant başarı sayılmaz."""
from pathlib import Path
import resource
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "test/yukleyici138")
from sinama import grafikler, hazirla, kabuk, kur
from olcum130 import bellek

# İşlev, özgün metin, yerine gelen, beklenen ilk ayırıcı ve neden.
BOZMA = [
    ("llvm_ana", "iken doğru {", "iken tur < 3 {", "kabuk", "bellek"),
    # govde_kumeleri tur ölçütünü bellek ayırmaz (D-1957): gereksiz geziyi `girdi98` modül ölçeğiyle yakalar.
    ("modul_yukle", "ai >= 0 { ic = dizi_al", "yanlış { ic = dizi_al", "çağrı--checkdump", "iş"),
    ("modul_govde_maske", "ai >= 0 { mk = arsiv_ac", "yanlış { mk = arsiv_ac", "çağrı--checkdump", "iş"),
    ("modul_src_parca", "no = arsiv_bul(&değişken p.arsiv, ir_ad, dosya);",
     "no = 0 - 1;", "çağrı--llvm", "iş"),
    ("modul_src_parca", "si = dizi_al(p.arsiv.sira, no);", "si = 0 - 1;", "çağrı--llvm", "iş"),
    ("modul_yukle", "eğer si >= 0 {", "eğer yanlış {", "çağrı--checkdump", "iş"),
    ("capraz_imza_tasi", "eğer mp.hazir == yanlış {", "eğer doğru {", "çağrı--checkdump", "iş"),
    ("modul_govde_tanilari_tasi", "ai >= 0 { mk = arsiv_ac", "yanlış { mk = arsiv_ac", "tanı", "iş"),
    ("kontrol_program", "eğer yol_sayisi > 256 {", "eğer yanlış {", "yelpaze--checkdump", "kapasite"),
    ("kontrol_program", "yol_sayisi: tam32 = dizi_boyut(p.ith.yaz)",
     "yol_sayisi: tam32 = dizi_boyut(p.ku_yol)", "kabuk", "kapasite"),
]


def boz(d, s, ad, eski, yeni):
    i = s.index("işlev " + ad + "(")
    j = s.index("\n}", i)
    parca = s[i:j]
    if parca.count(eski) != 1 or eski == yeni:
        raise ValueError((ad, eski, parca.count(eski)))
    bozuk = s[:i] + parca.replace(eski, yeni) + s[j:]
    if bozuk.count(eski) != s.count(eski) - 1:
        raise ValueError("yama uygulanmadı")
    bellek()
    return kur(d, bozuk)


def ana(yol):
    resource.setrlimit(resource.RLIMIT_STACK, (8 * 1024**2, resource.getrlimit(resource.RLIMIT_STACK)[1]))
    s = yol.read_text(encoding="utf-8")
    for i, (ad, eski, yeni, secim, neden) in enumerate(BOZMA, 1):
        with TemporaryDirectory(dir="build", prefix="boz138-") as td:
            d = Path(td)
            hazirla(d)
            x = boz(d, s, ad, eski, yeni)
            try:
                (kabuk if secim == "kabuk" else grafikler)(d, x)
            except ValueError as e:
                if e.args[0][:2] != (secim, neden):
                    raise
                print("KIRMIZI", i, ad, e, flush=True)
            else:
                raise ValueError(("sessiz bozma", ad, eski))


if __name__ == "__main__":
    ana(Path(sys.argv[1] if len(sys.argv) > 1 else "selfhost/codegen.kem"))
