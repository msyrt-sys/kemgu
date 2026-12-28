"""Her bozmada tek değişiklik, yalnız geçici derleyici, ilgili gerçek kapı."""
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, "test/kucuk142")
from olcum import bayat, hiz, sayacli, yaz


def deneyler(s, taban):
    def ozet(k):
        i = k.index("işlev fh_ozet(")
        return k[i:k.index("\n}", i)+2]

    yield "çağ", "bayat", " ve (dizi_al(p.do_t, y) == t)", "", "bayat tip"
    yield "ön geçiş", "ca", "idx >= p.ao_kok", "idx >= 0", "iş"
    yield "geçici kapsam", "ca", "değişken yalin: mantıksal = ((p.tuk_kapali", "değişken yalin: mantıksal = yanlış ve ((p.tuk_kapali", "iş"
    yield "sorgu", "krg", "{ sorgu = 0; }", "{ sorgu = p.do_c; }", "iş"
    yield "hedef", "krg", "metin_esit(p.ac_h[i], h)", "yanlış", "iş"
    yield "ömür", "krg", "(p.ob_c[i] == p.tcag)", "yanlış", "iş"
    yield "birleşim", "krg", "metin_esit(p.bir_a[i], a)", "yanlış", "iş"
    yield "özet", "generic", ozet(s), ozet(taban), "generic dallanma"
    yield "imza", "G400", "ver_eksik_say(p, g, yanlış)", "ver_eksik_say(p, g, doğru)", "PANIK"
    yield "birim", "G400", "ic_birim_bagla(p, v, tn);", "", "expected 'double'"
    lit = 'lit_sigar(lit_deger(dizi_al(p.a_deg, operand)), "tam64", 1) == 0'
    yield "taşma", "G399", lit, "yanlış", "T043"
    yield "alt sınır", "G399", lit, lit.replace(", 1)", ", 0)"), "OK"


def sinama(d, kaynak, grup):
    if grup in ("G400", "G399"):
        from sinama import kapanis, literal
        p = yaz(d / "aday.kem", kaynak)
        ll = d / "aday.ll"
        with ll.open("wb") as f:
            subprocess.run(["build/kurucu", "--llvm", "--tahliye", p], stdout=f, check=True)
        x = d / "aday"
        subprocess.run(["clang", ll, "build/kdl_runtime.o", "-lm", "-lpthread", "-o", x], check=True)
        (kapanis if grup == "G400" else literal)(d, x)
    else:
        x = sayacli(d, kaynak)
        if grup == "bayat":
            bayat(d, x)
        else:
            hiz(d, x, grup, None)


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    s = Path("selfhost/codegen.kem").read_text(encoding="utf-8")
    taban = subprocess.check_output(["git", "show", "a4ff099f:selfhost/codegen.kem"]).decode()
    eksik = []
    for ad, grup, eski, yeni, neden in deneyler(s, taban):
        if sys.argv[1:] and grup not in sys.argv[1:]:
            continue
        if s.count(eski) != 1 or eski == yeni:
            raise ValueError((ad, s.count(eski)))
        with TemporaryDirectory(dir="build", prefix="sabotaj142-") as td:
            try:
                sinama(Path(td), s.replace(eski, yeni), grup)
            except ValueError as e:
                if neden not in str(e):
                    raise
                print(ad, "yakalandı", str(e)[:200], flush=True)
            else:
                eksik.append(ad)
    if eksik:
        raise ValueError(("kaçan", eksik))
