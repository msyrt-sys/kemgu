"""Bağlı dizin ve imaj tanı özetini QEMU'nun yazdığı dosyalardan karşılaştır."""

from pathlib import Path
import subprocess
import sys

from acilis_kaydi import icerik
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Console, boot, screendump, wait_for
from psf_kahin import font_yukle, glif_ciz, karsilastir
from surec_imaj import imajlar
from uefi_imaj import hazirla_uefi


def rapor(yol):
    return subprocess.check_output(
        [sys.executable, "-B", "tools/donanim/rapor_oku.py", str(yol)], encoding="utf-8")


def imaj_hazirla(kok, ad, *, programlar=None, **esp_ayar):
    w = kok / ad
    w.mkdir()
    (w / "esp").symlink_to(kok / "esp", target_is_directory=True)
    (w / "k.elf").symlink_to(kok / "k.elf")
    usb, nvme, sata = imajlar(w, programlar or {})
    ilk = w / "esp-ilk.img"
    hazirla_uefi(ilk, w / "esp/EFI/BOOT/BOOTX64.EFI", w / "k.elf", **esp_ayar)
    esp, _ = gpt(w / "rapor.img", [(ilk, 2048, ESP), (usb[1].disk, usb[1].start, DATA)])
    return w, esp, nvme, sata


def dene(kok, kip):
    ayar = b"surucu_kapali=e1000e\n" if kip == "kara" else b"acilis_menu=1\n"
    w, esp, nvme, sata = imaj_hazirla(kok, kip, tani=True, panik=True, tani_ayar=ayar)
    imaj = esp.disk
    ag = ("-netdev", "user,id=nic,restrict=on", "-device", "e1000e,netdev=nic")
    if kip == "hda-yanitsiz":
        ag += ("-audiodev", "none,id=ses", "-device", "intel-hda", "-device", "hda-output,audiodev=ses")
    with boot(w, esp, nvme, sata, ag_aygitlari=ag, smp=2) as (q, p, seri):
        if kip != "kara":
            wait_for(p, lambda: seri.exists() and b"KEMGU ACILIS MENUSU" in seri.read_bytes(), seconds=35)
            q.call("send-key", {"keys": [{"type": "qcode", "data": "2" if kip == "guvenli" else "1"}]})
        if kip == "asili":
            wait_for(p, lambda: "Son kayıtlı aşama HDA/AC97" in rapor(imaj), seconds=40)
            assert b"KABUK_HAZIR\n" not in seri.read_bytes()
            gen, _, piksel = screendump(q.f, w / "asama.ppm", q.response)
            etiket = "KEMGU  HDA/AC97"
            genislik = 8 * len(etiket)
            beklenen = [0x182134] * (genislik * 16)
            font = font_yukle()
            for x, harf in enumerate(etiket):
                glif_ciz(beklenen, genislik, 16, font, 8*x, 0, ord(harf), 0xffffff, 0x182134)
            okunan = b"".join(piksel[3*(y*gen+8):3*(y*gen+8+genislik)] for y in range(32, 48))
            fark, _ = karsilastir(okunan, beklenen, genislik)
            assert fark == 0, "Asılı sürücünün GOP aşama etiketi"
            print("DALGA47 RAPOR asılı HDA/AC97: ESP ve GOP etiketi", flush=True)
            return
        c = Console(w, q, p, seri)
        if kip == "panik":
            c.input("kesme sina")
            wait_for(p, lambda: b"PANIK.TXT yazildi" in seri.read_bytes(), seconds=10)
        else:
            c.shutdown()
    ozet = rapor(imaj)
    assert "Açılış sayacı 1 (1 kayıt saklanıyor)" in ozet
    assert "Son kayıtlı aşama MASAUSTU" in ozet
    assert ("Açılış kipi " + ("GUVENLI" if kip == "guvenli" else "NORMAL")) in ozet
    if kip == "kara":
        assert "surucu_kapali=e1000e" in ozet
        assert any("8086:10d3" in s and "açılış ayarında kapalı" in s for s in ozet.splitlines())
    if kip == "panik":
        assert all(k in ozet for k in ("Panik kaydı", "SMP DURUS DENEYI", "  RSP ", "  YIGIN "))
    else:
        assert "Geçerli panik kaydı bulunamadı" in ozet

    dizin = w / "bagli" / "EFI" / "KEMGU"
    dizin.mkdir(parents=True)
    fat = Fat(esp.read())
    if kip == "hda-yanitsiz":
        gunluk = icerik(fat, "efi/kemgu/gunluk.txt")
        assert b"SURUCU ZAMAN ASIMI HDA\n" in gunluk
        assert "başlatılamadı HDA init zaman asimi" in ozet
    for ad in ("gunluk.txt", "panik.txt", "donanim.txt", "ayar.txt"):
        (dizin / ad.upper()).write_bytes(icerik(fat, "efi/kemgu/" + ad))
    assert rapor(w / "bagli") == ozet
    gunluk = dizin / "GUNLUK.TXT"
    with gunluk.open("ab") as f:
        f.write(b"KEMGU 2 0 9\nyarim")
    eksik = rapor(w / "bagli")
    assert "Açılış sayacı 1" in eksik and "eksik veya bozuk kayıt atlandı" in eksik
    print(f"DALGA47 RAPOR {kip}: imaj, dizin ve yarım açılış kaydı", flush=True)


if __name__ == "__main__":
    for senaryo in sys.argv[2:] or ("normal", "guvenli", "kara", "panik"):
        dene(Path(sys.argv[1]).resolve(), senaryo)
