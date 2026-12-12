"""TLS KeyUpdate isteği, şifreli yanıt ve close_notify için gerçek QEMU kapısı."""

import os
from pathlib import Path
import socketserver
import subprocess
import sys
import threading

from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.hazmat.primitives.asymmetric import ed25519

from dalga39_tls_qemu import sert, boot, komut, derle, imajlar, SurecConsole
from dalga39_tls_sunucu_kahin import TLSKahin
from dalga12_kahin import wait_for


def kos(derleyici):
    w = Path("build/t39u-" + Path(derleyici).name).resolve()
    w.mkdir(exist_ok=True)
    leaf = ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(1, 33)))
    root = ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
    yaprak = x509.load_pem_x509_certificate(sert("web", "kok", leaf, root, 1, False))
    kok = sert("kok", "kok", root, root, 2, True)
    kaynak = w / "tls_probe.kem"
    kaynak.write_bytes(Path(__file__).with_name("dalga39_tls_konuk.kem.in").read_bytes())
    elf = w / "tls_probe.elf"
    derle(derleyici, kaynak, elf)
    subprocess.run(["bash", "test/bm_x86_uefi_harness.sh"], check=True, env={
        **os.environ, "UEFI_DERLEYICI": derleyici, "UEFI_CALISMA_DIZINI": str(w),
        "UEFI_YALNIZ_DERLE": "1", "UEFI_KAYNAK": "test/ornekler/kem_os_x86_kabuk.kem",
    })
    usb, nvme, sata = imajlar(w, {elf.name: elf.read_bytes()}, guven_pem=kok)
    with socketserver.TCPServer(("127.0.0.1", 0), TLSKahin) as sunucu:
        sunucu.kip = "keyupdate"
        sunucu.hatalar = []
        sunucu.olculen = []
        sunucu.yaprak = yaprak.public_bytes(Encoding.DER)
        sunucu.anahtar = leaf
        isci = threading.Thread(target=sunucu.serve_forever)
        isci.start()
        try:
            yon = f"guestfwd=tcp:10.0.2.100:443-cmd:nc -N 127.0.0.1 {sunucu.server_address[1]}"
            net = ("-netdev", f"user,id=n0,restrict=on,{yon}", "-device", "e1000,netdev=n0")
            with boot(w, usb[0], nvme, sata, ag_aygitlari=net, cpu_modeli="max,+rdrand") as (q, p, seri):
                c = SurecConsole(w, q, p, seri)
                c.run("ag ayarla 10.0.2.15/24 10.0.2.2", b"AG AYAR OK\n")
                sonuc = komut(c, "tls_probe 443", sure=45)
                assert b"TLS PROBE OK 4865" in sonuc, sonuc
                wait_for(p, lambda: sunucu.olculen or sunucu.hatalar, seconds=5)
                assert sunucu.olculen == ["keyupdate"] and not sunucu.hatalar, sunucu.hatalar
                c.expected = c.output()
                c.shutdown()
        finally:
            sunucu.shutdown()
            isci.join()
    print("TLS KeyUpdate ve yeni anahtarla close_notify doğrulandı", flush=True)


if __name__ == "__main__":
    kos(sys.argv[1])
