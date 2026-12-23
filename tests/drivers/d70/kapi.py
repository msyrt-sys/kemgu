"""Dalga 70. Her örnek kendi geçici dizininde iki derleyici ile çalışır."""
import hashlib
import os
import threading
import re
import shutil
from pathlib import Path
import random
import subprocess
import sys
import tempfile

KOK = Path(__file__).resolve().parents[3]
D = Path(__file__).resolve().parent
KAYNAKLAR = {p.stem: p.resolve() for p in Path("tests/drivers/d70").glob("*.kem")}
EK = ".exe" if os.name == "nt" else ""


def kos(*args, **kw):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, timeout=360, **kw).stdout


def java(ad, veri):
    return kos("java", D / "Kahin.java", ad, input=veri)


def keccak():
    r = random.Random(202)
    girdiler = [b"", b"abc", bytes([163])*200]
    girdiler += [r.randbytes(r.randrange(1025)) for _ in range(200)]
    jdk = java("keccak", b"".join(len(g).to_bytes(2, "big")+g for g in girdiler[3:]))
    assert jdk == b"".join(hashlib.sha3_256(g).digest() for g in girdiler[3:])
    for g in girdiler:
        yield (len(g).to_bytes(2, "little") + g + hashlib.sha3_256(g).digest()
               + hashlib.sha3_512(g).digest() + hashlib.shake_128(g).digest(256)
               + hashlib.shake_256(g).digest(256))


def x25519():
    # RFC 7748 §5.2. Son iki sonuç tek ve bin yinelemeye aittir.
    r = random.Random(7748)
    g = [bytes.fromhex(x) for x in (
        "a546e36bf0527c9d3b16154b82465edd62144c0ac1fc5a18506a2244ba449ac4"
        "e6db6867583030db3594c1a424b15f7c726624ec26b3353b10a903a6d0ab1c4c",
        "4b66e9d4d1b4673c5ad22691957d6af5c11b6421e0ea01d42ca4169e7918ba0d"
        "e5210f12786811d3f4b7959d0538ae2c31dbe7106fc03c3efc4cd549c715a493")]
    g += [r.randbytes(64) for _ in range(32)]
    j = java("x25519", b"".join(g))
    assert j[:64].hex() == (
        "c3da55379de9c6908e94ea4df28d084f32eccf03491c71f754b4075577a28552"
        "95cbde9476e8907d7aade45cb4b873f88b595a68799fa152e6f8f7647aac7957")
    for i, x in enumerate(g):
        yield x + j[i*32:i*32+32]
    yield bytes.fromhex("422c8e7a6227d7bca1350b3e2bb7279f7897b87bb6854b783c60e80311ae3079")
    yield bytes.fromhex("684cf59ba83309552800ef566f2f4d3c1c3887c49360e3875f2eb94d99532c51")


def polinom():
    # Doğrudan x^256 + 1 ile bölüm, dönüşümden bağımsız çarpma kâhini.
    def kod(a):
        return sum(x << (12*i) for i, x in enumerate(a)).to_bytes(384, "little")

    g = bytes(32)
    b = int.from_bytes(hashlib.shake_128(g + bytes([6, 0])).digest(672), "little")
    tum = [(b >> (12*i)) & 4095 for i in range(448)]
    assert sum(x < 3329 for x in tum[:336]) < 256
    a = [x for x in tum if x < 3329][:256]
    ham = hashlib.shake_256(g + bytes([7])).digest(128)
    e = [(((x>>j)&3).bit_count() - ((x>>(j+2))&3).bit_count()) % 3329
         for x in ham for j in (0, 4)]
    c = [sum(a[i]*e[k-i]*(1 if i <= k else -1) for i in range(256)) % 3329
         for k in range(256)]
    yield g + kod(a) + kod(e) + kod(c)


def paket(a, d):
    return sum(x << (d*i) for i, x in enumerate(a)).to_bytes(32*d, "little")


def kem(k=3, boy=1088, ad="kem"):
    # JDK PKCS#8 tohumu saklar. Açma anahtarını JDK'nın d,z ve ek değerlerinden
    # bağımsız polinom değerlendirmesi ile genişlet (FIPS 203, Denklem 4.14).
    r = random.Random(203)
    tohumlar = [r.randbytes(96) for _ in range(100)]
    j = java(ad, b"".join(tohumlar))
    n = 384*k + 32
    satir = n+128+boy
    assert len(j) == 100*satir
    kokler = [pow(17, 2*int(f"{i:07b}"[::-1], 2)+1, 3329) for i in range(128)]
    usler = [[pow(w, i, 3329) for i in range(128)] for w in kokler]
    for i, t in enumerate(tohumlar):
        a = j[i*satir:(i+1)*satir]
        ek, dz = a[:n], a[n:n+64]
        assert dz == t[:64]
        sigma = hashlib.sha3_512(dz[:32]+bytes([k])).digest()[32:]
        dk = bytearray()
        for l in range(k):
            b = hashlib.shake_256(sigma+bytes([l])).digest(128)
            s = [((x>>p)&3).bit_count()-((x>>(p+2))&3).bit_count()
                 for x in b for p in (0, 4)]
            dk += paket([sum(map(int.__mul__, u, s[h::2])) % 3329
                         for u in usler for h in (0, 1)], 12)
        dk += ek + hashlib.sha3_256(ek).digest() + dz[32:]
        yield t + ek + dk + a[n+64:]


