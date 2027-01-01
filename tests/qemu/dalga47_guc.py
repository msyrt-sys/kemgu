"""ACPI güç isteği için onay, iptal ve kalıcı temiz kapanış kâhini."""
import gorunum139
from pathlib import Path
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck, wait_for
from dalga36_terminal_kahin import satiri_bul
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import uygulama_hucre
from dalga47_rapor import imaj_hazirla, rapor
from surec_elf import derle


def aygit_kapanisi(iz):
    """Son NVMe olayı kapanış bildirimi, son ATA komutu STANDBY IMMEDIATE (E0h) olmalı."""
    satir = iz.splitlines()
    nvme = [s for s in satir if "pci_nvme_mmio_" in s]
    ata = [s for s in satir if "ide_bus_exec_cmd" in s]
    assert any("doorbell" in s for s in nvme) and len(ata) > 1, "iz boş"
    assert "shutdown_set" in nvme[-1], nvme[-3:]
    assert ata[-1].rstrip().endswith("cmd 0xe0"), ata[-3:]


def kos(kok, d):
    sec = dict(klavye="ps2", ag_aygitlari=("-nic", "none"), gop_coz=(1280, 800))
    masa = kok / "masaustu.elf"
    derle(d, Path("test/kullanici/masaustu.kem"), masa)
    w, esp, nvme, sata = imaj_hazirla(kok, "guc", tani=True, masaustu=masa.read_bytes())
    iz = w / "aygit.iz"
    izle = ("-D", str(iz), "-trace", "pci_nvme_mmio_shutdown_set", "-trace", "pci_nvme_mmio_doorbell_sq",
            "-trace", "ide_bus_exec_cmd")
    with boot(w, esp, nvme, sata, kapaninca_dur=True, qemu_ek=izle, **sec) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        for tuş in ("h", "e"):
            q.call("system_powerdown")
            _, ornek = uygulama_hucre(c, 1032, 744, "Kapatılsın mı? E/H", arka=gorunum139.ALT)
            if tuş == "e":
                (w / "onay.ppm").write_bytes(ornek.read_bytes())
            assert q.call("query-status")["status"] == "running"
            if tuş == "e":
                q.call("send-key", {"keys": [{"type": "qcode", "data": "e"}]})
            else:
                c.vurus(tuş)
                wait_for(p, lambda: c.mem(c.symbols["ks_guc_onay"], 1) == b"\0")
                assert q.call("query-status")["status"] == "running"
                assert b"KAPANIS TEMIZ\n" not in icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")
        wait_for(p, lambda: q.call("query-status")["status"] == "shutdown")
        assert b"Sistem kapat" in ser.read_bytes()
        q.call("quit")
        assert p.wait(timeout=5) == 0
    aygit_kapanisi(iz.read_text(errors="replace"))
    assert b"KAPANIS TEMIZ\n" in icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")
    fsck(w, esp, "guc-temiz-esp")
    for durum, etiket in ((b"TEMIZ", "temiz"), (b"KIRLI", "kirli")):
        with boot(w, esp, nvme, sata, **sec) as (q, p, ser):
            acilis_konsolu(w, q, p, ser)
            q.call("quit")
            assert p.wait(timeout=5) == 0
        gunluk = icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")
        assert b"ONCEKI_KAPANIS " + durum + b"\n" in gunluk
        assert f"Önceki kapanış {etiket}" in rapor(esp.disk)
    w, esp, nvme, sata = imaj_hazirla(kok, "guc-elle", tani=True,
                                     programlar={"masaustu.elf": masa.read_bytes()})
    with boot(w, esp, nvme, sata, kapaninca_dur=True, **sec) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        c.input("baslat masaustu oturum")
        uygulama_hucre(c, *gorunum139.hucre(), "> ")
        q.call("system_powerdown")
        uygulama_hucre(c, 1032, 744, "Kapatılsın mı? E/H", arka=gorunum139.ALT)
        c.vurus("h")
        assert q.call("query-status")["status"] == "running"
        # İkinci isteğin görünmesi için önceki düğme olayı tüketilmiş olmalı.
        c.input("echo devam")
        satiri_bul(c, "devam", baslangic=gorunum139.hucre())
        q.call("system_powerdown")
        uygulama_hucre(c, 1032, 744, "Kapatılsın mı? E/H", arka=gorunum139.ALT)
        q.call("send-key", {"keys": [{"type": "qcode", "data": "e"}]})
        wait_for(p, lambda: q.call("query-status")["status"] == "shutdown")
        q.call("quit")
        assert p.wait(timeout=5) == 0
    assert b"KAPANIS TEMIZ\n" in icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")
    print("DALGA47 GUC QMP onay/iptal, elle açılan masaüstü ve temiz/kirli kayıt", flush=True)


if __name__ == "__main__":
    kos(Path(sys.argv[1]).resolve(), sys.argv[2])
