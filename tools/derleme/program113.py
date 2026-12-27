"""Dosya araçlarının KEMGU ve C çıktıları ile bağımsız küçük örnekler."""

import random
from pathlib import Path
from tempfile import TemporaryDirectory

from dilsinama110_ortak import derle, karsilastir, kos, oku
from dilsinama110_program import KOK, c_derle


def gunluk():
    yield "", 0, "kayıt 0 0\ndüzey 0 0 0 0\n"
    yield ("# deneme\r\n"
           "2000-02-29 23:59:59 INFO ağ 0 bağlantı kuruldu\r\n"
           "1900-02-29 00:00:00 INFO ağ 4 hatalı tarih\n"
           "2026-12-31 12:11:10 ERROR ağ 51 zaman aşımı\n"
           "2026-12-31 12:11:11 WARN db 51 tekrar"), 0, (
               "kayıt 3 1\ndüzey 0 1 1 1\nyoğun 12 2\nyavaş 4 51\nağ 2 1 25 51\ndb 1 0 51 51\n")
    yield ("\n#\nbozuk\n2026-01-01 24:00:00 ERROR x 1 a\n"
           "2026-01-01 00:00:00 ERROR x -1 a\n"
           "2026-01-01 00:00:00 TRACE x 1 a\n"), 0, "kayıt 0 4\ndüzey 0 0 0 0\n"
    r = random.Random(113)
    satir = []
    for i in range(1500):
        gun = r.randrange(1, 32)
        saat = r.randrange(25)
        kip = r.choice(["INFO", "DEBUG", "WARN", "ERROR", "x"])
        ms = r.randrange(1000001)
        satir.append(f"2024-02-{gun:02} {saat:02}:00:00 {kip} sunucu{i%23} {ms} iş {i}")
    yield "\n".join(satir), 0, None


def sablon():
    yield "ad=baş\r\nad=İzmir\r\nx=a=b\r\n---\r\n{{ad}} {{x}}{{y}}", 0, "İzmir a=b\n"
    yield """x=<&"'>
---
{{x}} {{&x}}
{{! yorum}}
{{#y}}
{{#x}}
gizli
{{/x}}
{{/y}}
{{^y}}
görünür
{{/y}}
""", 0, """&lt;&amp;&quot;&#39;&gt; <&"'>
görünür
"""
    yield "---\n\n{}", 0, "\n{}\n"
    yield "", 3, "!1\n"
    yield "1ad=1\n---", 3, "!1\n"
    yield "---\n{{#x}}", 3, "!3\n"
    yield "---\n{{#x}}\n{{/y}}", 3, "!3\n"
    yield "---\nönce\nya {{x", 3, "önce\n!3\n"
    yield "---\n{{/x}}", 3, "!2\n"
    yield "---\n{{#x}}\n{{}}\n{{/x}}", 3, "!3\n"
    yield "---\n" + "{{^x}}\n"*64 + "a\n" + "{{/x}}\n"*64, 0, "a\n"
    yield "---\n" + "{{^x}}\n"*65, 3, "!66\n"
    yield "x=ğ\n---\n" + "{{x}}"*4096, 0, "ğ"*4096+"\n"


PROGRAMLAR = {"gunluk": gunluk, "sablon": sablon}


def ana():
    with TemporaryDirectory(dir="build", prefix="p113-") as td:
        d = Path(td)
        g = d / "girdi"
        for ad, ornekler in PROGRAMLAR.items():
            for uzanti in (".kem", ".c"):
                if len(oku(KOK / (ad + uzanti)).splitlines()) < 200:
                    raise ValueError(ad + uzanti)
            c = c_derle(d, ad)
            k = derle(d, oku(KOK / (ad + ".kem")), ad)
            for no, (s, rc, beklenen) in enumerate(ornekler(), 1):
                g.write_bytes(s.encode())
                a, b = [kos([x, g], program=True, beklenen=rc) for x in (c, k)]
                karsilastir(f"{ad}/{no}", b, a)
                if beklenen is not None:
                    karsilastir(f"{ad}/{no}", b, beklenen.encode())
            print(ad, no, "örnek OK")


if __name__ == "__main__":
    ana()
