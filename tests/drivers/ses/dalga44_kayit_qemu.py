"""HDA giriş DMA'sını ALSA dosya kaynağı ve FAT WAV ile ölç."""

import argparse
from io import BytesIO
import os
from pathlib import Path
import random
import struct
import sys
from unittest.mock import patch
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "uart"))
from dalga36_pty_qemu import qemu_pty, uefi_komutu
from dalga12_fat import Fat
from dalga44_hda_qemu import hda_bar, mmio, cevaplar
from seri_kosucu import SeriKosucu
from surec_imaj import usb_hazirla


def kaynak(kok):
    rng = random.Random(44)
    veri = b"".join(struct.pack("<hh", rng.randrange(-10000, 10000), rng.randrange(-10000, 10000))
                    for _ in range(48000 * 4))
    (kok / "giris.raw").write_bytes(veri)
    ayar = kok / "alsa.conf"
    ayar.write_text(
        "pcm.null { type null }\n"
        'pcm.kayit {\n type file\n slave.pcm "null"\n'
        f' file "{kok}/alsa-atik.raw"\n infile "{kok}/giris.raw"\n format "raw"\n}}\n'
    )
    return ayar, veri


def hizala(ornek, beklenen):
    # QEMU ses kuyruğu başta sessiz olabilir. En çok 4096 konuk çerçevesine izin ver.
    for konuk in range(4097):
        bas = 4 * konuk
        aday = ornek[bas:bas + 64]
        konak = beklenen.find(aday, 0, 48000 + 64)
        if konak >= 0 and konak % 4 == 0:
            assert not any(ornek[:bas]), ("sessiz olmayan başlangıç", konuk)
            assert ornek[bas:] == beklenen[konak:konak + len(ornek) - bas], (konuk, konak // 4)
            return konuk, konak // 4
    raise AssertionError("ALSA stereo dizisi kayıt tamponunda bulunamadı")


def deney(kok, negatif):
    esp, veri = usb_hazirla(kok, {})
    ayar, pcm = kaynak(kok)
    kip = "output" if negatif else "duplex"
    audiodev = "none,id=ses" if negatif else ("alsa,id=ses,in.dev=kayit,out.dev=null,"
                "in.frequency=48000,in.channels=2,in.format=s16")
    komut = uefi_komutu(kok) + [
        "-no-reboot", "-nic", "none", "-device", "qemu-xhci,id=x",
        "-drive", f"file={esp.disk},if=none,id=boot,format=raw",
        "-device", "usb-storage,bus=x.0,drive=boot,bootindex=1",
        "-device", "ich9-intel-hda,id=hda44",
        "-audiodev", audiodev, "-device", f"hda-{kip},bus=hda44.0,audiodev=ses",
    ]
    with patch.dict(os.environ, ALSA_CONFIG_PATH=str(ayar)), qemu_pty(kok, komut) as (p, q, hedef):
        with (kok / "kayit.jsonl").open("w", encoding="utf-8") as log, SeriKosucu(hedef, log) as seri:
            q.call("cont")
            seri.bekle()
            assert b"100..2000 ms" in seri.komut("ses kaydet /diskler/usb0p2/kayit.wav 99")
            sonuc = seri.komut("ses kaydet /diskler/usb0p2/kayit.wav 200")
            if negatif:
                assert "HDA giriş yolu yok".encode() in sonuc, sonuc
            else:
                assert "HDA kayıt PCM çerçeve 9600".encode() in sonuc, sonuc
                bar = hda_bar(q)
                assert mmio(q, bar + 128 + 18, "h") == 0x11
                assert mmio(q, bar + 128 + 12, "h") == 1
                assert mmio(q, bar + 128 + 8, "w") > 9600 * 4
                assert not mmio(q, bar + 128, "b") & 2
                # QEMU hda-duplex için ADC ve pin numaralarını fiillerden çıkar.
                fiil = cevaplar(q, bar, kok)
                adc, = [n for c, n, v in fiil if c == 0 and v == 0x70610]
                pin, = [n for c, n, v in fiil if c == 0 and v == 0x70720]
                assert fiil[0, adc, 0xf0009] >> 20 & 15 == 1
                assert fiil[0, pin, 0xf0009] >> 20 & 15 == 4
                assert fiil[0, pin, 0xf000c] & 32
                assert fiil[0, adc, 0xf0200] & 127 == pin
                assert (0, adc, 0x20011) in fiil and (0, pin, 0xf1c00) in fiil
                print(f"HDA giriş ADC {adc} pin {pin}, yapılandırma {fiil[0, pin, 0xf1c00] >> 20 & 15}")
        q.call("quit")
        assert p.wait(timeout=5) == 0
    fat = Fat(veri.read())
    if negatif:
        assert "kayit.wav" not in fat.directory(fat.root)
        print("DALGA44 HDA kayıt: ADC'siz codec zarif düştü")
        return
    with wave.open(BytesIO(fat.get("/kayit.wav")), "rb") as wav:
        assert (wav.getframerate(), wav.getsampwidth(), wav.getnchannels(), wav.getnframes()) == (48000, 2, 2, 9600)
        konuk, konak = hizala(wav.readframes(9600), pcm)
    fat.verify_info()
    print(f"DALGA44 HDA kayıt: {9600 - konuk} kare birebir, konuk/konak hizası {konuk}/{konak}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kok", type=Path)
    ap.add_argument("kip", choices=("kayit", "adc-yok"))
    a = ap.parse_args()
    deney(a.kok.resolve(), a.kip == "adc-yok")
