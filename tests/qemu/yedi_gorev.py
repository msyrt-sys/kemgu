"""İlk oturumu kılavuzdan okuyup gerçek PS/2, GOP, ağ ve FAT ile sına."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import tempfile
import time


def adimlar(metin):
    bolum = metin.split("### Yedi adımda ilk oturum\n", 1)[1].split("\n##", 1)[0]
    adim = re.findall(r"^(\d)\. (.*)", bolum, re.M)
    if [s for s, _ in adim] != list("1234567"):
        raise ValueError("Yedi adım sırası değişti")
    satirlar = [re.findall(r"`([^`]+)`", satir) for _, satir in adim]
    if list(map(len, satirlar)) != [1, 7, 5, 3, 8, 1, 1]:
        raise ValueError("Yedi adımda eksik veya fazla girdi var")
    return satirlar


def yanit(desen):
    def dogrula(veri):
        if not re.fullmatch(desen, veri):
            raise ValueError((desen, veri))
    return dogrula


def kos(w):
    from acilis_kaydi import icerik
    from ag_http_ham_es import ham_depo
    from bekle import bekle
    from duzenle_kahin import du_ekran
    from boru_kahin import BoruConsole
    from dalga12_fat import Fat
    from dalga12_kahin import boot
    from dalga42_masaustu_kahin import dose_kos
    from dalga58_pxe import derle
    from log_kahin import beklenen
    from surec_elf import derle as elf, denetle
    from surec_imaj import imajlar

    metin = Path("belgeler/KEMGU_OS_Kullanici_Kilavuzu.md").read_text(encoding="utf-8")
    (hazir,), dosya, pencere, ag, program, (kayit,), (kapat,) = adimlar(metin)
    if hazir != "KABUK_HAZIR" or kapat != "kapat" or pencere != [
            "baslat masaustu terminal 2", "Sol", "Super+Sol", "Super+Sağ", "Esc"]:
        raise ValueError("Açılış, döşeme veya kapatma adımları değişti")
    araclar = {}
    with ThreadPoolExecutor(2) as havuz:
        cekirdek = havuz.submit(derle, w, "kemgu")
        for ad in ("masaustu", "echo", "duzenle", "indir", "kemgu", "ir"):
            hedef = w / (ad + ".elf")
            kaynak = "parcalar/ir_elf" if ad == "ir" else ad
            elf("build/kemgu", Path("test/kullanici", kaynak + ".kem"), hedef)
            araclar[hedef.name] = hedef.read_bytes()
        cekirdek.result()

    usb, nvme, sata = imajlar(w, araclar, ek_dizinler={"veri": {}})
    sayfa = b"Merhaba KEMGU\n"
    for ad in ("paketler.txt", "hesapla.elf", "veri.bin"):
        (w / ad).write_bytes(sayfa if ad == "veri.bin" else b"")
    mac = "52:54:00:17:00:16"
    with ham_depo(w, bytes.fromhex(mac.replace(":", ""))) as (hat, istek):
        ag_aygitlari = ("-netdev", hat.qemu_netdev(), "-device", "e1000,netdev=n0,mac=" + mac)
        with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=ag_aygitlari) as (q, p, s):
            c = BoruConsole(w, q, p, s)
            if not c.output().endswith(hazir.encode() + b"\n"):
                raise ValueError("İstem gelmedi")
            dizin, yaz, oku, cakisma, korunan, degistir, tekrar = dosya
            c.run(dizin)
            c.run(yaz)
            c.run(oku, b"ilk\n")
            c.run(cakisma, b"HATA var\n")
            c.run(korunan, b"ilk\n")
            c.run(degistir)
            c.run(tekrar, b"son\n")
            dose_kos(c)
            ayarla, indir, goster = ag
            c.run(ayarla, b"AG AYAR OK\n")
            c.run(indir, yanit(rb"indir tamam " + str(len(sayfa)).encode() +
                               rb"\n\[indir\.elf pid=\d+ cikis=0\]\n"))
            c.run(goster, sayfa)
            ac, kaynak, enter, kaydet, cik, dogrula, cevir, calistir = program
            if (enter, kaydet, cik) != ("Enter", "Ctrl+S", "Ctrl+Q"):
                raise ValueError("Düzenleyici kısayolları değişti")
            c.input(ac)
            du_ekran(c, "/ev/veri/ilk.kem", [], 0, 0)
            c.input(kaynak)
            c.vurus("s", "ctrl")
            c.vurus("q", "ctrl")
            c.expected = bekle("Düzenleyici çıkışı", c.output, lambda b: re.fullmatch(
                rb"\[duzenle\.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n", b[len(c.expected):]),
                sure=15, surec=p)
            c.run(dogrula, "işlev main() -> tam32 { ver 42; }\n".encode())
            c.run(cevir, yanit(rb"ELF bayt, heap, tik\n(\d+\n){3}ilk\.elf\n"
                               rb"\[kemgu\.elf pid=\d+ cikis=0\]\n"))
            c.run(calistir, yanit(rb"\[ilk\.elf pid=\d+ cikis=42\]\n"))
            gunluk, _ = beklenen(s.read_bytes())
            c.run(kayit)
            c.shutdown()
    fat = Fat(usb[1].read())
    if istek != ["/veri.bin"] or icerik(fat, "veri/not.txt") != b"son\n" or icerik(fat, "veri/log.txt") != gunluk:
        raise ValueError("HTTP isteği, not veya günlük uyuşmadı")
    hedef = w / "ilk.elf"
    hedef.write_bytes(icerik(fat, "veri/ilk.elf"))
    denetle(hedef)


def main():
    bas = time.monotonic()
    with tempfile.TemporaryDirectory(dir="build", prefix="yedi-") as td:
        kos(Path(td).resolve())
    print(f"İlk oturum 7/7, {time.monotonic()-bas:.1f} sn")


if __name__ == "__main__":
    main()
