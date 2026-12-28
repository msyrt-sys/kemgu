"""Tek girişli, gerektiğinde kardeş modüllü konak deneyleri."""
from dataclasses import dataclass, field
from pathlib import Path
import re
import subprocess
import tempfile

DER = Path("build/codegen").resolve()
RT = Path("build/kdl_runtime.o").resolve()


@dataclass
class Ornek:
    ad: str
    bag: str
    kaynak: str
    cikti: str = ""
    ret: str = ""
    hata: str = ""
    dosya: dict = field(default_factory=dict)
    kip: tuple = (0,)
    girdi: bytes = b""
    arg: tuple = ()
    bildirim: tuple = ()
    bagla: tuple = ()
    turlar: tuple = ()
    yalniz_kontrol: bool = False

    def kimlikler(self):
        for b in self.bag.split():
            alan, sira, *numaralar = b.split(".")
            for n in numaralar:
                yield f"DT-{alan}-{int(sira):03}.{int(n):02}"


def ana(govde, ust=""):
    return ust + "işlev main() -> tam32 {\n" + govde + "\nver 0;\n}\n"


def cift(ad, bag, kaynak, dogru, yanlis, kod, cikti="", **ek):
    if not dogru or kaynak.count(dogru) != 1 or dogru == yanlis:
        raise ValueError(f"{ad} ikizlerin ayrıldığı yer tek değil")
    satir = kaynak[:kaynak.index(dogru)].count("\n") + 1
    yield Ornek(ad, bag, kaynak, cikti, **ek)
    yield Ornek(ad + "-ret", bag, kaynak.replace(dogru, yanlis),
                ret=kod if ":" in kod else f"{kod}:{satir}", dosya=ek.get("dosya", {}))


def kos(komut, **ek):
    return subprocess.run(komut, capture_output=True, timeout=8, **ek)


class Ayrisma(ValueError):
    """Yalnız doğrulanmış kabul/ret ayrışmaları bekleyebilir."""

    def __init__(self, gelen):
        self.gelen = gelen
        super().__init__(f"Gerçekleşen {gelen}")


def dene(o, kok):
    """Tanı satırı kaynağın başından sayılır. Her kipi temiz dizinde çalıştır."""
    with tempfile.TemporaryDirectory(dir=kok) as td:
        dizin = Path(td)
        kaynak = dizin / "ana.kem"
        kaynak.write_bytes(o.kaynak.encode())
        for ad, metin in o.dosya.items():
            yol = dizin / ad
            yol.parent.mkdir(exist_ok=True, parents=True)
            yol.write_bytes(metin.encode())
        if o.ret:
            kod, satir = o.ret.split(":")
            d = kos([DER, "--checkdump", kaynak])
            c = kos([DER, "--check", kaynak])
            if d.returncode == c.returncode == 0 and d.stdout == b"OK\n" and c.stdout.startswith(b"OK:"):
                raise Ayrisma("kabul")
            if (d.returncode or c.returncode != 1 or
                    not re.search(rf"^{kod}\t{satir}\t[1-9]\d*$", d.stdout.decode(), re.M)
                    or f"hata[{kod}]:" not in (c.stdout + c.stderr).decode()):
                raise ValueError(f"{o.ret} bekleniyor, döküm {d.returncode}/{d.stdout!r}, kontrol {c.returncode}")
            for soz in o.bildirim:
                if soz.encode() not in c.stdout + c.stderr:
                    raise ValueError(f"tanıda {soz!r} yok")
            return
        if o.yalniz_kontrol:
            d = kos([DER, "--checkdump", kaynak])
            if d.returncode or d.stdout != b"OK\n":
                raise ValueError(f"imza {d.stdout!r}")
            return
        ir = kos([DER, "--llvm", kaynak])
        if ir.returncode == 1:
            d = kos([DER, "--checkdump", kaynak])
            c = kos([DER, "--check", kaynak])
            m = re.fullmatch(rb"([A-Z]+[0-9]+)\t([0-9]+)\t[0-9]+\n", d.stdout)
            if m and not d.returncode and c.returncode == 1 and b"hata["+m[1]+b"]:" in c.stdout+c.stderr:
                raise Ayrisma(m[1].decode()+":"+m[2].decode())
        if ir.returncode or not ir.stdout:
            raise ValueError(f"LLVM {ir.returncode}: {ir.stderr.decode()[:400]}")
        ll = dizin / "ana.ll"
        ll.write_bytes(ir.stdout)
        for kip in o.kip:
            calisma = dizin / str(kip)
            calisma.mkdir()
            ikili = calisma / "ana"
            ek = []
            if "PANIK: " in o.hata or o.turlar:
                nesne = kok / "panik.o"
                if not nesne.exists():
                    subprocess.run(["clang", "-c", "test/dilkural129/panik.c", "-o", nesne], check=True)
                ek.append(nesne)
            bag = kos(["clang", f"-O{kip}", ll, RT, *ek, *o.bagla, "-o", ikili])
            if (bag.returncode == 1 and b"call i32 @memcpy(" in ir.stdout
                    and b"defined with type 'i32' but expected 'ptr'" in bag.stderr):
                raise Ayrisma("memcpy-i32")
            if bag.returncode:
                raise ValueError(f"bağlama {bag.returncode}: {bag.stderr.decode()[:500]}")
            for arg, cikti, hata in o.turlar or [(o.arg, o.cikti, o.hata)]:
                r = kos([ikili, *arg], cwd=calisma, input=o.girdi)
                sonuc = (r.returncode, r.stdout, r.stderr)
                bek = (-6 if "PANIK: " in hata else 0, cikti if isinstance(cikti, bytes) else cikti.encode(), hata.encode())
                if sonuc != bek:
                    raise ValueError(f"O{kip} {arg} beklenen {bek!r}, gelen {sonuc!r}")
