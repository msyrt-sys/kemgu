"""PCI NIC'i QMP kayıtları, DHCP, HTTPS ve SSH ile doğrula."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
import socket
import subprocess
import sys

import paramiko

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "uart"))
from dalga36_pty_qemu import SeriKosucu, bekle, qemu_pty, uefi_komutu, usb_hazirla

from dalga37_kanal_qemu import KULLANICI, VERI, Oturum, sunucu
from dalga37_openssh_qemu import indirme_sunuculari
from dalga39_https_qemu import DUZ
from dalga12_fat import Fat


KIMLIK = {"e1000e": (0x8086, 0x10D3), "igb": (0x8086, 0x10C9), "rtl8139": (0x10EC, 0x8139)}
MAC = bytes.fromhex("525400444455")


def kayit(qmp, adres, boy="w"):
    cevap = qmp.call("human-monitor-command", {"command-line": f"xp /1{boy}x {adres:#x}"})
    return int(cevap.rsplit(":", 1)[1].strip(), 16)


def nic_dogrula(qmp, model):
    nic, = [a for y in qmp.call("query-pci") for a in y["devices"] if a.get("qdev_id") == "nic44"]
    assert (nic["id"]["vendor"], nic["id"]["device"]) == KIMLIK[model], nic
    bar_no = 1 if model == "rtl8139" else 0
    bar = next(r["address"] for r in nic["regions"] if r["bar"] == bar_no)
    if model == "rtl8139":
        mac = (kayit(qmp, bar) | kayit(qmp, bar + 4, "h") << 32).to_bytes(6, "little")
        assert mac == MAC, (mac, MAC)
        assert kayit(qmp, bar + 55, "b") & 12 == 12
        assert kayit(qmp, bar + 68) & 0x188F == 0x000A, "RTL8139 Rx sarmalı veya filtre"
        rx = kayit(qmp, bar + 48)
        assert rx and rx % 4096 == 0
        assert [kayit(qmp, bar + 32 + 4 * i) for i in range(4)] == [
            rx + 16384 + 2048 * i for i in range(4)]
        return bar
    mac = (kayit(qmp, bar + 0x5400) | (kayit(qmp, bar + 0x5404) & 65535) << 32).to_bytes(6, "little")
    assert mac == MAC, (mac, MAC)
    rx, tx = (kayit(qmp, bar + ofs) for ofs in (0x2808, 0x3808))
    assert (rx, tx) == (512, 512), ("Intel halka uzunlukları", rx, tx)
    if model == "igb":
        srrctl = kayit(qmp, bar + 0x280C)
        assert srrctl & 0x0E00007F == 0x02000002, ("igb gelişmiş Rx tanımlayıcısı", srrctl)
    return bar


def deney(kok, model, negatif):
    programlar = {p.name: p.read_bytes() for p in (kok / "ssh.elf", kok / "indir.elf")}
    with ExitStack() as akis:
        web, guven, fwd = indirme_sunuculari(kok, akis)
        istemci = kok / "ssh_client"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", istemci], check=True)
        istemci_acik = istemci.with_suffix(".pub").read_text(encoding="ascii").split()[1]
        esp, veri = usb_hazirla(kok, programlar, guven_pem=guven, dosyalar={"client": istemci.read_bytes()})
        ssh = akis.enter_context(socket.socket())
        ssh.bind(("127.0.0.1", 0))
        ssh.listen(1)
        ssh.settimeout(50)
        port = ssh.getsockname()[1]
        anahtar = kok / "ssh_host"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", anahtar], check=True)
        host = paramiko.Ed25519Key(filename=str(anahtar))
        komut = uefi_komutu(kok) + [
            "-no-reboot", "-cpu", "max,+rdrand", "-device", "qemu-xhci,id=x",
            "-drive", f"file={esp.disk},if=none,id=boot,format=raw",
            "-device", "usb-storage,bus=x.0,drive=boot,bootindex=1",
            "-device", "usb-kbd,bus=x.0",
        ]
        if negatif:
            komut += ["-nic", "none"]
        else:
            komut += ["-netdev", f"user,id=lan,restrict=on{fwd},guestfwd=tcp:10.0.2.101:2222-tcp:127.0.0.1:{port}",
                      "-device", f"{model},id=nic44,netdev=lan,mac={MAC.hex(':')}"]
        with ThreadPoolExecutor(max_workers=1) as havuz, qemu_pty(kok, komut) as (p, qmp, hedef):
            with (kok / "intel44.jsonl").open("w", encoding="utf-8") as log, SeriKosucu(hedef, log) as seri:
                qmp.call("cont")
                seri.bekle()
                if negatif:
                    assert b"\nHATA ag arayuzu yok\n" in seri.komut("ag phy")
                    assert b"\n44-nic-yok\n" in seri.komut("echo 44-nic-yok")
                    print(f"DALGA44 {model} aygıtsız: ağ hatası ve çalışan kabuk", flush=True)
                    return
                bar = nic_dogrula(qmp, model)
                bekle("PCI DHCP", lambda: seri.komut("ag durum"),
                      lambda s: b"\nDHCP 3 ip 10.0.2.15 " in s, sure=25, surec=p)
                phy = seri.komut("ag phy")
                if model == "rtl8139":
                    assert not kayit(qmp, bar + 88, "b") & 4, "RTL8139 MediaStatus.LinkBad"
                    assert b"PHY rtl8139 link 1" in phy, phy
                else:
                    assert kayit(qmp, bar + 8) & 2, "Intel STATUS.LU kapalı"
                    assert f"PHY {model} link 1 Mbps 1000 duplex tam BMSR-link 1".encode() in phy, phy
                assert b"DNS TCP 10.0.2.100" in seri.komut("ag dns tcp 10.0.2.100")
                https_yol = "/diskler/usb0p2/https.bin"
                sonuc = seri.komut(f"indir https://dalga39.test/duz {https_yol}")
                assert f"indir tamam {len(DUZ)}".encode() in sonuc, sonuc
                assert [istek[0] for istek in web.satirlar] == ["/duz"], web.satirlar

                seri.komut("disa HOME=/ram")
                seri.komut("mkdir /ram/.ssh")
                seri.komut(f"yaz /ram/.ssh/known_hosts [10.0.2.101]:2222 ssh-ed25519 {host.get_base64()}")
                durum = Oturum()
                durum.acik = istemci_acik
                es = havuz.submit(sunucu, ssh, host, durum, False)
                ssh_son = seri.komut(
                    f"ssh -i /diskler/usb0p2/veri/client {KULLANICI}@10.0.2.101:2222 cikti > /diskler/usb0p2/ssh.bin",
                    sure=35,
                )
                assert b"SSH-STDERR" in ssh_son, ssh_son
                assert b"\n23\n" in seri.komut("echo $?")
                seri.komut("sync")
            qmp.call("quit")
            assert p.wait(timeout=10) == 0
            es.result(timeout=25)
            assert durum.denemeler == [("publickey", True)]
            assert durum.istek == [("exec", b"cikti")]
        fat = Fat(veri.read())
        assert fat.get("/https.bin") == DUZ
        assert fat.get("/ssh.bin") == VERI
        print(f"DALGA44 {model}: MMIO, DHCP, yerel HTTPS ve SSH ({len(VERI)} bayt) birebir", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("model", choices=KIMLIK)
    ap.add_argument("--negatif", action="store_true")
    a = ap.parse_args()
    deney(a.kok.resolve(), a.model, a.negatif)
