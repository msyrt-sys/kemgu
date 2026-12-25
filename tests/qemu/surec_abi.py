#!/usr/bin/env python3
"""ABI tablosunu iki mimarinin gerçek dalları ve sarmalayıcılarıyla denetle."""

import re
from pathlib import Path


def islevler(metin, desen):
    eslesen = list(re.finditer(desen, metin, re.M))
    for i, m in enumerate(eslesen):
        yield m.groups(), metin[m.end():eslesen[i + 1].start() if i + 1 < len(eslesen) else len(metin)]


def belge(mimari):
    txt = Path("belgeler/KEMGU_OS_Syscall_ABI.md").read_text(encoding="utf-8")
    out = {}
    satir = r"^\| (\d+) \| (\w+) \| (\d+) \|[^\n]+\| ([^|\n]+) \|$"
    for no, ad, adet, mimariler in re.findall(satir, txt, re.M):
        if ad.startswith("eski_") or mimari not in mimariler.split(", "):
            continue
        if int(no) in out:
            raise ValueError(f"Belgelenen numara yineleniyor: {no}")
        out[int(no)] = (ad, int(adet))
    return out


def sarma():
    kaynaklar = ("runtime/kullanici/x86_64/kem_sis.kem",
                 "runtime/mimari/x86_64/kullanici/kem_surec_abi.kem")
    metin = "\n".join(Path(yol).read_text(encoding="utf-8") for yol in kaynaklar)
    out = {}
    for (ad, args), govde in islevler(metin, r"^çıplak işlev sis_(\w+)\(([^)]*)\)"):
        m = re.search(r"\bsis_cagir\((\d+),[ \t]*([^\n;]*)\);", govde)
        if m:
            no = int(m[1])
            parametreler = re.findall(r"(\w+):\s*(?:metin|tam64)", args)
            if no in out:
                raise ValueError(f"Sarmalayıcı numarası yineleniyor: {no}")
            gercek = set(re.findall(r"\b\w+\b", m[2])) & set(parametreler)
            if len(gercek) != len(parametreler):
                raise ValueError(f"Sarmalayıcı argümanı çağrıya taşınmıyor: {ad}")
            out[no] = (ad, len(gercek))
    return out


def dagitici(dallar_icin=None):
    dosyalar = {
        "runtime/mimari/x86_64/kem_gorev_hw.kem": ("kdl_syscall_isle", {"arg", "arg2", "arg3"}),
        "runtime/mimari/x86_64/kem_surec_hw.kem": ("kxs_hizmet", {"a", "b", "c"}),
        "test/ornekler/kem_os_vfs_ortak.kem": ("ksv_dagit", {"a", "c", "d"}),
    }
    kaynaklar = {yol: Path(yol).read_text(encoding="utf-8") for yol in dosyalar}
    sabitler = dict(re.findall(
        r"^sabit KX_SIS_(\w+): tam64 = (\d+);", "\n".join(kaynaklar.values()), re.M
    ))
    eski = {10: "tik", 11: "pid", 13: "cik", 14: "durum"}
    sec = set(eski) | {int(n) for n in sabitler.values()}
    out = {}
    for yol, (islev, args) in dosyalar.items():
        bas = re.search(rf"^(?:çıplak )?işlev {islev}\([^\n]+\{{\n", kaynaklar[yol], re.M)
        govde = kaynaklar[yol][bas.end():].split("\n}", 1)[0]
        dallar = re.findall(
            r"^    (eğer num == [^\n]+?\{[^\n]*)(\n(?:        [^\n]*\n?)*)?",
            govde, re.M
        )
        for kosul, govde in dallar:
            kullanim = set(re.findall(r"\b\w+\b", kosul + govde)) & args
            for kod in re.findall(r"num == (\d+|KX_SIS_\w+)", kosul):
                if kod.isdecimal():
                    no = int(kod)
                    if no not in eski:
                        continue
                    ad = eski[no]
                else:
                    ad = kod.removeprefix("KX_SIS_").lower()
                    no = int(sabitler[ad.upper()])
                deger = (ad, len(kullanim))
                if no in out and out[no] != deger:
                    raise ValueError(f"Dağıtıcı dalları uyuşmuyor: {no} {out[no]} {deger}")
                out[no] = deger
                if dallar_icin is not None:
                    dallar_icin.setdefault(no, []).append((yol, kosul + govde))
    if set(out) != sec:
        raise ValueError(f"Dağıtıcı dalı eksik: {sec - set(out)}")
    return out


