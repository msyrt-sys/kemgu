"""Geçici üretimi boz. Her ret kendi nedenini göstermeli."""
from hashlib import sha256
import gzip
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
    uyeler = []
    with tarfile.open(fileobj=BytesIO(arsiv)) as kaynak:
        for uye in kaynak:
            veri = kaynak.extractfile(uye).read()
            ad = uye.name.split("/", 1)[1]
            if ad == hedef:
                if islem == "sil":
                    continue
                if islem == "bag":
                    uye.type = tarfile.SYMTYPE
                    uye.linkname = "kemgu"
                    uye.size = 0
                if islem == "zaman":
                    uye.mtime = 1
                if islem == "tablo":
                    # ELF64 e_shoff konumu: struct.calcsize("<16sHHIQQ").
                    veri = veri[:40] + bytes(8) + veri[48:]
                if islem == "kip":
                    uye.mode = 0o644
                if islem in ("bayt", "yeniden"):
                    veri = bytes([veri[0] ^ 1]) + veri[1:]
            uyeler.append((ad, uye, veri))

    cikti = BytesIO()
    with tarfile.open(fileobj=cikti, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for ad, uye, veri in uyeler:
            if ad == "SHA256SUMS" and islem in ("yeniden", "tablo"):
                veri = "".join(f"{sha256(v).hexdigest()}  {a}\n"
                               for a, _, v in uyeler if a != ad).encode()
            tar.addfile(uye, BytesIO(veri))
    if islem == "son":
        cikti.write(b"artik")
    return gzip.compress(cikti.getvalue(), compresslevel=1, mtime=0)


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
                (degistir(asil, "kur.sh", "zaman"), "Üstveri"),
                (degistir(asil, "bin/kemgu.o", "tablo"), "Geçersiz ELF"),
                (degistir(asil, "ornekler/ilk.kem", "yeniden"), "Kaynakla uyuşmayan"),
                (degistir(asil, "kemgu", "kip"), "Üye izni"),
                (degistir(asil, "SURUM", "yeniden"), "Sürüm farklı"),
                (degistir(asil, "", "son"), "Arşiv sonu"),
                (degistir(asil, "bagla.py", "sil"), "Eksik, fazla"),
                (degistir(asil, "kemgu", "bag"), "Boş veya özel"),
                (degistir(asil, "ornekler/ilk.kem", "bayt"), "Arşiv içi SHA256SUMS")]:
            yol.write_bytes(veri)
            reddet(yol, neden, ic_denetle)
    finally:
        yol.write_bytes(asil)
    denetle(dizin)
