"""Dört HDA DMA yuvasından uzun stereo veriyi bağımsız WAV kâhiniyle ölç."""

import argparse
from io import BytesIO
import math
from pathlib import Path
import struct
import wave

from dalga44_hda_qemu import mmio, qemu_pty, uefi_komutu, SeriKosucu, usb_hazirla


HIZ = 48000
CERCEVE = 24000


def beklenen_pcm():
    # Farklı kanallar ve yavaş genlik değişimi tekrar eden DMA yuvasını görünür kılar.
    return [
        (
            round((4000 + 5000 * i / CERCEVE) * math.sin(2 * math.pi * 563 * i / HIZ)),
            round((8000 - 4000 * i / CERCEVE) * math.sin(2 * math.pi * 911 * i / HIZ)),
        )
        for i in range(CERCEVE)
    ]


def wav(ortam, ornekler):
    with wave.open(ortam, "wb") as dosya:
        dosya.setparams((2, 2, HIZ, 0, "NONE", "not compressed"))
        dosya.writeframes(b"".join(struct.pack("<hh", *x) for x in ornekler))


def karsilastir(kayit, beklenen):
    with wave.open(str(kayit), "rb") as dosya:
        assert (dosya.getframerate(), dosya.getsampwidth(), dosya.getnchannels()) == (HIZ, 2, 2)
        bulunan = list(struct.iter_unpack("<hh", dosya.readframes(dosya.getnframes())))
    ilk = next((i for i, ornek in enumerate(bulunan) if max(map(abs, ornek)) > 16), -1)
    assert ilk >= 0, "QEMU yakalamasında PCM yok"
    # Başlangıçta QEMU tampon gecikmesini hizala. Ardından tek sabit kayma ile
    # bütün örnekleri, sıfıra dönene kadarki iki ayrı stereo kanalda karşılaştır.
    sabit = 32
    kesit = min(128, len(bulunan) - ilk - sabit)
    assert kesit == 128, "QEMU yakalaması kısa"

    def mesafe(kayma):
        return sum(
            (bulunan[ilk + sabit + i][k] - beklenen[sabit + i + kayma][k]) ** 2
            for i in range(kesit) for k in range(2)
        )

    kayma = min(range(-sabit, 1025), key=mesafe)
    bas = ilk - kayma
    assert bas >= -1024 and len(bulunan) >= bas + CERCEVE, (ilk, kayma, len(bulunan))
    hatalar = [
        bulunan[bas + i][k] - beklenen[i][k]
        for i in range(max(32, -bas), CERCEVE) for k in range(2)
    ]
    tepe = max(map(abs, hatalar))
    rms = math.sqrt(sum(v * v for v in hatalar) / len(hatalar))
    assert rms <= 32 and tepe <= 128, (bas, kayma, rms, tepe)
    print(f"HDA WAV: {len(hatalar) // 2} stereo çerçeve, hizalama {bas}, RMS {rms:.2f}, tepe fark {tepe}")
    return bulunan[max(0, bas + 32):bas + CERCEVE]


def deney(kok, kip):
    ornekler = beklenen_pcm()
    kaynak = BytesIO()
    wav(kaynak, ornekler)
    esp, _ = usb_hazirla(kok, {}, dosyalar={"stereo.wav": kaynak.getvalue(), "bozuk.wav": b"RIFF"})
    kayit = kok / "hda.wav"
    kayit.unlink(missing_ok=True)
    komut = uefi_komutu(kok) + [
        "-no-reboot", "-nic", "none", "-device", "qemu-xhci,id=x",
        "-drive", f"file={esp.disk},if=none,id=boot,format=raw",
        "-device", "usb-storage,bus=x.0,drive=boot,bootindex=1",
        "-audiodev", f"wav,id=ses,path={kayit},out.frequency=48000,out.channels=2,out.format=s16",
        "-device", "ich9-intel-hda,id=hda44,msi=on",
    ]
    if kip == "pcm":
        komut += ["-device", "hda-output,audiodev=ses,use-timer=off"]
    with qemu_pty(kok, komut) as (surec, qmp, hedef):
        with (kok / f"hda-{kip}.jsonl").open("w", encoding="utf-8") as gunluk, SeriKosucu(hedef, gunluk) as seri:
            qmp.call("cont")
            seri.bekle()
            dosya = "/diskler/usb0p2/veri/"
            bozuk = seri.komut(f"cal {dosya}bozuk.wav")
            assert b"\nHATA " in bozuk, bozuk[-800:]
            sonuc = seri.komut(f"cal {dosya}stereo.wav", sure=18)
            if kip == "pcm":
                assert f"\nCAL PCM cerceve {CERCEVE}\n".encode() in sonuc, sonuc[-800:]
                pci = [d for b in qmp.call("query-pci") for d in b["devices"] if d.get("qdev_id") == "hda44"]
                bar = next(r["address"] for r in pci[0]["regions"] if r["bar"] == 0)
                sd = bar + 0x80 + ((mmio(qmp, bar, "h") >> 8) & 15) * 0x20
                assert not mmio(qmp, sd, "b") & 2
                assert mmio(qmp, sd + 8, "w") == 4 * 8192
                assert mmio(qmp, sd + 0x12, "h") == 0x11
            else:
                assert b"\nHATA HDA PCM cikisi yok\n" in sonuc, sonuc[-800:]
            assert b"\n44-yasiyor\n" in seri.komut("echo 44-yasiyor")
        qmp.call("quit")
        assert surec.wait(timeout=10) == 0
    if kip == "pcm":
        karsilastir(kayit, ornekler)
    else:
        print("HDA PCM negatif: codec yok, bozuk WAV reddedildi ve kabuk çalışıyor", flush=True)


if __name__ == "__main__":
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument("kok", type=Path)
    secenek.add_argument("kip", choices=("pcm", "codec-yok"))
    a = secenek.parse_args()
    deney(a.kok.resolve(), a.kip)
