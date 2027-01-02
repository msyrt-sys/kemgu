"""Süre bağımsız kapı. Yalnız geçici IR'de gerçek yürütme sayıları."""
import subprocess as sp
import tempfile
from pathlib import Path

from ortak import derle
from sayi import sinama


def aracla(ir):
    satirlar = []
    izler = ["load <16 x i8>", "call ptr @kdl_metin_baytlardan",
             "call i1 @kdl_metin_kesirli_gecerli", "call void @kdl.ekle.i8",
             "call i32 @ja_genislik", "call {i8, i32} @arama_kmp(",
             "call void @rx_ekle(", "call void @rx_sabit_tara(",
             "call ptr @ks_aralik(", "call ptr @kdl_kesirli_metin",
             "call ptr @ks_carpan(", "call %KsUst @ks_ust(",
             "call i8 @llvm.vector.reduce.add.v16i8(", "call ptr @json_kesirli(",
             "load <64 x i8>", "call i32 @ja_bak(",
             "call ptr @kdl_metin_baytlari", "call ptr @kdl_bolge_olustur("]
    for s in ir.splitlines():
        for i, iz in enumerate(izler):
            if iz in s and (i not in (0, 14) or s.endswith(", align 1")):
                satirlar.append(f"  call void @say187(i32 {i})")
        satirlar.append(s)
    return "\n".join(satirlar) + "\ndeclare void @say187(i32)\n"


def olc(exe, girdi, bekle):
    p = sp.run([exe, "say"], input=girdi + b"\n", capture_output=True, timeout=8)
    if p.returncode and "dizi sınır ihlali".encode() in p.stderr:
        raise ValueError((girdi[:80], p.stderr[:100].decode(errors="replace")))
    p.check_returncode()
    if p.stdout != bekle + b"\n":
        raise ValueError((girdi[:80], p.stdout[:100], bekle[:100]))
    return list(map(int, p.stderr.split()))


def json(d, boz=None):
    exe = derle(d, "json", say=aracla, boz=boz)
    s = b'"' + b'abc,:{}[]xyz0123' * 256 + b'"'
    a = olc(exe, s, b'+' + s)
    t = b'[' + b'123,2.75,' * 256 + b'0]'
    b = olc(exe, t, b'+' + t)
    print("JSON yük 16", a[0], b[0], "yük 64", a[14], b[14],
          "metin", a[1], b[1], "tampona ekleme", a[3], "genel sayı", b[13], "bak", b[15])
    # [D-1775] 513 sayıda ayraç bakışı sayı başına üçü aşmaz. Girdi kopyalanmaz, kap başına bölge açılmaz.
    # [D-1779] Kökün ilk baytı ve 64. öğeden sonra öğe başına bir bakış daha: iç kap gelirse kök yığından ayrılır.
    if not 0 < b[15] <= 3 * 513 + 2 + (513 - 64) or b[16] or b[17]:
        raise ValueError(("JSON bakış, girdi kopyası veya kap bölgesi", b[15:18]))
    uzun = b'x' * 400
    c = olc(exe, b'[["' + uzun + b'"],{"k":"' + uzun + b'"}]', b'+[["' + uzun + b'"],{"k":"' + uzun + b'"}]')
    # İki dizgide 25'er blok: okuma, boy ve yazma birer geçiş.
    if c[16] or c[17] or not 3 * 48 <= c[0] <= 3 * 52:
        raise ValueError(("JSON dizgi blokları", c[0], c[16:18]))
    # json_yalin 64 bayt okur, yazıcı 16 bayt tarar. Her geçiş iç
    # dizginin tamamını kapsar. Tırnaklar iki ayrı bayttır.
    if not (a[0]*16 == a[14]*64 == len(s)-2 and a[1] == 2 and 0 < a[3] <= len(s) + 300 and
            0 < b[1] < 85 and b[2] == 0 and b[9] == 0 and b[13] == 0):
        raise ValueError("JSON blokları, ara kopya veya sayı dönüşümü")
    us = olc(exe, b'[1.2345678901234567e+200]', b'+[1.2345678901234567e+200]')
    if us[8] != 1 or us[11] != 3 or us[9] != 0 or us[13] != 1:
        raise ValueError("JSON üst basamak yolu")
    for i in range(33):
        bas = b'"' + b'a' * i
        olc(exe, bas + b'\\n"', b'+' + bas + b'\\n"')
        olc(exe, bas + b'\x01"', "-geçersiz UTF-8 veya denetim baytı".encode())
    # Çözme tamponunun sınırı: bloktan hemen sonra dört baytlık kod noktası.
    for i in range(70):
        olc(exe, b'["\\n' + b'a' * i + b'\\ud83d\\ude00' * 9 + b'"]', b'+["\\n' + b'a' * i + '😀'.encode() * 9 + b'"]')
    olc(exe, b'{"k":[null,true,false,[],{},-7,-9223372036854775808,0.5,1e-7]}',
        b'+{"k":[null,true,false,[],{},-7,-9223372036854775808,0.5,1e-07]}')
    for n in (31, 32, 33, 64, 65, 200):
        t = b'[' + b','.join(b'{"a%d":[%d]}' % (i, i) for i in range(n)) + b']'
        u = b'{' + b','.join(b'"a%d":%d' % (i, i) for i in range(n)) + b'}'
        olc(exe, t, b'+' + t)
        olc(exe, u, b'+' + u)
    olc(exe, b" " * 64 + b'[true,false,null]', b'+[true,false,null]')
    olc(exe, b'[1.23e-3,1e999]', b'-gecersiz ondalik sayi')
    olc(exe, b'[' * 129, "-JSON derinlik sınırı".encode())
    # Kök kap yığını paylaşır: iç kabın artığı köke karışmamalı, 64 eşiğinde ayrılma sırayı bozmamalı.
    for n in (0, 1, 2, 3, 63, 64, 65, 66, 130):
        for ic in (b'[]', b'[1,2,3]', b'{"k":[7,8],"m":9}', b'[' + b'5,' * 70 + b'5]'):
            for m in (0, 1, 2, 70):
                u = [b'%d' % i for i in range(n)] + [ic] + [b'%d' % i for i in range(m)]
                t = b'[' + b','.join(u) + b']'
                olc(exe, t, b'+' + t)
                t = b'{' + b','.join(b'"a%d":' % i + x for i, x in enumerate(u)) + b'}'
                olc(exe, t, b'+' + t)
    json_bellek(exe)


