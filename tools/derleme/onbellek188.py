"""Yerel, sınırlı IR nesne önbelleği. Bağlama her çağrıda yeniden yapılır."""
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kapi"))
from kilitli import kilit_al


def acik():
    return all(os.getenv(k) != "0" for k in (
        "KEMGU_IR_ONBELLEK", "KEMGU_ELF_ONBELLEK", "KEMGU_CEKIRDEK_ONBELLEK"))


@lru_cache(maxsize=4)
def kimlik(yol, damga):
    # Aynı sürüm dizgesini bildiren yerel derleyicileri de ayır.
    return (str(yol), sha256(yol.read_bytes()).hexdigest(),
            subprocess.check_output([yol, "--version"]).decode("utf-8"),
            subprocess.check_output([yol, "-dumpmachine"]).decode("ascii"))


def anahtar(veri, bayrak, arac):
    # Hedef geçersiz kılındığında -target da sıralı bağımsız değişkenlerdedir.
    baslik = json.dumps(["ir188-v1", arac, bayrak], separators=(",", ":")).encode()
    h = sha256(baslik + b"\0")
    h.update(veri)
    return h.hexdigest()


class Onbellek:
    def __init__(self, kok=None, sinir=256 << 20, adet=8192):
        self.kok = kok or KOK / "build/ir188"
        # Ortak depoyu 16 bağımsız bölmeye ayır. Her yayın en çok
        # 512 kaydı tarar, bütün bölmelerin toplamı üst sınırı aşamaz.
        self.oneki = 1 if kok is None else 0
        self.sinir = sinir // 16**self.oneki
        self.adet = adet // 16**self.oneki
        clang = Path(shutil.which("clang") or "clang").absolute()
        st = clang.stat()
        self.arac = kimlik(clang, (st.st_dev, st.st_ino, st.st_size, st.st_ctime_ns))

    def kaydet(self, yol, veri):
        # Tek dosyada sağlama ve içerik. Başka anahtardan taşınmış sağlam
        # nesne de reddedilsin. Yayın ve budama aynı kısa kilidin altında.
        veri = sha256(yol.stem.encode() + veri).digest() + veri
        if len(veri) > self.sinir:
            return
        with kilit_al(yol.parent / "yayin"):
            for eski in yol.parent.glob(".yaz-*"):
                eski.unlink()
            with NamedTemporaryFile(dir=yol.parent, prefix=".yaz-", delete=False) as f:
                f.write(veri)
            os.replace(f.name, yol)
            dosyalar = []
            for kayit in yol.parent.glob("*.nesne"):
                st = kayit.stat()
                dosyalar.append((st.st_mtime_ns, kayit, st.st_size))
            boy = 0
            for i, (_, kayit, n) in enumerate(sorted(dosyalar, reverse=True)):
                if i >= self.adet or boy + n > self.sinir:
                    kayit.unlink()
                else:
                    boy += n

    def oku(self, yol):
        """Çağıran yayın kilidini tutar. Sağlama dosya adına da bağlıdır."""
        if yol.exists():
            kayit = yol.read_bytes() if yol.stat().st_size <= self.sinir else b""
            veri = kayit[32:]
            if veri and sha256(yol.stem.encode() + veri).digest() == kayit[:32]:
                return veri
            print(f"IR188 bozuk kayıt, yeniden derleniyor: {yol.stem[:12]}", file=sys.stderr)
            yol.unlink()
        return None

    def al(self, ir, bayrak, hedef, uret):
        """İsabeti döndür. Üretim hata verirse hiçbir şey yayımlama."""
        k = anahtar(ir, bayrak, self.arac)
        yol = self.kok / k[:self.oneki] / (k + ".nesne")
        # Budama hiçbir zaman parça kilidi istemez. Derleme sırasında öteki
        # önekler serbesttir. Okunan baytlar budamadan sonra da geçerlidir.
        with kilit_al(self.kok / k[:2]):
            with kilit_al(yol.parent / "yayin"):
                veri = self.oku(yol)
                if veri:
                    yol.touch()
                    hedef.write_bytes(veri)
                    return True
            uret()
            if not hedef.stat().st_size:
                raise ValueError("Derleyici boş nesne üretti")
            self.kaydet(yol, hedef.read_bytes())
            return False
