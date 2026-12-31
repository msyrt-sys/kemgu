"""UEFI ayırıcısını, çekirdek heap yüksek su izini ve program sürelerini ölçer."""

import csv
from functools import partial
import os
import re
import struct
import time

from bekle import dosya_bildirimi
from dalga12_fat import Fat
from dalga12_kahin import fsck, wait_for
from duzenle_kahin import du_ekran, tamam, tus, yaz

SUREC_CERCEVESI = 3594
EDITOR_HEAP_ESIGI = 24 * 1024**2


def kaydet(c, senaryo, acilis, satirlar):
    dosya = c.w / f"kaynak-{senaryo}-{acilis:02}.csv"
    with dosya.open("w", encoding="utf-8", newline="") as f:
        tablo = csv.writer(f)
        tablo.writerow(("döngü", "durum", "boş_çerçeve", "çekirdek_heap_bayt",
                        "geçen_ms", "konuk_tik"))
        tablo.writerows(satirlar)
    print(f"KAYNAK {senaryo} {acilis} {dosya} ölçüm={len(satirlar)}", flush=True)


def cocuk(c, acilis):
    # 201 ayrı kayıt açmadan ilk okumadan önce izle. Uyanınca mutlaka
    # özgün satır koşulunu sına. Bildirim yoksa eski yoklama sürer.
    with dosya_bildirimi(c.ser) as bildirim:
        cocuk_olc(c, acilis, partial(wait_for, c.p, bildirim=bildirim))


def cocuk_taban(c, pid):
    # KXS kayıtlarında durum, PID ve CR3 sırasıyla 160, 168 ve 192. baytta.
    ham = c.mem(c.symbols["kdl_dilim_tablo"], 8 * 272)
    taban, = (r[24] for r in struct.iter_unpack("<34Q", ham) if r[20] and r[21] == pid)
    assert taban and taban % 4096 == 0, (pid, taban)
    return taban


def hazir_blok(c, ana, cer, taban):
    # Toplanan çocuk tek sıcak blok olarak bit eşleminde kalır. Sadece
    # canlıyken okunan CR3 ile aynı adres ve boyu hesaba geri kat.
    adres = c.sayi("uefi_hazir_taban")
    adet, = struct.unpack("<I", c.mem(c.symbols["uefi_hazir_adet"], 4))
    assert (adres, adet) == (taban, SUREC_CERCEVESI), (adres, adet, taban)
    assert cer + adet == ana, (cer, adet, ana)


def cocuk_olc(c, acilis, seri_bekle):
    cmd = "calistir /diskler/usb0p2/bin/kaynakden.elf"
    bos = c.bos_cerceve()
    sonuc = [(0, "kabuk", bos, c.heap(), 0, 0)]
    c.input(cmd)
    c.akis += "> " + cmd + "\nOLC_HAZIR\n"
    c.expected += b"OLC_HAZIR\n"
    seri_bekle(lambda: c.output() == c.expected)

    ana = c.bos_cerceve()
    assert bos - ana == SUREC_CERCEVESI
    if acilis == 1:
        heap = c.heap()
        c.bosta_gozle()
        assert (ana, heap) == (c.bos_cerceve(), c.heap())

    def basladi():
        return re.match(rb"BAS (\d+)\n", c.output()[len(c.expected):])

    taban = None
    for i in range(1, 101):
        bas = time.monotonic_ns()
        c.key("spc", True)
        kayit = seri_bekle(basladi, 5)
        sure_ms = (time.monotonic_ns() - bas) / 1e6
        # Çocuk tuş beklediği sürece çerçeveleri canlı ölçülebilir.
        cer = c.bos_cerceve()
        assert ana - cer == SUREC_CERCEVESI, (i, ana, cer)
        assert c.sayi("uefi_hazir_taban") == 0
        fizik = cocuk_taban(c, i + 2)
        if taban is None:
            taban = fizik
        assert fizik == taban, (i, fizik, taban)
        sonuc.append((i, "başladı", cer, c.heap(), round(sure_ms, 3), int(kayit[1])))

        c.key("spc", False)
        tus(c, "a")
        c.expected += kayit[0] + b"SON\n"
        c.akis += kayit[0].decode() + "SON\n"
        seri_bekle(lambda: c.output().startswith(c.expected))
        if i < 100:
            cer = c.bos_cerceve()
            hazir_blok(c, ana, cer, taban)
            sure_ms = (time.monotonic_ns() - bas) / 1e6
            sonuc.append((i, "toplandı", cer, c.heap(), round(sure_ms, 3), ""))

    tamam(c, "kaynakden", 2)
    assert c.sayi("uefi_hazir_taban") == 0
    assert c.bos_cerceve() == bos
    sonuc.append((100, "kabuk", bos, c.heap(), 0, ""))
    kaydet(c, "çocuk", acilis, sonuc)


def editor(c, part, acilis):
    yol = "/diskler/usb0p2/notlar/olcum.txt"
    c.run("bagla --yazilabilir usb0p2")
    bos = c.bos_cerceve()
    sonuc = [(0, "kabuk", bos, c.heap(), 0, "")]
    sinir = int(os.environ.get("SUREC_EDITOR_DONGU", "5"))
    assert 1 <= sinir <= 50

    for i in range(1, sinir + 1):
        cmd = "calistir /diskler/usb0p2/bin/duzenle.elf " + yol
        yaz(c, cmd)
        bas = time.monotonic_ns()
        tus(c, "ret")
        c.akis += "> " + cmd + "\n"
        # Zaman damgası eşleşen GOP görüntüsünün alındığı andır.
        yakalandi = du_ekran(c, yol, ["a" * (i - 1)], 0, 0)
        cer = c.bos_cerceve()
        assert bos - cer == SUREC_CERCEVESI
        sonuc.append((i, "açıldı", cer, c.heap(), round((yakalandi - bas) / 1e6, 3), ""))

        yaz(c, "a")
        tus(c, "s", ctrl=True)
        du_ekran(c, yol, ["a" * i], 0, 1, False, "  Kaydedildi")
        tus(c, "q", ctrl=True)
        tamam(c, "duzenle", i + 1)
        assert c.bos_cerceve() == bos
        assert Fat(part.read()).get("/NOTLAR/olcum.txt") == b"a" * i
        heap = c.heap()
        sure_ms = (time.monotonic_ns() - bas) / 1e6
        sonuc.append((i, "kaydedilip kapandı", bos, heap, round(sure_ms, 3), ""))
        if heap > EDITOR_HEAP_ESIGI and i < sinir:
            assert sinir > 5, f"Beş çevrimlik temel ölçümde heap tükendi: {i}/{sinir}"
            print(f"E4k {i}/{sinir} sürekli döngüde heap={heap}", flush=True)
            break

    fsck(c.w, part, "kaynak-editor")
    kaydet(c, "düzenleyici", acilis, sonuc)