def arm_dosya(belgelenen=None):
    s = Path("runtime/mimari/arm64/kem_dosya_abi.kem").read_text(encoding="utf-8")
    sonuc = {}
    for ad, arg, no, gecen in re.findall(
        r"^çıplak işlev kul_sis_(\w+)\(([^)]*)\) -> tam64 \{ ver kul_afd_svc\((\d+),([^)]*)\);", s, re.M
    ):
        isimler = re.findall(r"(\w+): tam64", arg)
        assert gecen.split(",") == isimler + ["0"] * (3-len(isimler))
        assert int(no) not in sonuc
        sonuc[int(no)] = (ad, len(isimler))
    fd = Path("runtime/mimari/arm64/kem_fd_hw.kem").read_text(encoding="utf-8")
    surec = Path("runtime/mimari/arm64/kem_surec_hw.kem").read_text(encoding="utf-8")

    def numaralar(govde):
        return {int(no) for no in re.findall(r"\bnum\s*==\s*(\d+)", govde) if int(no) >= 40}

    aktar = re.search(r"^çıplak işlev kap_dosya_syscall\([^\n]+\{\n(.*?)^}", surec, re.M | re.S)[1]
    yonlendirilen = numaralar(aktar)
    for bas, son in re.findall(r"num\s*>=\s*(\d+)\s+ve\s+num\s*<=\s*(\d+)", aktar):
        yonlendirilen.update(range(int(bas), int(son) + 1))
    istisna = re.search(r"^çıplak işlev kap_istisna\([^\n]+\{\n(.*?)^}", surec, re.M | re.S)[1]
    dogrudan = numaralar(istisna)
    if belgelenen is not None:
        beklenen = {no: tanim for no, tanim in belgelenen.items() if no >= 40}
        assert sonuc == beklenen, (sonuc, beklenen)
    assert yonlendirilen == numaralar(fd), (yonlendirilen, numaralar(fd))
    assert yonlendirilen.isdisjoint(dogrudan) and yonlendirilen | dogrudan == set(sonuc)
    print(f"ARM SVC v2: {len(sonuc)} çağrının numarası, x0–x2 argümanları ve çekirdek dalları eşleşti")
    return sonuc


def elf_parcalari():
    # Eski derleme yolları aynı kaynağı okumalı. İki kapıda da kullanılan
    # mimari parçaların karşılığını ve dışarı verdikleri işlevleri denetle.
    ortak = {p.name: p.read_bytes() for p in Path("runtime/kullanici/ortak").glob("*.kem")}
    x86 = {p.name: p.read_bytes() for p in Path("runtime/kullanici/x86_64").glob("*.kem")}
    arm = {p.name: p.read_bytes() for p in Path("runtime/kullanici/arm64").glob("*.kem")}
    for ad in ortak.keys() - {"kem_basla.kem"}:
        assert x86.pop(ad) == ortak[ad], ad
    for p in Path("runtime/kullanici/arm64/parcalar").glob("*.kem"):
        arm["parcalar/" + p.name] = p.read_bytes()
    for p in Path("runtime/kullanici/x86_64/parcalar").glob("*.kem"):
        x86["parcalar/" + p.name] = p.read_bytes()
    assert arm.keys() == x86.keys(), arm.keys() ^ x86.keys()

    def islevler_ve_mimari(ad, metin, mimari):
        s = metin.decode("utf-8")
        assert set(re.findall(r"mimari\s*:\s*(\w+)", s)) <= {mimari}, ad
        return sorted(re.findall(r"^(?:çıplak )?işlev (\w+)\(", s, re.M))

    for ad in arm:
        a = islevler_ve_mimari(ad, arm[ad], "arm64")
        b = islevler_ve_mimari(ad, x86[ad], "x86_64")
        assert a and a == b, (ad, a, b)


if __name__ == "__main__":
    elf_parcalari()
    a, b, c = belge("x86_64"), sarma(), dagitici()
    arm_dosya(belge("arm64"))
    if set(range(73, 91)) - a.keys():
        raise SystemExit("Ağ ABI dizisinde eksik çağrı")
    if set(range(91, 95)) - a.keys():
        raise SystemExit("SMP ABI dizisinde eksik çağrı")
    if a != b or a != c:
        for no in sorted(a.keys() | b.keys() | c.keys()):
            d, s, k = a.get(no), b.get(no), c.get(no)
            if d != s or d != k:
                print(f"ABI {no}: belge={d}, sarmalayıcı={s}, dağıtıcı={k}")
        raise SystemExit(1)
    print(f"✓ ABI v2: {len(a)} çağrının numarası ve argüman sayısı eşleşiyor")
