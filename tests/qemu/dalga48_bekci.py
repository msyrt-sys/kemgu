"""QEMU'da üç aygıtın başlatılması, durdurulması ve ESP tanı kaydı."""

from pathlib import Path
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_kahin import Console, boot
from dalga47_rapor import imaj_hazirla


AYGITLAR = {0x0108: (2, b"NVME"), 0x0200: (256, b"E1000"), 0x0403: (8, b"HDA")}


def mutasyon(yol, kara_atla):
    metin = yol.read_text(encoding="utf-8")
    degisiklikler = (
        ("iken (kem_mmio_oku32(bar+8)&1)!=durum {", "iken doğru {"),
        ("_ => { y=bm_yurut(bar,istek); }\n                    }\n                }\n                ag_e1k_init_durdur",
         """_ => {
             y=bm_yurut(bar,istek);
             eğer s.sira==7 { y.deger=y.deger|67108864; s.bekleme=0; }
         }
                    }
                }
                ag_e1k_init_durdur"""),
        ("GcIstek::Yaz32(ofs,v) => { bd_msi_komut(d,ofs,v); y=gc_bos(); }",
         """GcIstek::Oku32(ofs) => {
             y=bm_yurut(d.bar,r);
             eğer son!=0 ve ofs==28 { y.deger=y.deger&4294967294; }
         }
         GcIstek::Yaz32(ofs,v) => { bd_msi_komut(d,ofs,v); y=gc_bos(); }"""),
    )
    if kara_atla:
        degisiklikler += (("surucu_init_kara=surucu_init_kara|bit", "surucu_init_kara=bit"),)
    for eski, yeni in degisiklikler:
        assert metin.count(eski) == 1, eski
        metin = metin.replace(eski, yeni)
    yol.write_text(metin, encoding="utf-8")


def pci_aygitlari(q):
    def yuru(ds):
        for d in ds:
            yield d
            yield from yuru(d.get("pci_bridge", {}).get("devices", []))

    return {d["class_info"]["class"]: d for kok in q.call("query-pci")
            for d in yuru(kok["devices"]) if d["class_info"]["class"] in AYGITLAR}


def dene(kok, kip):
    w, esp, nvme, sata = imaj_hazirla(kok, "konuk", tani=True, tani_ayar=b"tani=1\n")
    ag = ("-netdev", "user,id=n0,restrict=on", "-device", "e1000,netdev=n0",
          "-audiodev", "none,id=s0", "-device", "ich9-intel-hda", "-device", "hda-output,audiodev=s0")
    ariza = kip == "suskun"
    beklenen = sum(b for b, _ in AYGITLAR.values()) if ariza else 0
    with boot(w, esp, nvme, sata, ag_aygitlari=ag) as (q, p, seri):
        c = Console(w, q, p, seri)
        assert "KABUK_HAZIR" in seri.read_text()

        def oku(adres, boy):
            return int.from_bytes(c.mem(adres, boy), "little")

        ecam = oku(c.symbols["pci_ecam_yollari"], 8)
        assert ecam
        aygitlar = pci_aygitlari(q)
        assert aygitlar.keys() == AYGITLAR.keys()
        for sinif, d in aygitlar.items():
            taban = oku(ecam + 8*d["bus"], 8)
            assert taban
            a = taban + (d["slot"]*8+d["function"])*4096
            assert oku(a, 2) == d["id"]["vendor"]
            pci_komut = oku(a+4, 2)
            assert bool(pci_komut & 4) != ariza, (sinif, pci_komut)
            if ariza:
                assert pci_komut & 1024, (sinif, pci_komut)
                bar = next(r["address"] for r in d["regions"] if r["bar"] == 0)
                assert bar > 0
                if sinif == 0x0108:
                    assert oku(bar+20, 4) & 1 == 0, "NVMe CC.EN"
                    # CC.EN temizlenince gerçek QEMU denetleyicisi INTMS'yi sıfırlar.
                    yer = oku(a+52, 1) & 252
                    for _ in range(48):
                        assert yer >= 64, "NVMe MSI-X PCI yeteneği yok"
                        if oku(a+yer, 1) == 17:
                            assert oku(a+yer+2, 2) & 0xc000 == 0x4000, "NVMe MSI-X maskesi"
                            break
                        yer = oku(a+yer+1, 1) & 252
                    else:
                        raise AssertionError("NVMe MSI-X yetenek zinciri")
                elif sinif == 0x0200:
                    assert (oku(bar+256, 4) | oku(bar+1024, 4)) & 2 == 0
                    assert oku(bar+208, 4) == 0
                else:
                    assert oku(bar+32, 4) == 0 and (oku(bar+76, 1) | oku(bar+92, 1)) & 2 == 0
        kara = oku(c.symbols["surucu_init_kara"], 8)
        assert kara == beklenen, ("sürücü kara listesi", kara, beklenen)
        c.shutdown()
    fat = Fat(esp.read())
    gunluk = icerik(fat, "efi/kemgu/gunluk.txt")
    for _, ad in AYGITLAR.values():
        assert (b"SURUCU ZAMAN ASIMI " + ad + b"\n" in gunluk) == ariza, ad
    assert gunluk.endswith(b"KAPANIS TEMIZ\n")
    print(f"DALGA48 BEKCI {kip}: PCI, DMA, kesmeler ve ESP, kara liste={kara}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--mutasyon":
        mutasyon(Path(sys.argv[2]), sys.argv[3] == "1")
    else:
        dene(Path(sys.argv[1]).resolve(), sys.argv[2])
