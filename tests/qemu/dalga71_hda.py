"""QMP ile seçilen HDA'nın SOL ve ESP açılış raporlarını karşılaştır."""
from pathlib import Path
import sys

from acilis_kaydi import icerik
from ag_iki_konuk import hazir
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_kahin import boot, wait_for
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga54_model import tani_disk


def dene(w, derleyici):
    # G6 seri tanısını QEMU Intel HDA üzerinde aç, gerçek keşif çağrılarını say.
    kod = CEKIRDEK.read_text(encoding="utf-8")
    sol = "sol: mantıksal=kem_pci_oku32(bdf,0)==0x06c88086;"
    imza = "işlev hda_kesfet("
    assert kod.count(sol) == 2 and kod.count(imza) == 1
    kod = kod.replace(sol, "sol: mantıksal=doğru;")
    yer = kod.index("{", kod.index(imza)) + 1
    kaynak = w / CEKIRDEK.name
    kaynak.write_text(kod[:yer] + '\n    bm_yaz("HDA_KESIF");' + kod[yer:], encoding="utf-8")
    cekirdek_derle(w, derleyici, kaynak)
    for ad, kodek in (("duplex", True), ("bos", False)):
        acilis(hazir(w, ad), derleyici, kodek)


def acilis(w, derleyici, kodek):
    usb, nvme, sata = tani_disk(w)
    seri = w / "sol.log"
    ek = ("-nic", "none", "-chardev", f"file,id=sol,path={seri}",
          "-device", "pci-serial,chardev=sol,prog_if=2",
          "-audiodev", "none,id=s", "-device", "intel-hda,id=h")
    if kodek:
        ek += ("-device", "hda-duplex,audiodev=s")
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ek) as (q, p, _):
        wait_for(p, lambda: seri.is_file() and b"KABUK_HAZIR" in seri.read_bytes(), seconds=60)
        ses, = [a for a in q.call("query-pci")[0]["devices"] if a.get("qdev_id") == "h"]
        bdf = ses["bus"] * 256 + ses["slot"] * 8 + ses["function"]
        q.call("quit")
        assert p.wait(timeout=10) == 0
    satirlar = seri.read_text(encoding="utf-8", errors="replace").splitlines()
    rapor = icerik(Fat(usb[0].read()), "efi/kemgu/donanim.txt")
    assert rapor == icerik(Fat(usb[1].read()), "donanim.txt")
    esp = rapor.decode().splitlines()
    onek = f"PCI_BAG {bdf} "
    iz = [s for s in satirlar if s.startswith((onek, "HDA_ADIM", "HDA_KESIF"))]
    assert satirlar.count("HDA_KESIF") == 1, iz
    assert satirlar.count(f"HDA_ADIM 1 BDF {bdf}") == 1, iz
    assert satirlar.count("HDA_ADIM 7 bagli") == int(kodek), iz
    durum = "bağlı" if kodek else "başlatılamadı HDA codec cikis yolu yok"
    if kodek:
        assert satirlar.index("HDA_ADIM 7 bagli") < satirlar.index(onek + durum)
    for veri in (satirlar, esp):
        assert [s for s in veri if s.startswith(onek)] == [onek + durum], iz
        assert ("HDA_CIKIS 3 2" in veri) == kodek
        assert sum(s.startswith("HDA_CODEC 0 ") for s in veri) == int(kodek)
    print(f"HDA OK {derleyici} BDF {bdf} tek keşif, SOL ve ESP: {durum}", flush=True)


if __name__ == "__main__":
    with calisma_dizini("hda71-") as td:
        dene(Path(td), sys.argv[1])
