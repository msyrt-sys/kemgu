"""ARM64'te kılavuzun ortak dosya işlemleri ve seri kabuğa özgü örnekler."""
from pathlib import Path
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from kullanici import oturum


def kos(c):
    adet = 0
    for komut, cikti in oturum(Path("belgeler/kullanici/arm.md")):
        c.komut(komut, cikti.encode())
        adet += 1
    if adet != 3:
        raise ValueError("ARM örnek sayısı değişti")
    for komut, cikti in [("echo merhaba", "merhaba\n"), ("yaz /ev/not.txt ilk", ""),
                          ("cat /ev/not.txt", "ilk\n"), ("yaz /ev/not.txt son", "HATA var\n"),
                          ("cat /ev/not.txt", "ilk\n"), ("echo son > /ev/not.txt", ""),
                          ("cat /ev/not.txt", "son\n")]:
        c.komut(komut, cikti.encode())
    print(f"ARM64 seri kabuk: {adet} örnek ve 7 ortak komut")


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as td:
        with kabuk_ac(Path(td) / "arm", Path("build/kem_os.img").resolve()) as (c, _, _):
            kos(c)
