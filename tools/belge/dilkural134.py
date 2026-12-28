"""Okurun programlarını doğrudan soru dosyasından al. Ölçülen satırı kâhin değildir."""
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import time

from ek134 import ekler, metinler
from ornek129 import DER, RT

SORULAR = Path("otomasyon/chatgpt/dalga134_sorular.md")
DIZIN = Path("test/dilkural129")
KIPLER = ("O0", "O2", "asan")
SAN = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-g"]


def okur():
    metin = SORULAR.read_text(encoding="utf-8")
    for m in re.finditer(r"^## (S\d+[a-z]?) .*?\n(.*?)(?=^## |\Z)", metin, re.M | re.S):
        dosya = {}
        for kod in re.findall(r"^```kemgu\n(.*?)^```$", m[2], re.M | re.S):
            bas = re.match(r"// ([a-z]+\.kem)\n", kod)
            ad = bas[1] if bas else "ana.kem"
            if ad in dosya:
                raise ValueError(f"{m[1]} yinelenen modül {ad}")
            dosya[ad] = kod
        if "ana.kem" not in dosya:
            raise ValueError(f"{m[1]} giriş yok")
        yield m[1], dosya


def derle(*args):
    subprocess.run(["clang", *args], timeout=60, check=True)


def hazirla(kok):
    derle(*SAN, "-O1", "-c", "runtime/kdl_runtime.c", "-o", kok / "san.o")
    for ad in ("panik", "bekle134"):
        derle("-Wall", "-Wextra", "-Werror", "-c", DIZIN / f"{ad}.c", "-o", kok / f"{ad}.o")


def olc(kok, ad, dosya, ret):
    dizin = kok / ad
    dizin.mkdir()
    for isim, metin in dosya.items():
        (dizin / isim).write_bytes(metin.encode())
    ana = dizin / "ana.kem"
    c = subprocess.run([DER, "--check", ana], capture_output=True, timeout=15)
    d = subprocess.run([DER, "--checkdump", ana], capture_output=True, check=True, timeout=15)
    ir = subprocess.run([DER, "--llvm", ana], capture_output=True, timeout=15)
    if ir.returncode == 1:
        kodlar = re.findall(rb"^hata\[(\w+)\]:", c.stdout + c.stderr, re.M)
        if (c.returncode != 1 or not kodlar or
                kodlar != [s.split(b"\t")[0] for s in d.stdout.splitlines()]):
            raise ValueError(f"{ad} tanı uyuşmuyor {d.stdout!r} {c.stdout!r} {c.stderr!r}")
        yield "ret", d.stdout.decode().strip().replace("\t", ":").replace("\n", ",")
        return
    ir.check_returncode()
    if c.returncode or not c.stdout.startswith(b"OK:") or d.stdout != b"OK\n":
        raise ValueError(f"{ad} kabul yolları ayrıştı {c.stdout!r} {d.stdout!r}")
    if ret:
        raise ValueError(f"{ad} ret beklenirken kabul edildi")
    for kip in KIPLER:
        calisma = dizin / kip
        calisma.mkdir()
        ll = calisma / "ana.ll"
        ikili = calisma / "ana"
        kod = ir.stdout
        bayrak, nesne = ["-" + kip], RT
        if kip == "asan":
            # Ham LLVM girdisinde Clang ön ucu çalışmaz. ASan özniteliğini ayrıca koy.
            kod, n = re.subn(rb"^(define [^\n]+) \{$", rb"\1 sanitize_address {", kod, flags=re.M)
            if not n or n != len(re.findall(rb"^define ", kod, re.M)):
                raise ValueError(f"{ad} ASan işlev sayısı")
            bayrak, nesne = [*SAN, "-O1"], kok / "san.o"
        ll.write_bytes(kod)
        ek = [kok / "bekle134.o", "-Wl,--wrap=pthread_cond_wait"] if ad == "S36" else []
        derle(*bayrak, ll, nesne, kok / "panik.o", *ek, "-lm", "-pthread", "-o", ikili)
        try:
            p = subprocess.run([ikili], cwd=calisma, capture_output=True, input=b"",
                               timeout=1 if ad == "S36" else 30)
        except subprocess.TimeoutExpired as hata:
            if ad != "S36" or hata.stdout or hata.stderr != b"S36\n":
                raise
            yield kip, "bekliyor"
            continue
        if ad == "S36":
            raise ValueError(f"S36 {kip} beklemeden döndü {p.returncode} {p.stdout!r} {p.stderr!r}")
        if p.returncode == -signal.SIGABRT and re.fullmatch(rb"PANIK: [^\n]+\n", p.stderr):
            sonuc = "panik " + p.stderr[7:-1].decode() + "|" + p.stdout.decode()
        elif not p.returncode and not p.stderr and not p.stdout.startswith(b"panik "):
            sonuc = p.stdout.decode()
        else:
            raise ValueError(f"{ad} {kip} {p.returncode} {p.stdout!r} {p.stderr!r}")
        if ad in {"B49", "B50"}:
            sonuc += "dosya=" + (calisma / "iz").read_bytes().hex()
        yield kip, sonuc.replace("\n", r"\n")


