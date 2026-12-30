"""Geçici üretimi boz. Her ret kendi nedenini göstermeli."""
from io import BytesIO
import tarfile

from denetle import denetle, ic_denetle
from imaj import ARSIV


def reddet(dizin, neden, denetim=denetle):
    try:
        denetim(dizin)
    except ValueError as hata:
        if not str(hata).startswith(neden):
            raise
        print("Ret OK ·", neden)
        return
    raise ValueError("Bozma kaçtı: " + neden)


def degistir(arsiv, hedef, islem):
    cikti = BytesIO()
    with tarfile.open(fileobj=BytesIO(arsiv)) as kaynak, tarfile.open(
            fileobj=cikti, mode="w:gz", compresslevel=1, format=tarfile.USTAR_FORMAT) as tar:
        for uye in kaynak:
            veri = kaynak.extractfile(uye).read()
            if uye.name.split("/", 1)[1] == hedef:
                if islem == "sil":
                    continue
                if islem == "bag":
                    uye.type = tarfile.SYMTYPE
                    uye.linkname = "kemgu"
                    uye.size = 0
                if islem == "bayt":
                    veri = bytes([veri[0] ^ 1]) + veri[1:]
            tar.addfile(uye, BytesIO(veri))
    return cikti.getvalue()


def bozmalar(dizin):
    yol = dizin / ARSIV
    asil = yol.read_bytes()
    try:
        yol.unlink()
        reddet(dizin, "Eksik, boş veya bağlı")
        yol.write_bytes(asil[:-1])
        reddet(dizin, "Dış SHA256SUMS")
        # İç denetimi doğrudan çağır. Her örnekte değişmeyen diskleri yeniden okuma.
        for veri, neden in [
                (asil[:-1], "Bozuk tar.gz"),
                (degistir(asil, "bagla.py", "sil"), "Eksik, fazla"),
                (degistir(asil, "kemgu", "bag"), "Boş veya özel"),
                (degistir(asil, "ornekler/ilk.kem", "bayt"), "Arşiv içi SHA256SUMS")]:
            yol.write_bytes(veri)
            reddet(yol, neden, ic_denetle)
    finally:
        yol.write_bytes(asil)
    denetle(dizin)
