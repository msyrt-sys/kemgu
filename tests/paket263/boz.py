"""Ürünü değil geçici kopyaları boz. Her ret kendi nedenini göstermeli."""
from io import BytesIO
import tarfile

from denetle import denetle
from imaj import ARSIV, ozetler


def reddet(dizin, neden):
    try:
        denetle(dizin)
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
    liste = dizin / "SHA256SUMS"
    asil, ozet = yol.read_bytes(), liste.read_bytes()
    try:
        yol.unlink()
        reddet(dizin, "Eksik, boş veya bağlı")
        yol.write_bytes(asil[:-1])
        reddet(dizin, "Dış SHA256SUMS")
        # Geçerli dış özetle sınayarak iç denetimin gerçekten çalıştığını ölç.
        for veri, neden in [
                (asil[:-1], "Bozuk tar.gz"),
                (degistir(asil, "bagla.py", "sil"), "Eksik, fazla"),
                (degistir(asil, "kemgu", "bag"), "Boş veya özel"),
                (degistir(asil, "ornekler/ilk.kem", "bayt"), "Arşiv içi SHA256SUMS")]:
            yol.write_bytes(veri)
            liste.write_bytes(ozetler(dizin))
            reddet(dizin, neden)
    finally:
        yol.write_bytes(asil)
        liste.write_bytes(ozet)
    denetle(dizin)
