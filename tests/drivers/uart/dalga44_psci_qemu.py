"""ARM kabuğunun gerçek PSCI SYSTEM_OFF çağrısı ve DTB yokluk biçimi."""

import argparse
from pathlib import Path

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from surec_imaj import dosyali_fat


def deney(w, elf):
    dosyali_fat(w / "esp.fat", {})
    dosyali_fat(w / "veri.fat", {})
    _, bolum = gpt(w / "disk.img", [(w / "esp.fat", 0, ESP), (w / "veri.fat", 0, DATA)])
    with kabuk_ac(w / "kapat", elf, disk=bolum.disk, ek=("-no-shutdown",)) as (c, q, _):
        q.call("system_powerdown")
        c.komut("echo dtb-kabuk", b"dtb-kabuk\n")
        assert q.call("query-status")["status"] == "running"
        c.komut("yaz son.txt dalga44-psci", b"")
        c.yaz(b"kapat\n")
        bekle("PSCI konuk kapanışı", lambda: q.call("query-status")["status"],
              lambda s: s == "shutdown", sure=7, surec=c.surec)
        assert b"ARM PSCI SYSTEM_OFF" in c.seri.read_bytes()
        assert any(o["event"] == "SHUTDOWN" and o["data"]["guest"]
                   and o["data"]["reason"] == "guest-shutdown" for o in q.olaylar)
        q.call("quit")
        assert c.surec.wait(timeout=5) == 0
    fat = Fat(bolum.read())
    assert fat.get("/son.txt") == b"dalga44-psci"
    fat.verify_info()
    print("DALGA44 ARM PSCI SYSTEM_OFF: QMP konuk kapanışı ve FAT")


def yokluk(w, elf):
    # QEMU virt kendi PSCI düğümünü ekler. Bu çekirdek kapanışta boş DTB adresi alır.
    with kabuk_ac(w / "yok", elf) as (c, q, _):
        c.komut("kapat", b"HATA PSCI SYSTEM_OFF yok\n")
        c.komut("echo devam", b"devam\n")
        assert q.call("query-status")["status"] == "running"
    print("DALGA44 ARM PSCI yokluğu: açık hata ve çalışan kabuk")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("derleyici", type=Path)
    ap.add_argument("--kaynak", type=Path, default=Path("build/kem_os_comb.kem"))
    ap.add_argument("--psci-yok", action="store_true")
    a = ap.parse_args()
    w = a.kok.resolve()
    w.mkdir(parents=True, exist_ok=True)
    imaj = derle(w, a.derleyici, a.kaynak)
    (yokluk if a.psci_yok else deney)(w, imaj)
