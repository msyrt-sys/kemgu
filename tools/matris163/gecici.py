"""Açık hedef tipi olan başvuruyu aynı blokta aç. Adresi döndürme."""

from model import Durum


def durumlar(tipler):
    for t in ("tam8", "tam64", "dtam64", "kesirli32", "üçlü"):
        tur, dt, a, b = tipler[t]
        yield Durum("geçici", t, "f", tur, a, b, f"DT-BEL-001,DT-TIP-005,{dt}", "", "", aile="geçici")
    yield Durum("geçici", "çeşit", "boş", "Çeşit", 1, 0, "DT-BEL-001,DT-TIP-011,DT-TIP-007",
                "", "", aile="geçici")


def beklenen(d):
    from uret import olcu
    return olcu(d.tip, d.ilk)


def onsoz(grup):
    from uret import literal, olcum
    d = grup[0]
    if d.tip == "çeşit":
        return ["çeşit Çeşit { Boş, Dolu(tam64) }",
                "işlev ölç(x: Çeşit) -> tam64 { eşleş x { Çeşit::Boş => { ver 1; } _ => { ver 0; } } }"]
    on = ["yapı Üçlü { sol: tam32; orta: tam64; sağ: tam32; }"] if d.tip == "üçlü" else []
    return on + [f"işlev f() -> {d.tur} {{ ver {literal(d.tip, d.ilk)}; }}",
                 f"işlev ölç(x: {d.tur}) -> tam64 {{ {olcum(d.tip)} }}"]


def ornek(d, ad):
    ifade = "Çeşit::Boş" if d.tip == "çeşit" else "f()"
    if d.yer == "yerel":
        return f"işlev {ad}() -> tam64 {{ değişken x: {d.tur} = {ifade}; ver ölç(x); }}"
    return f"işlev {ad}() -> tam64 {{ değişken r: &{d.tur} = &{ifade}; ver ölç(*r); }}"
