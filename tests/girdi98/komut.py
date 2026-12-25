"""D — Belgelenen seçeneklerin her iki sırası, yönlendirme ve dosya hataları."""
import itertools
import os
import re
import signal
import subprocess
import tempfile
from pathlib import Path

from ortak import KEM
from oturum import paket

KIP = "--check --checkdump --llvm --parse --ast --token --arayuz --bagimliliklar".split()
BAYRAK = "--tip-atla --no-verify --birim --tahliye --tahliye-yok --tahliye-uret".split()
DEGER = {"--mimari": "arm64", "--birim-modul": "dene", "--arayuz-dizini": "."}
ANINDA = ["--help", "-h", "--lsp"]
SECENEK = KIP + BAYRAK + list(DEGER) + ANINDA


def dogru(ad, kosul):
    if not kosul:
        raise ValueError(ad)


def calistir(d, args, **ek):
    return subprocess.run([KEM, *args], input=paket("shutdown", no=1), cwd=d, timeout=15,
                          stderr=subprocess.PIPE, **{"stdout": subprocess.PIPE, **ek})


def ciftler(d):
    yardim = calistir(d, ["--help"]).stderr
    belge = set(re.findall(rb"(?<!\w)--?[a-z][a-z-]*", yardim))
    dogru(belge, belge == {x.encode() for x in SECENEK})
    adet = 0
    for cift in itertools.product(SECENEK, repeat=2):
        args = []
        for s in cift:
            args.append(s)
            if s in DEGER:
                args.append(DEGER[s])
        p = calistir(d, args + ["ana.kem"])
        o = p.stdout
        dogru((args, p.returncode, p.stderr[:200]), p.returncode == 0)
        # İlk anında çıkan seçenek kazanır. Diğer kiplerde son seçim geçerlidir.
        kip = next((s for s in cift if s in ANINDA),
                   next((s for s in reversed(cift) if s in KIP), "--check"))
        if kip in ("--help", "-h"):
            dogru(args, p.stderr == yardim and not o)
        else:
            dogru((args, p.stderr), not p.stderr)
            if kip == "--llvm":
                dogru(args, o.startswith(b"target triple") and o.rstrip().endswith(b"}"))
                if "--mimari" in cift:
                    dogru(args, b'aarch64-unknown-none-elf' in o)
                ana = b"@dene.main(" if "--birim-modul" in cift else b"@main("
                dogru(args, ana in o)
            elif kip == "--bagimliliklar":
                son = b"arayuz" if "--arayuz-dizini" in cift else b"kaynak"
                dogru((args, o), o.strip().split(b"\t") == [b"yardim", b"./yardim.kem", son])
            else:
                bas = {"--parse": b"0\tPROGRAM", "--ast": b"0\tPROGRAM", "--token": b"KULLAN\t1\t1",
                       "--check": b"OK: ana.kem", "--checkdump": b"OK\n",
                       "--arayuz": b"KEMGU-ARAYUZ\t1\nITHAL\tyardim", "--lsp": b"Content-Length:"}
                dogru((args, o[:150]), o.startswith(bas[kip]))
        adet += 1
    print("D ·", len(SECENEK), "seçenek,", adet, "sıralı çift (köşegen dahil)")


