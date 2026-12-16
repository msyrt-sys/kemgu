"""Art arda aynı aşamada takılma, üçüncü açılışta kurtarma ve sayaç sıfırlama."""

from pathlib import Path
import sys

from PIL import Image

from acilis_kaydi import icerik
from bekle import bekle, seri_oku
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga41_kur_qemu import acilis_konsolu
from dalga42_masaustu_kahin import uygulama_hucre
from dalga47_rapor import imaj_hazirla
from donanim.rapor_oku import acilislar, ozet
from surec_elf import derle


AYGITLAR = (("hda", 8, b"virtio-net"), ("e1000", 256, b"ecm"), ("nvme", 2, b"i219"))
HAZIR = b"KABUK_HAZIR\n"
TAKILMA = b"DALGA48 TAKILMA\n"


def mutasyon(kaynak, hedef, otomatik_yok):
    metin = kaynak.read_text(encoding="utf-8")
    yer = "}\nişlev kd_ag_acilis_biti()"
    assert metin.count(yer) == 1
    ek = """
    değişken deney: mantıksal=(bit==2 ve uefi_surucu_kapali(8192)) veya
        (bit==8 ve uefi_surucu_kapali(2048)) veya (bit==256 ve uefi_surucu_kapali(128));
    eğer deney ve değil surucu_init_engel(bit) {
        bm_yaz("DALGA48 TAKILMA");
        iken doğru { kdl_idle(); }
    }
"""
    metin = metin.replace(yer, ek + yer)
    if otomatik_yok:
        yer = "kara=acilis_gunluk_otomatik(eski);"
        assert metin.count(yer) == 1
        metin = metin.replace(yer, "kara=0;")
    hedef.write_text(metin, encoding="utf-8")


def dene(kok, derleyici):
    masa = kok / "masaustu.elf"
    derle(derleyici, "test/kullanici/masaustu.kem", masa)
    ag = ("-netdev", "user,id=n0,restrict=on", "-device", "e1000,netdev=n0",
          "-audiodev", "none,id=s0", "-device", "ich9-intel-hda", "-device", "hda-output,audiodev=s0")
    for surucu, bit, ayar in AYGITLAR:
        w, esp, nvme, sata = imaj_hazirla(
            kok, surucu, programlar={masa.name: masa.read_bytes()},
            tani=True, tani_ayar=b"surucu_kapali="+ayar+b"\n")
        for tur in (1, 2, 3, 4):
            with boot(w, esp, nvme, sata, klavye="ps2", gop_coz=(1280, 800),
                      ag_aygitlari=ag) as (q, p, seri):
                veri = bekle("Açılış sonucu", lambda: seri_oku(seri),
                             lambda s: HAZIR in s or TAKILMA in s, sure=45, surec=p)
                if tur == 3:
                    assert TAKILMA not in veri, surucu
                    c = acilis_konsolu(w, q, p, seri)
                    assert int.from_bytes(c.mem(c.symbols["kd_esp_otomatik_kara"], 8), "little") == bit
                    if surucu == "hda":
                        assert "NVME YOL" in veri.decode() and int.from_bytes(c.mem(c.symbols["ag_model"], 4), "little") == 1
                        assert int.from_bytes(c.mem(c.symbols["ses_hda_pci"], 4), "little") == 0
                        c.input("baslat masaustu oturum")
                        _, ppm = uygulama_hucre(c, 1032, 744, "Otomatik güvenli kip", arka=0x223249)
                        with Image.open(ppm) as kare:
                            kare.save(kok / "otomatik-guvenli.png")
                        c.vurus("esc")
                        bekle("Masaüstü kabuğa döndü", lambda: seri_oku(seri),
                              lambda s: s.endswith(HAZIR), surec=p)
                    elif surucu == "e1000":
                        assert int.from_bytes(c.mem(c.symbols["ag_model"], 4), "little") == 0
                        assert b"NVME YOL" in veri
                    else:
                        assert b"NVME YOL" not in veri
                        assert int.from_bytes(c.mem(c.symbols["ag_model"], 4), "little") == 1
                    c.expected = c.output()
                    c.shutdown()
                else:
                    assert HAZIR not in veri and b"OTOMATIK GUVENLI KIP" not in veri, (surucu, tur)

            gunluk = icerik(Fat(esp.read()), "efi/kemgu/gunluk.txt")
            uyarilar = []
            kayitlar = acilislar(gunluk, uyarilar)
            assert not uyarilar and [k[0] for k in kayitlar] == list(range(1, tur+1)), (surucu, uyarilar)
            son = kayitlar[-1][2]
            if tur == 3:
                assert f"OTOMATIK_GUVENLI {bit}\n" in son and son.endswith("KAPANIS TEMIZ\n"), son
                rapor = ozet({"GUNLUK.TXT": gunluk}, [])
                assert f"otomatik güvenli kipte kapalı sürücü {surucu}" in rapor.casefold()
            else:
                assert son.endswith(f"SURUCU_BEKLENIYOR {bit}\nKAPANIS ACIK\n"), son
        print(f"DALGA48 GUVENLI {surucu}: takılma, takılma, kurtarma, sayaç sıfır", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--mutasyon":
        mutasyon(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4] == "1")
    else:
        dene(Path(sys.argv[1]).resolve(), sys.argv[2])
