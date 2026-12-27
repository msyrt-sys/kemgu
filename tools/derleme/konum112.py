"""İçeri alınmış IR satırlarını ayrı bir DWARF örnekleme ikilisinde ayır."""

from collections import Counter
import re

from deney112 import kos


def konumlar(ll):
    # Sanal dosyanın satırları doğrudan IR satırlarıdır.
    bilgi = [
        '!llvm.dbg.cu = !{!10000}',
        '!llvm.module.flags = !{!10001}',
        '!10000 = distinct !DICompileUnit(language: DW_LANG_C, file: !10002, producer: "112", isOptimized: true, runtimeVersion: 0, emissionKind: FullDebug)',
        '!10001 = !{i32 2, !"Debug Info Version", i32 3}',
        '!10002 = !DIFile(filename: "konum112.ll", directory: ".")',
        '!10003 = !DISubroutineType(types: !10004)',
        '!10004 = !{}',
    ]
    cikti, sinif = [], {}
    ad = None
    for i, satir in enumerate(ll.splitlines(), 1):
        if satir.startswith("define "):
            ad = satir.split("@", 1)[1].split("(", 1)[0].strip('"')
            no = 10004 + i
            bilgi.append(f'!{no} = distinct !DISubprogram(name: "f{i}", scope: !10002, file: !10002, line: {i}, type: !10003, scopeLine: {i}, spFlags: DISPFlagDefinition | DISPFlagOptimized, unit: !10000)')
            satir = satir.removesuffix("{") + f"!dbg !{no} {{"
        elif satir == "}":
            ad = None
        elif ad and satir.startswith("  ") and not satir.endswith("[") and not satir.startswith("    "):
            if ad.startswith(("kdl.al.", "kdl.yaz.")) and any(
                x in satir for x in ("%np =", "%n =", "%u = icmp ult", "br i1 %u,")
            ):
                sinif[i] = "sınır"
            elif ad == "stdlib.metin.karakter_sayisi":
                sinif[i] = "UTF-8"
            elif ad.startswith("kdl.ekle."):
                sinif[i] = "ekle"
            elif ad.startswith("kdl.bayt"):
                sinif[i] = "önek"
            bilgi.append(f"!{10004+i} = !DILocation(line: {i}, column: 1, scope: !{no})")
            satir += f", !dbg !{10004+i}"
        cikti.append(satir)
    return "\n".join(cikti+bilgi)+"\n", sinif


def satirlar(sinif, x, pc):
    adet = Counter()
    frekans = Counter(pc)
    satir = kos(["addr2line", "-e", x, *map(hex, frekans)]).decode().splitlines()
    for a, yer in zip(frekans, satir, strict=True):
        m = re.search(r"konum112.ll:(\d+)", yer)
        if m:
            adet[sinif.get(int(m[1]), "diğer IR")] += frekans[a]
    if not adet:
        raise ValueError("IR konumları eksik")
    print("IR", adet, flush=True)