def dosyalar(d, k):
    for s in DEGER:
        p = calistir(d, [s])
        dogru(s, p.returncode == 2 and not p.stdout and s.encode() in p.stderr and b"gerekli" in p.stderr)
    for ad in ("iki ad.kem", "ölçü.kem", "İğde çiçeği.kem"):
        (d / ad).write_bytes((d / "ornek.kem").read_bytes())
        p = calistir(d, ["--check", ad])
        dogru(ad, p.returncode == 0 and ad.encode() in p.stdout and not p.stderr)
    dosya = d / "kapali.kem"
    dosya.write_bytes(b"@")
    dosya.chmod(0)
    try:
        for ad, etiket in [("eksik.kem", "eksik"), (".", "dizin"),
                           ("a"*5000 + ".kem", "uzun"), (dosya.name, "izin")]:
            # Root altında 000 okunabilir. Sadece bu alt süreçte ayrıcalığı bırak.
            ek = {}
            if ad == dosya.name and os.geteuid() == 0:
                d.chmod(0o711)
                ek.update(user=65534, group=65534, extra_groups=[])
            p = calistir(d, ["--llvm", ad], **ek)
            dogru((etiket, p), p.returncode == 1 and not p.stdout and p.stderr)
            tur = {"eksik": "'eksik.kem' yok. Adi", "dizin": "'.' bir dizin. Icindeki", "izin": "'kapali.kem' var ama acilamadi. Okuma iznini",
                   "uzun": "cok uzun (5004 bayt). Dosya adi en cok 255"}[etiket]
            dogru((etiket, p.stderr), p.stderr.count(b"\n") == 1 and tur.encode() in p.stderr)
    finally:
        dosya.chmod(0o600)
    for ad, tur in (("ornek", "'ornek' yok. 'ornek.kem' mi demek istediniz?"), ("yok/a.kem", "('yok' dizini bulunamadi)"),
                    ("ş"*300, "'" + "ş"*20 + "...' cok uzun (600 bayt)")):
        p = calistir(d, ["--check", ad])
        dogru((ad[:20], p.stderr), (p.returncode, p.stdout) == (1, b"") and tur.encode() in p.stderr)
    for args in (["eksik.kem", "ornek.kem"], ["ornek.kem", "--llvm", "ornek.kem"], ["-", "ornek.kem"], ["ornek.kem", "-"]):
        p = calistir(d, args)
        dogru((args, p), p.returncode == 2 and not p.stdout and f"'{args[0]}' ve '{args[-1]}'".encode() in p.stderr)
    # IR için başarısız çağrı, kabuğun oluşturduğu dosyada tek bayt bırakmamalı.
    urun = d / "sonuc.ll"
    with urun.open("wb") as f:
        p = calistir(d, ["--llvm", "hata.kem"], stdout=f)
    dogru("yarım IR", p.returncode == 1 and b"T002" in p.stderr and urun.stat().st_size == 0)


def yazma(d, k):
    args = ["--llvm", "ornek.kem"]
    with open("/dev/full", "wb", buffering=0) as f:
        dolu = calistir(d, args, stdout=f)
    kapali = subprocess.run(["sh", "-c", 'exec "$@" >&-', "sh", KEM, *args],
                            cwd=d, capture_output=True, timeout=15)
    oku, yaz = os.pipe()
    os.close(oku)
    with os.fdopen(yaz, "wb", buffering=0) as f:
        boru = calistir(d, args, stdout=f)
    # Her çıktı kipi, küçük çıktıda da (tampon ancak çıkışta boşalır) ve dil sunucusunda.
    for kip in KIP + ["--lsp"]:
        for ad, yon in (("dolu", ">/dev/full"), ("kapali", ">&-")):
            p = subprocess.run(["sh", "-c", 'exec "$@" ' + yon, "sh", KEM, kip, "ana.kem"], cwd=d, timeout=15,
                               input=paket("initialize", {}, 1) + paket("shutdown", no=2) + paket("exit"),
                               stderr=subprocess.PIPE)
            dogru((kip, ad, p.returncode, p.stderr), p.returncode == 1 and b"Cikti yazilamadi" in p.stderr)
        p = calistir(d, [kip, "ana.kem"])
        dogru((kip, "yazılabilir", p.stderr), p.returncode == 0 and p.stdout and b"yazilamadi" not in p.stderr)
    for ad, p in [("dolu", dolu), ("stdout", kapali), ("boru", boru)]:
        dogru(ad, p.returncode in (0, 1, 2, -signal.SIGPIPE))
        belirti = None
        if p.returncode == 0 or not p.stderr:
            belirti = f"rc={p.returncode},stderr={len(p.stderr)}"
        k.dene(ad, belirti)
    print("D · 3 eksik argüman, 7 yol, çift kaynak, yarım IR, 3 çıktı hatası")


def dene(k):
    with tempfile.TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        for p in Path("test/cli_korpus").glob("*.kem*"):
            (d / p.name).write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
        ciftler(d)
        dosyalar(d, k)
        yazma(d, k)
