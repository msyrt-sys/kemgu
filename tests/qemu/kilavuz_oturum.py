"""Tek açılışta kılavuzdaki bütün klavye girdilerini ve seri yanıtları sına."""
from pathlib import Path
from tempfile import TemporaryDirectory
import time

from ag_es import EthernetEs
from dalga12_kahin import boot
from dalga58_pxe import derle
from kilavuz import denetle
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from yardim_kayit import yardim_satirlari


def kos(w):
    komutlar = denetle()
    derle(w, "kemgu")
    usb, nvme, sata = imajlar(w, {})
    es = EthernetEs()
    with es, boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=(
            "-netdev", es.qemu_netdev(), "-device", "e1000,netdev=n0")) as (q, p, s):
        kabuk = SurecConsole(w, q, p, s)

        def adlar(veri):
            gelen = sorted(veri.decode().split())
            beklenen = sorted(ad for ad, _ in yardim_satirlari())
            if gelen != beklenen:
                raise ValueError(f"Yardım komutları farklı: {gelen}")

        kabuk.run("yardim", adlar)
        for komut, cikti in komutlar:
            kabuk.run(komut, cikti.encode())
        kabuk.shutdown()
    print(f"QEMU kılavuz: {len(komutlar)} komut ve çıktı eşit")


if __name__ == "__main__":
    bas = time.monotonic()
    with TemporaryDirectory(dir="build", prefix="kilavuz-") as td:
        kos(Path(td).resolve())
    sure = time.monotonic() - bas
    print(f"Kılavuz süresi {sure:.1f} sn")
    if sure > 180:
        raise SystemExit("Kılavuz süresi üç dakikayı aştı")
