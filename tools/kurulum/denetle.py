"""Yerel adayın dış listesini, tar üyelerini ve iç özetlerini açmadan doğrula."""
from hashlib import sha256
import gzip
from io import BytesIO
from pathlib import Path
import sys
import tarfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from capraz import AD, KAYNAKLAR, elf
from imaj import ARSIV, CIKTI, ozetler
from paket import SURUM, oku, ortak

# Bu üreticinin küçük dil arşivi için açılmış boyut tavanı.
TAVAN = 64 * 1024**2


def arsiv_denetle(yol):
    with gzip.open(yol, "rb") as f:
        ham = f.read(TAVAN + 1)
    if len(ham) > TAVAN:
        raise ValueError("Arşiv boyutu sınırı aşıldı")
    kaynak = ortak()
    kaynak["kurucu.sh"] = (0o644, kaynak["kur.sh"][1])
    kaynak["kur.sh"] = (0o755, oku("tools/kurulum/kur-capraz.sh"))
    kaynak["bagla.py"] = (0o644, oku("tools/kurulum/bagla.py"))
    for ad in KAYNAKLAR:
        kaynak["runtime/" + ad] = (0o644, oku("runtime/" + ad))
    adlar = set(kaynak) | {"bin/kemgu.o", "SHA256SUMS"}
    toplam = []
    fark = []
    with tarfile.open(fileobj=BytesIO(ham), mode="r:") as tar:
        if tar.getnames() != [AD + "/" + ad for ad in sorted(adlar)]:
            raise ValueError("Eksik, fazla veya sırasız arşiv üyesi")
        for uye in tar:
            ad = uye.name[len(AD) + 1:]
            if not uye.isfile() or not uye.size:
                raise ValueError("Boş veya özel üye: " + ad)
            if any((uye.mtime, uye.uid, uye.gid, uye.uname, uye.gname)):
                raise ValueError("Üstveri farklı: " + ad)
            kip = 0o755 if ad in {"kemgu", "kur.sh"} else 0o644
            if uye.mode != kip:
                raise ValueError("Üye izni farklı: " + ad)
            veri = tar.extractfile(uye).read()
            if ad == "SURUM" and veri != (SURUM + "\n").encode():
                raise ValueError("Sürüm farklı")
            if ad in kaynak and veri != kaynak[ad][1]:
                fark.append(ad)
            if ad == "bin/kemgu.o":
                elf(veri)
            if ad == "SHA256SUMS":
                liste = veri
            else:
                toplam.append(f"{sha256(veri).hexdigest()}  {ad}\n")
        # tarfile ilk boş blokta durur. USTAR sonu ve dolgu da ürüne dahildir.
        son = tar.offset
        boy = tarfile.RECORDSIZE
        beklenen = ((son + 2 * tarfile.BLOCKSIZE + boy - 1) // boy) * boy
        if len(ham) != beklenen or any(ham[son:]):
            raise ValueError("Arşiv sonu farklı")
        if liste != "".join(toplam).encode():
            raise ValueError("Arşiv içi SHA256SUMS uyuşmuyor")
        if fark:
            raise ValueError("Kaynakla uyuşmayan üye: " + ", ".join(fark))


def denetle(dizin):
    liste = dizin / "SHA256SUMS"
    if liste.is_symlink() or liste.read_bytes() != ozetler(dizin):
        raise ValueError("Dış SHA256SUMS uyuşmuyor")
    ic_denetle(dizin / ARSIV)


def ic_denetle(yol):
    try:
        arsiv_denetle(yol)
    except (EOFError, gzip.BadGzipFile, tarfile.TarError, zlib.error) as hata:
        raise ValueError("Bozuk tar.gz") from hata


if __name__ == "__main__":
    try:
        denetle(CIKTI)
    except (ValueError, OSError) as hata:
        sys.exit(f"Paket reddedildi: {hata}")
    print("Paket ve iki SHA256SUMS listesi doğrulandı.")
