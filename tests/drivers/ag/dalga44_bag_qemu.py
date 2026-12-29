"""QMP taşıyıcı kenarını kâhin pikselleri, TCP ve DHCP tel kaydıyla doğrula."""

import gorunum139
import argparse
from pathlib import Path
import socket

from dalga12_kahin import boot, screendump
from dalga33_pencere_kahin import git
from dalga36_intel_qemu import dhcp_teli
from dalga42_masaustu_kahin import bildirim_goster, dugme_bekle, seri_komut, uygulama_hucre
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from bekle import bekle


def bag_isareti(q, w):
    gen, _, b = screendump(q.f, w / "bag-cubuk.ppm", q.response)
    i = (790 * gen + 1149) * 3
    return b[i:i + 3]


def deney(w, model, negatif, ornek):
    masa = (w / "masaustu.elf").read_bytes()
    usb, nvme, sata = imajlar(w, {"bag44.elf": (w / "bag44.elf").read_bytes()}, masaustu=masa)
    with socket.socket() as dinleyici:
        dinleyici.bind(("127.0.0.1", 0))
        dinleyici.listen(1)
        dinleyici.settimeout(20)
        port = dinleyici.getsockname()[1]
        pcap = w / "dhcp.pcap"
        ag = ("-nic", "none") if negatif else (
            "-netdev", f"user,id=lan,restrict=on,guestfwd=tcp:10.0.2.101:4444-tcp:127.0.0.1:{port}",
            "-device", f"{model},id=nic44,netdev=lan",
            "-object", f"filter-dump,id=dhcptel,netdev=lan,file={pcap}",
        )
        with boot(w, usb[0], nvme, sata, klavye="ps2", gop_coz=(1280, 800), ag_aygitlari=ag,
                  seri_baglanti=True) as (q, p, dosya):
            c = SurecConsole(w, q, p, dosya)
            uygulama_hucre(c, *gorunum139.hucre(), "> ")
            if negatif:
                git(c, 1154, 789)
                dugme_bekle(c, True)
                dugme_bekle(c, False)
                bildirim_goster(c, "Ağ yok")
                return
            with socket.socket(socket.AF_UNIX) as seri:
                seri.connect(str(w / "dalga12-uart.sock"))
                # Yenilemeye hazır ilk kirayı seri kabuktan bağımsız olarak bekle.
                bekle("ilk DHCP kirası", lambda: c.mem(c.sayi("ag_l5"), 4),
                      lambda v: int.from_bytes(v, "little") == 3, sure=20, surec=p)
                bekle("ağ göstergesi bağlı", lambda: bag_isareti(q, w),
                      lambda renk: renk == bytes.fromhex("68ce96"), surec=p)
                seri_komut(c, seri, "baslat bag44 &", b"pid=", sure=15)
                bag, adres = dinleyici.accept()
                with bag:
                    assert adres[0] == "127.0.0.1"
                    bag.settimeout(5)
                    assert bag.recv(1) == b"K"
                    q.call("set_link", {"name": "nic44", "up": False})
                    _, ekran = uygulama_hucre(c, 1032, 744, "Ağ bağlantısı kesildi", arka=gorunum139.ALT)
                    ornek.write_bytes(ekran.read_bytes())
                    bekle("TCP E100 ile bitti", dosya.read_bytes,
                          lambda s: b"DALGA44 TCP E100" in s, sure=7, surec=p)
                    seri_komut(c, seri, "ag durum", b"DHCP 0 ip 0.0.0.0 dns 0.0.0.0")
                    q.call("set_link", {"name": "nic44", "up": True})
                    bildirim_goster(c, "Ağ bağlantısı kuruldu")
                    bekle("ikinci DHCP kirası", lambda: c.mem(c.sayi("ag_l5"), 4),
                          lambda v: int.from_bytes(v, "little") == 3, sure=25, surec=p)
                    seri_komut(c, seri, "ag durum", b"DHCP 3 ip 10.0.2.15")
                seri_komut(c, seri, "masaustu kapat", b"cikis=0]\n", sure=15)
            q.call("quit")
            assert p.wait(timeout=8) == 0
        dhcp_teli(pcap)
        print(f"DALGA44 {model}: bağlantı pikselleri, TCP E100, iki DHCP DORA", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("model", choices=("e1000e", "igb"))
    ap.add_argument("ornek", type=Path)
    ap.add_argument("--negatif", action="store_true")
    a = ap.parse_args()
    deney(a.kok.resolve(), a.model, a.negatif, a.ornek.resolve())
