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
            if (d.returncode or c.returncode != 1 or
                    not re.search(rf"^{kod}\t{satir}\t[1-9]\d*$", d.stdout.decode(), re.M)
                    or f"hata[{kod}]:" not in (c.stdout + c.stderr).decode()):
                raise ValueError(f"{o.ret} bekleniyor, döküm {d.returncode}/{d.stdout!r}, kontrol {c.returncode}")
            for soz in o.bildirim:
                if soz.encode() not in c.stdout + c.stderr:
                    raise ValueError(f"tanıda {soz!r} yok")
            return
        ir = kos([DER, "--llvm", kaynak])
        if ir.returncode or not ir.stdout:
            raise ValueError(f"LLVM {ir.returncode}: {ir.stderr.decode()[:400]}")
        ll = dizin / "ana.ll"
        ll.write_bytes(ir.stdout)
        for kip in o.kip:
            calisma = dizin / str(kip)
            calisma.mkdir()
            ikili = calisma / "ana"
            bag = kos(["clang", f"-O{kip}", ll, RT, *o.bagla, "-o", ikili])
            if bag.returncode:
                raise ValueError(f"bağlama {bag.returncode}: {bag.stderr.decode()[:500]}")
            r = kos([ikili, *o.arg], cwd=calisma, input=o.girdi)
            sonuc = (r.returncode, r.stdout, r.stderr)
            bek = (-6 if "PANIK: " in o.hata else 0, o.cikti.encode(), o.hata.encode())
            if sonuc != bek:
                raise ValueError(f"O{kip} beklenen {bek!r}, gelen {sonuc!r}")
