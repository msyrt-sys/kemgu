"""Dosyalar WAV seçimini, ses göstergesini ve kalıcı ayarı ölç."""

import argparse
from io import BytesIO
import math
import struct
import wave
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "qemu"))
from dalga43_masaustu import ACILIS, KOMUT, HEDEF_SEKTOR, acilis_konsolu, ayar_dosyasi, baslat
from dalga43_masaustu import bolumler, boot, imaj, kapat, piksel_kontrol, tikla, veri_yukle
from dalga41_kur_qemu import komut
from dalga33_pencere_kahin import fare_olayi, git
from dalga42_masaustu_kahin import bildirim_goster, uygulama_hucre, tus_vur
from dalga12_fat import Fat
from dalga44_pcm_qemu import beklenen_pcm, karsilastir, wav
from bekle import bekle
from surec_imaj import usb_hazirla

ARKA = 0x223249
SARI = 0xF2B45D


def dugme(c, ad):
    git(c, 1196, 788)
    fare_olayi(c, "btn", button=ad, down=True)
    fare_olayi(c, "btn", button=ad, down=False)


def gosterge(c, duzey, sessiz=False, bildirim=True):
    beklenen = []
    for i in range(5):
        renk = 0x61748C
        if duzey is None:
            renk = ARKA
        elif sessiz:
            renk = 0xC58483
        elif duzey > i * 20:
            renk = 0x68CE96
        beklenen.append((1190 + i * 2, 791, renk))
    beklenen.append((1194, 795, SARI if bildirim and duzey is not None else ARKA))
    piksel_kontrol(c, beklenen)


def qemu_ses(yol):
    return ("-nic", "none", "-audiodev",
            f"wav,id=ses,path={yol},out.frequency=48000,out.channels=2,out.format=s16",
            "-device", "ich9-intel-hda,msi=on", "-device", "hda-output,audiodev=ses")


def deney(w, elf, ornek):
    usb, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    with boot(w, usb, nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"KUR TAMAM\n" in komut(c, "kur nvme0 --evet")
    *_, veri = bolumler(nvme.disk)
    pcm = beklenen_pcm()
    dalga = BytesIO()
    wav(dalga, pcm)
    veri_yukle(w, veri, {"ayarlar": {"sistem.cfg": b"ekran=1280x800\n"},
                         "": {"masaustu.elf": elf.read_bytes(), "dalga.wav": dalga.getvalue()}})
    kayit = w / "masa-ses.wav"
    acilis = {**ACILIS, "ag_aygitlari": qemu_ses(kayit)}
    with boot(w, nvme, nvme, sata, **acilis) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        gosterge(c, 100)
        tikla(c, 1196, 788)
        gosterge(c, 70)
        dugme(c, "right")
        gosterge(c, 70, sessiz=True)
        dugme(c, "right")
        gosterge(c, 70)
        dugme(c, "middle")
        gosterge(c, 70, bildirim=False)

        tus_vur(c, "f1", "alt")
        tus_vur(c, "down")
        tus_vur(c, "ret")
        uygulama_hucre(c, 88, 76, "Dosyalar", arka=0x326FB2)
        y, _ = uygulama_hucre(c, 168, 116, "dalga.wav", satirlar=7)
        tikla(c, 171, y + 7)
        tus_vur(c, "ret")
        bekle("WAV oynatma bitti", lambda: c.output()[konum:],
              lambda s: b"CAL PCM cerceve 24000\n" in s, surec=p)
        tus_vur(c, "print")
        bildirim_goster(c, "Ekran görüntüsü kaydedildi")
        _, yol = uygulama_hucre(c, 88, 76, "Dosyalar", arka=0x326FB2)
        ornek.write_bytes(yol.read_bytes())
        # Masaüstü programının seri günlüğüne eklenen çalma kaydı kabul edilir.
        tus_vur(c, "esc")
        bekle("Masaüstü çıkışı", c.output,
              lambda s: b"cikis=0]\nKABUK_HAZIR\n" in s[konum:], surec=p)
        c.expected = c.output()
        c.shutdown()
    assert ayar_dosyasi(Fat(veri.read()), "ses") == bytes([1, 70, 2])
    karsilastir(kayit, [tuple(math_ornek * 7 // 10 if math_ornek >= 0 else -((-math_ornek) * 7 // 10)
                               for math_ornek in satir) for satir in pcm])

    with wave.open(str(kayit), "rb") as dosya:
        alinan = list(struct.iter_unpack("<hh", dosya.readframes(dosya.getnframes())))
    bas = next(i for i, (x, y) in enumerate(alinan) if abs(x) > 16 or abs(y) > 16)
    assert max((max(abs(x), abs(y)) for x, y in alinan[bas + len(pcm):]), default=0) <= 16

    for var in (True, False):
        aygit = qemu_ses(w / "masa-yeniden.wav") if var else ("-nic", "none")
        with boot(w, nvme, nvme, sata, **{**ACILIS, "ag_aygitlari": aygit}) as (q, p, ser):
            c = acilis_konsolu(w, q, p, ser)
            konum = len(c.output())
            c.input(KOMUT)
            gosterge(c, 70 if var else None, bildirim=False)
            if var:
                dugme(c, "middle")
                gosterge(c, 70)
                tus_vur(c, "print")
                bildirim_goster(c, "Ekran görüntüsü kaydedildi")
                bekle("Bildirim sesi tüketildi", lambda: c.sayi("ks_ses_is") == 0, surec=p)
            kapat(c, konum)
            c.shutdown()

    with wave.open(str(w / "masa-yeniden.wav"), "rb") as dosya:
        alinan = list(struct.iter_unpack("<hh", dosya.readframes(dosya.getnframes())))
    bas = next(i for i, (x, _) in enumerate(alinan) if abs(x) > 16)
    assert len(alinan) - bas >= 2100
    kesit = alinan[bas + 15:bas + 2115]
    assert all(x == y for x, y in kesit)
    # 800 Hz 48 kHz'de 60 çerçeve. Çalma düzeyi %70, evre ilk sıfır geçişinden gelir.
    hata = min(sum((x - round(4900 * math.sin(2 * math.pi * (i + evre) / 60))) ** 2
                   for i, (x, _) in enumerate(kesit)) for evre in range(60))
    assert math.sqrt(hata / len(kesit)) < 150, hata

    print("MASA SES: QMP görev çubuğu, Dosyalar stereo WAV %70, FAT kalıcılığı ve aygıtsız şekil")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("elf", type=Path)
    ap.add_argument("ornek", type=Path)
    a = ap.parse_args()
    deney(a.kok.resolve(), a.elf.resolve(), a.ornek.resolve())
