"""Yerel Markdown yollarını, çapaları ve komut satırlarını çevrimdışı doğrula."""
from functools import cache
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from make_tarifleri import tarifleri_oku

KOK = Path.cwd()
KAYNAK = re.compile(r"(?:[\w.-]+/)*[\w.-]+\.(?:kem|py|sh|md|c|h|mk|tsv|lean|ld|S)$")
BAG = re.compile(r"\]\(<?([^\s)>]+)>?(?: [\"'][^)]*)?\)|^\s{0,3}\[[^]]+\]:\s*<?([^\s>]+)")
KOD = re.compile(r"`([^`\n]+)`")
MAKE = re.compile(r"^(?:mingw32-)?make\s+(.+)$")
BASLIK = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")


def dosyalar():
    return sorted([*Path(".").glob("*.md"), *Path("belgeler").rglob("*.md")])


@cache
def capalar(yol):
    gorulen = set()
    kod = False
    for satir in yol.read_text(encoding="utf-8").splitlines():
        if satir.startswith(("```", "~~~")):
            kod = not kod
        if kod:
            continue
        gorulen.update(re.findall(r'<(?:a|span) (?:name|id)="([^"]+)"', satir))
        m = BASLIK.match(satir)
        if m:
            ad = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", m[1])
            ad = re.sub(r"[^\w -]", "", ad).lower().replace(" ", "-")
            yeni, i = ad, 0
            while yeni in gorulen:
                i += 1
                yeni = f"{ad}-{i}"
            gorulen.add(yeni)
    return gorulen


def baglanti(p, ham):
    u = urlsplit(ham)
    if u.scheme or u.netloc:
        return
    yol = unquote(u.path)
    hedef = (p.parent / yol if yol else p).resolve()
    if not hedef.is_relative_to(KOK) or not hedef.exists():
        return "bağ"
    if u.fragment:
        if hedef.suffix == ".md":
            if unquote(u.fragment) not in capalar(hedef):
                return "çapa"
        elif hedef.is_file():
            m = re.fullmatch(r"L(\d+)(?:-L(\d+))?", u.fragment)
            if not m or not 1 <= int(m[1]) <= int(m[2] or m[1]) <= len(hedef.read_bytes().splitlines()):
                return "satır"


def komutlar(satir, hedefler):
    satir = re.sub(r"^(?:[A-Z_0-9]+=\S+ +)+", "", satir.split("#", 1)[0])
    if re.fullmatch(r"calistir_\w+|dalga\d+-[\w-]+", satir):
        if not any(satir in grup for grup in hedefler):
            yield "hedef", satir
    m = MAKE.match(satir)
    if m:
        parca = m[1].split()
        surucu = "tests/drivers/Makefile.drivers" in parca
        for i, ad in enumerate(parca):
            if i and parca[i-1] == "-f":
                if not Path(ad).is_file():
                    yield "makefile", ad
                continue
            if re.fullmatch(r"[\w.-]+", ad) and not ad.startswith("-") and not ad.isdigit():
                if ad not in hedefler[surucu]:
                    yield "hedef", ad
    elif re.match(r"^(?:python3?|bash|sh) ", satir):
        for ad in satir.split()[1:]:
            if ad.startswith("-") or ad == "utf8":
                continue
            if KAYNAK.fullmatch(ad) and not ad.startswith("build/") and not Path(ad).is_file():
                yield "betik", ad
            break


# Başka dönemlere ait komut metinleri ve sahipleri tarafından yönetilen kayıtlar.
# Bağlantılar ve başlıklar arşivde de denetlenir.
KAYIT = {"AGENTS.md", "CLAUDE.md", "DECISIONS_LOG.md", "LOOP.md"}
ARACLAR = set("""make mingw32-make python3 sudo export lsblk clang cat cd read grep chmod lake
udisksctl ld.lld ssh-keygen umask mkdir curl ls dd amtterm bash ssh if fi pacman printf
qemu-system-aarch64 qemu-system-x86_64 python sh ./build/kemgu build/kemgu ./build/ilk.exe
build/merhaba.exe""".split())


def sorunlar(p, hedefler, tarih):
    canli = p.name not in KAYIT and p.parent.name != "arsiv"
    betik = None
    kod = None
    for no, s in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if s.startswith(("```", "~~~")):
            kod = s[3:].strip() if kod is None else None
            continue
        if kod is not None:
            if not canli:
                continue
            if betik:
                if s.strip() == betik:
                    betik = None
                continue
            if kod in ("bash", "sh", "console"):
                son = re.search(r"<<\s*['\"]?(\w+)", s)
                if son:
                    betik = son[1]
                ilk = s.strip().removeprefix("$ ").split()
                if (ilk and not s.startswith((" ", "#")) and ilk[0] not in ARACLAR
                        and "=" not in ilk[0] and not Path(ilk[0]).is_file()):
                    yield no, "komut", ilk[0]
            if kod in ("", "bash", "sh", "shell", "console", "powershell", "text"):
                for tur, ad in komutlar(s.strip().removeprefix("$ "), hedefler):
                    yield no, tur, ad
            continue
        for m in BAG.finditer(KOD.sub("", s)):
            ad = m[1] or m[2]
            tur = baglanti(p, ad)
            if tur:
                yield no, tur, ad
        if not canli:
            continue
        for ad in KOD.findall(s):
            for tur, yol in komutlar(ad, hedefler):
                yield no, tur, yol
            if (KAYNAK.fullmatch(ad) and "/" in ad and not ad.startswith("build/") and
                    not Path(ad).is_file() and not (p.parent / ad).is_file()):
                if (p.as_posix(), ad) not in tarih:
                    yield no, "dosya", ad


def denetle():
    hedefler = [tarifleri_oku(KOK, f) for f in ("Makefile", "tests/drivers/Makefile.drivers")]
    satirlar = []
    for liste in sorted(Path("docs/drivers").glob("codex[0-9]*_belgeler.tsv")):
        baslik, *ek = liste.read_text(encoding="utf-8").splitlines()
        if baslik.split("\t") != ["yol", "okur", "durum ve ölçüm", "karar", "tarihsel veya dış adlar"]:
            raise ValueError(f"Belge envanterinin başlığı yanlış {liste}")
        satirlar.extend(ek)
    tarih, yollar = set(), set()
    for satir in satirlar:
        ad, okur, olcum, karar, eski = satir.split("\t")
        if (not okur or not olcum or karar not in {"kalsın", "birleştir", "belgeler/arsiv/"}
                or ad in yollar or (karar == "belgeler/arsiv/") != ad.startswith("belgeler/arsiv/")):
            raise ValueError(f"Geçersiz envanter satırı: {satir}")
        yollar.add(ad)
        if eski != "-":
            tarih.update((ad, x) for x in eski.split())
    fark = yollar ^ {p.as_posix() for p in dosyalar()}
    if fark:
        raise ValueError(f"Envanter eksik veya bayat: {sorted(fark)}")
    hatalar = []
    for ad, yol in sorted(tarih):
        if f"`{yol}`" not in Path(ad).read_text(encoding="utf-8") or Path(yol).is_file():
            hatalar.append(f"Geçersiz tarihsel kayıt: {ad} {yol}")
    for p in dosyalar():
        for no, tur, ad in sorunlar(p, hedefler, tarih):
            hatalar.append(f"{p}:{no}\t{tur}\t{ad}")
    print(f"Belge envanteri: {len(yollar)} belge, {len(tarih)} tarihsel/dış ad")
    if hatalar:
        raise SystemExit("\n".join(hatalar))


if __name__ == "__main__":
    denetle()
