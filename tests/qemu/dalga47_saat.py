"""ESP saat diliminin masaüstü saatine ulaştığını piksel kâhiniyle doğrula."""

import gorunum139
from pathlib import Path
import sys

from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import uygulama_hucre
from dalga47_rapor import imaj_hazirla
from surec_elf import derle


def kos(kok, derleyici):
    masa = kok / "masaustu.elf"
    derle(derleyici, Path("test/kullanici/masaustu.kem"), masa)
    for no, (dilim, saat) in enumerate((("+03:30", "13:12:"), ("+14:01", "09:42:"))):
        ayar = f"saat_dilimi={dilim}\r\n".encode()
        w, esp, nvme, sata = imaj_hazirla(kok, f"saat-{no}", tani=True, tani_ayar=ayar,
                                         masaustu=masa.read_bytes())
        with boot(w, esp, nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none"),
                  gop_coz=(1280, 800)) as (q, p, seri):
            c = acilis_konsolu(w, q, p, seri)
            uygulama_hucre(c, *gorunum139.hucre(), "> ")
            uygulama_hucre(c, 1208, 784, saat, arka=gorunum139.ALT)
            assert c.mem(c.symbols["ag_ntp_oto"], 1) == b"\0"
            q.call("quit")
            assert p.wait(timeout=5) == 0
    print("DALGA47 SAAT geçerli ESP dilimi, geçersiz değer ve varsayılan NTP kipi", flush=True)


if __name__ == "__main__":
    kos(Path(sys.argv[1]).resolve(), sys.argv[2])
