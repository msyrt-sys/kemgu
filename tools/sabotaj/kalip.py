"""Sınama dosyalarını çalıştırmadan sabitleri ve bozma tablolarını oku."""
import ast
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re


@lru_cache(None)
def oku(yol):
    with Path(yol).open(encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


@dataclass(frozen=True)
class Kalip:
    dosya: str
    satir: int
    hedef: str
    eski: str
    yeni: str
    kapi: str
    adet: int = 1
    sayiyor: bool = True
    bolum: str = ""
    neden: str = ""


def deger(x, adlar):
    # eval/exec yok. Sadece veri ifadelerine izin ver.
    if isinstance(x, ast.Constant):
        return x.value.decode() if isinstance(x.value, bytes) else x.value
    if isinstance(x, ast.JoinedStr):
        return "".join(str(deger(a.value if isinstance(a, ast.FormattedValue) else a, adlar))
                       for a in x.values)
    if isinstance(x, ast.Name) and x.id in adlar:
        return adlar[x.id]
    if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add):
        return deger(x.left, adlar) + deger(x.right, adlar)
    if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Pow) and isinstance(x.right, ast.Constant):
        if 0 <= x.right.value <= 64:
            return deger(x.left, adlar) ** x.right.value
    if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Sub):
        return deger(x.left, adlar) - deger(x.right, adlar)
    if isinstance(x, ast.BinOp) and isinstance(x.op, ast.FloorDiv):
        return deger(x.left, adlar) // deger(x.right, adlar)
    if isinstance(x, ast.BinOp) and isinstance(x.op, ast.Mult):
        return deger(x.left, adlar) * deger(x.right, adlar)
    if isinstance(x, ast.Call):
        if isinstance(x.func, ast.Name) and x.func.id == "str":
            return str(deger(x.args[0], adlar))
        if isinstance(x.func, ast.Name) and x.func.id == "Path":
            return deger(x.args[0], adlar)
        if isinstance(x.func, ast.Attribute):
            s = deger(x.func.value, adlar)
            if x.func.attr == "encode":
                return s
            if x.func.attr == "replace":
                return s.replace(*(deger(a, adlar) for a in x.args))
            if x.func.attr == "split":
                return s.split(*(deger(a, adlar) for a in x.args))
    if isinstance(x, ast.Subscript):
        return deger(x.value, adlar)[deger(x.slice, adlar)]
    if isinstance(x, (ast.Tuple, ast.List)):
        return tuple(deger(a, adlar) for a in x.elts)
    raise ValueError(ast.unparse(x))


class Sinama:
    def __init__(self, yol, kapi="elle", kod=None):
        self.yol = yol
        self.kapi = kapi
        self.kod = oku(yol) if kod is None else kod
        self.agac = ast.parse(self.kod, filename=yol)
        self.dugumler = sorted(ast.walk(self.agac), key=lambda x: getattr(x, "lineno", 0))

    def sabitler(self, satir):
        adlar = {}
        for x in self.dugumler:
            if getattr(x, "lineno", 0) >= satir:
                break
            if isinstance(x, ast.Assign) and isinstance(x.targets[0], ast.Name):
                ad = x.targets[0].id
                try:
                    adlar[ad] = deger(x.value, adlar)
                except (ValueError, TypeError, IndexError, KeyError):
                    adlar.pop(ad, None)
        return adlar

    def hesapla(self, x):
        return deger(x, self.sabitler(x.lineno))

    def tablo(self, ad):
        x, = (n.value for n in self.dugumler if isinstance(n, ast.Assign)
              and isinstance(n.targets[0], ast.Name) and n.targets[0].id == ad)
        return x.values if isinstance(x, ast.Dict) else x.elts

    def dongu(self, *alanlar):
        for x in self.dugumler:
            if isinstance(x, ast.For) and isinstance(x.target, ast.Tuple):
                adlar = [ast.unparse(a) for a in x.target.elts]
                if set(alanlar) <= set(adlar) and isinstance(x.iter, (ast.List, ast.Tuple)):
                    for satir in x.iter.elts:
                        yield satir, [satir.elts[adlar.index(a)] for a in alanlar]

    def cagrilar(self, *adlar):
        for x in self.dugumler:
            if isinstance(x, ast.Call) and ast.unparse(x.func).split(".")[-1] in adlar:
                yield x

    def kalip(self, x, hedef, eski, yeni, **alan):
        def ac(a):
            return self.hesapla(a) if isinstance(a, ast.AST) else a
        return Kalip(self.yol, x.lineno, ac(hedef), ac(eski), ac(yeni),
                     alan.pop("kapi", self.kapi), **alan)

    def ciftler(self, hedef, **alan):
        for x, (eski, yeni) in self.dongu("eski", "yeni"):
            yield self.kalip(x, hedef, eski, yeni, **alan)


def gomulu(yol, kapi):
    # Kabuk içinde Python: satır numaraları özgün betiğe ait kalır.
    metin = oku(yol)
    for m in re.finditer(r"<<\s*['\"]?(PY\w*|KEM\w*|PORT_KEM)['\"]?[^\n]*\n(.*?)^\1\s*$", metin, re.M | re.S):
        yield Sinama(yol, kapi, "\n" * metin.count("\n", 0, m.start(2)) + m[2])