def dsa(k=6, boy=3309, ad="dsa"):
    from dsa import genislet
    r = random.Random(204)
    girdiler = []
    veri = bytearray()
    for i in range(50):
        t = r.randbytes(32)
        veri += t
        iletiler = []
        for n in (0, 31, 257):
            m = r.randbytes(n)
            rnd = r.randbytes(32) if n else bytes(32)
            veri += n.to_bytes(2, "big")+m+rnd
            iletiler.append(m+rnd)
        girdiler.append((t, iletiler))
    j = java(ad, veri)
    n = 32+320*k
    satir = n+32+3*boy
    assert len(j) == satir*50
    for i, (t, iletiler) in enumerate(girdiler):
        a = j[i*satir:(i+1)*satir]
        pk = a[:n]
        assert a[n:n+32] == t
        sk = genislet(t, pk, k, paket)
        yield t + pk + sk + b"".join(m+a[n+32+h*boy:n+32+(h+1)*boy]
                                     for h, m in enumerate(iletiler))


def jdk():
    yield os.urandom(64)


def el_sikisma(p, veri):
    # Aynı JDK oturumunda iki derleyicinin bütün giden baytlarını karşılaştır.
    def gonder(g, n):
        (p/"vektor").write_text(g.hex(), encoding="ascii")
        a, b = [bytes(map(int, kos(p/(d+EK), cwd=p).splitlines())) for d in ("kemgu", "codegen")]
        assert a == b and len(a) == n
        return a

    with subprocess.Popen(["java", KOK/"tools/gizli/Hibrit.java", "--kip", "hibrit"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as j:
        saat = threading.Timer(60, j.kill)
        saat.start()
        try:
            g = veri + j.stdout.read(1952)
            assert len(g) == 2016
            j.stdin.write(gonder(g, 1952+1253))
            j.stdin.flush()
            g += j.stdout.read(1157+3341)
            assert len(g) == 6514
            kanit = gonder(g, 3341+32)
            j.stdin.write(kanit[:-32])
            j.stdin.flush()
            assert j.stdout.read(32) == kanit[-32:]
            assert j.wait(timeout=10) == 0
        finally:
            saat.cancel()
            if j.poll() is None:
                j.kill()
    print("KGH1 C/self ↔ JDK iki imza, onaylar ve kök eşit")


def capraz(ad, veri, cikti):
    # C ve self aynı çıktıyı verdi. Kapsül ve imzaları gerçek JDK API'sine gönder.
    ham = bytes(map(int, cikti.splitlines()))
    b = bytearray()
    if ad.startswith("kem"):
        boy = 1088 if ad == "kem" else 1568
        assert len(ham) == 100*boy
        for i, v in enumerate(veri):
            b += v[:96]+ham[i*boy:(i+1)*boy]
    else:
        boy = 3309 if ad == "dsa" else 4627
        assert len(ham) == 150*boy
        i = 0
        for v in veri:
            b += v[:32]
            j = len(v)-384-3*boy
            for n in (0, 31, 257):
                b += n.to_bytes(2, "big")+v[j:j+n+32]+ham[i:i+boy]
                i += boy
                j += n+32+boy
    java(ad+"-ters", b)


def dene(ad, uret):
    with tempfile.TemporaryDirectory(prefix="d70-", dir=KOK/"build") as td:
        p = Path(td)
        veri = list(uret())
        (p/"vektor").write_text(b"".join(veri).hex(), encoding="ascii")
        kaynak = KAYNAKLAR[{"kem1024": "kem", "dsa87": "dsa"}.get(ad, ad)]
        cikti = []
        for der in ["kemgu", "codegen"]:
            yol = KOK/"build"/(der+EK)
            kontrol = kos(yol, "--check", kaynak)
            if der == "codegen" and not kontrol.startswith(b"OK"):
                raise ValueError(kontrol)
            ir = kos(yol, "--llvm", kaynak)
            kos("clang", "-O2", "-Wno-override-module", "-x", "ir", "-", "-x", "none",
                KOK/"build/kdl_runtime.o", KOK/"build/kdl_runtime_mmio.o",
                "-o", p/(der+EK), input=ir)
            if ad != "jdk":
                cikti.append(kos(p/(der+EK), cwd=p))
        if ad == "jdk":
            return el_sikisma(p, veri[0])
        assert cikti[0] == cikti[1]
        if ad.startswith(("kem", "dsa")):
            capraz(ad, veri, cikti[0])
        print(f"{ad} {len(veri)} örnek C/self geçti", flush=True)


if __name__ == "__main__":
    from slh import slh
    from yapi import denetle
    denetle()
    deney = {
        "keccak": keccak, "x25519": x25519, "polinom": polinom,
        "kem": kem, "dsa": dsa, "jdk": jdk, "slh": slh,
        "kem1024": lambda: kem(4, 1568, "kem1024"),
        "dsa87": lambda: dsa(8, 4627, "dsa87"),
    }
    secim = sys.argv[1:] or deney
    if secim == ["--takim"]:
        # JDK 25 bulunmayan CI koşucuları. Açık dalga hedefi her kâhini ister.
        surum = kos("java", "-version", stderr=subprocess.STDOUT) if shutil.which("java") else b""
        es = re.search(rb'version "(\d+)', surum)
        if es and int(es[1]) >= 25:
            secim = deney
        else:
            print("ATLANDI Dalga 70 JDK kâhinleri, Java 25 gerekli")
            secim = ["polinom", "slh"]
    for ad in secim:
        dene(ad, deney[ad])