def kaynaklar():
    yield from okur()
    for grup in (metinler, ekler):
        for ad, kod in grup():
            yield ad, {"ana.kem": kod}


def envanter(tablo, cumle):
    bas, *satirlar = tablo.splitlines()
    if bas != "soru\tdurum\tdayanak\tbeklenen":
        raise ValueError("Soru tablosu başlığı")
    kurallar = {}
    for satir in cumle.splitlines()[1:]:
        kimlik, _, _, kanit, _ = satir.split("\t")
        kurallar[kimlik.removeprefix("DT-")] = kanit
    # 129 bu iki ön yüz denetimini tanır. Burada çalışma sonucu da zorunlu.
    yeni = {k for k, v in kurallar.items() if v == "check,dump"}
    baglar = set()
    sorular = {}
    for satir, (ad, dosya) in zip(satirlar, kaynaklar(), strict=True):
        no, tur, bag, bek = satir.split("\t")
        if no != ad or ad in sorular or not bek:
            raise ValueError(f"{ad} eksik, sırasız veya yinelenmiş soru")
        if tur == "E":
            baglar.add(bag)
        elif tur == "Y":
            if bag not in kurallar and bag not in {"yerlesik", "gramer", "G006"}:
                raise ValueError(f"{ad} bilinmeyen kural {bag}")
        elif not ((tur == "K" and re.fullmatch(r"K[1-9]\d*", bag)) or
                  (tur == "C" and re.fullmatch(r"C134-\d{3}", bag))):
            raise ValueError(f"{ad} geçersiz sınıf veya bulgu")
        sorular[ad] = dosya, bek
    if not yeni or yeni != baglar:
        raise ValueError(f"Cümle ile örnek farklı {sorted(yeni ^ baglar)}")
    adet = tuple(sum(ad.startswith(k) for ad in sorular) for k in "SMB")
    if adet != (53, 4, 64):
        raise ValueError(f"Soru sayısı değişti {adet}")
    return sorular


def denetle(kok, ad, dosya, bek):
    ret = bool(re.fullmatch(r"[A-Z]+\d{3}:\d+:\d+(?:,[A-Z]+\d{3}:\d+:\d+)*", bek))
    kipler = ("ret",) if ret else KIPLER
    for kip, (gelen, sonuc) in zip(kipler, olc(kok, ad, dosya, ret), strict=True):
        if (kip, bek) != (gelen, sonuc):
            raise ValueError(f"{ad} {kip} beklenen {bek!r}, gelen {gelen} {sonuc!r}")
    return ret


def main():
    bas = time.monotonic()
    sorular = envanter((DIZIN / "sorular134.tsv").read_text(encoding="utf-8"),
                       (DIZIN / "cumle.tsv").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir=RT.parent) as td:
        kok = Path(td)
        hazirla(kok)
        ret = sum(denetle(kok, ad, *veri) for ad, veri in sorular.items())
    print(f"Dalga 134: {len(sorular)} soru, {ret} ret, "
          f"{len(sorular)-ret} × {', '.join(KIPLER)}, {time.monotonic()-bas:.2f} sn")


if __name__ == "__main__":
    main()