# [D-1779] Sınırlı döngüde bir ayrıştırmanın çağıran bölgesinde bıraktığı bayt (64 bit konak).
# Sütunlar: girdi, öğe sayısı, tavan. Tavan ölçümün %2 üstüdür.
def json_bellek(exe):
    duz = lambda n: ",".join(map(str, range(n)))
    for ad, s, n, tavan in (
            ("düz 40", f"[{duz(40)}]", 40, 3845), ("düz 1000", f"[{duz(1000)}]", 1000, 65851),
            ("düz 1000 + iç kap", f"[{duz(1000)},[1,2]]", 1001, 66259),
            ("nesne 40", "{" + ",".join(f'"a{i}":{i}' for i in range(40)) + "}", 40, 8846),
            ("nesne 200 + iç kap", "{" + ",".join(f'"a{i}":{i}' for i in range(200)) + ',"z":[1]}', 201, 36956),
            ("iç dizi 40", "[" + ",".join([f"[{duz(40)}]"] * 20) + "]", 20, 51411), ("kaçış", r'"a\nb"', 0, 163)):
        p = sp.run([exe, "bellek"], input=s.encode() + b"\n", capture_output=True, timeout=8, check=True)
        adet, bayt = map(int, p.stdout.split())
        print("JSON bellek", ad, bayt)
        if adet != n or not 0 < bayt <= tavan:
            raise ValueError(("JSON ayrıştırma belleği", ad, adet, bayt, tavan))


def arama(d, boz=None):
    exe = derle(d, "arama", say=aracla, boz=boz)

    def ara(s, p):
        bekle = f"{s.find(p)},{s.count(p) if len(p) == 1 else 0}"
        return olc(exe, s + b"\t" + p, bekle.encode())

    girdiler, beklenen = [], []
    for n in range(65):
        for p in (b"", b"z", b"az", b"aza", b"aa", b"zaa", b"aaaaa"):
            s = b"a" * n + b"zaa"
            girdiler.append(s + b"\t" + p)
            beklenen.append(f"{s.find(p)},{s.count(p) if len(p) == 1 else 0}".encode())
    olc(exe, b"\n".join(girdiler), b"\n".join(beklenen))
    ara(b"a" * 4096, b"a")
    tek = ara(b"a" * 4096, b"z")
    cift = ara(b"a" * 4096, b"aaaaZaaaa")
    yogun = ara(b"a" * 513 + b"za", b"a" * 30 + b"za")
    print("Arama yük", tek[0], cift[0], yogun[0], "yatay toplam", tek[12], "KMP", yogun[5])
    if tek[12] != 64 or tek[0] != 512 or cift[0] != 510 or cift[5] or yogun[5] != 1 or yogun[0] != 4:
        raise ValueError("tek bayt, seyrek çift veya KMP")


def regex(d, boz=None):
    exe = derle(d, "regex", say=aracla, boz=boz)
    s = b"a" * 4096 + b"z31"
    a = olc(exe, s + b"\tz[0-9]{2}", b"4096,3")
    b = olc(exe, s + b"\t[zZ][0-9]+", b"4096,3")
    duz = olc(exe, s + b"\tz31", b"4096,3")
    if duz[0] < 512 or duz[6]:
        raise ValueError("regex düz alt dizgi")
    print("Regex sabit", a[7], "Pike", a[6], b[6])
    if a[6] or a[7] != 1 or not 0 < b[6] < 12:
        raise ValueError("geçiş tablosu veya başlangıç kümesi")
    for n in (1, 2, 62, 63, 64, 65):
        olc(exe, b"a" * n + b"\ta{" + str(n).encode() + b"}", f"0,{n}".encode())
    olc(exe, "şşaab\t(a|aa)b".encode(), b"4,3")
    olc(exe, b"xyz\ta*", b"0,0")


def kesir(d, boz=None):
    adet = sinama(d, say=aracla, boz=boz)
    if adet[8] < 30000 or adet[9] != 4 or not 0 < adet[10] < 20000 or adet[11] < 60000:
        raise ValueError("en kısa aralık veya yerleşiğe dönüş")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as yol:
        json(Path(yol))
        arama(Path(yol))
        regex(Path(yol))
        kesir(Path(yol))
    print("HIZ187 OK")
