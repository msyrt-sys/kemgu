"""Kılavuz oturumunu ve araçların yardım listesine etkisini iki imajda sına."""
import gorunum139
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import resource
import time

from ag_es import EthernetEs
from dalga12_kahin import boot
from dalga58_pxe import derle
from kilavuz import KILAVUZ, betikler, denetle
from kisa_yardim import kisa_yardim
from gorunum139 import ODAK, PNC_ODAK, baslik
from dalga42_masaustu_kahin import git, dugme_bekle, uygulama_hucre, tus_vur, uygulamayi_kapat
from surec_elf import derle as elf
from surec_imaj import imajlar
from boru_kahin import BoruConsole
import ileti97
from yardim_kayit import imaj_konulari


def yardimi_ac(c, metin):
    c.run("cd /diskler/usb0p2/veri")
    komut = "baslat masaustu oturum"
    konum = len(c.expected)
    c.input(komut)
    uygulama_hucre(c, *gorunum139.hucre(), "> ")
    tus_vur(c, "f1", "alt")
    tus_vur(c, "down")
    tus_vur(c, "ret")
    uygulama_hucre(c, *baslik(2), "Dosyalar", arka=ODAK)
    uygulama_hucre(c, *gorunum139.dosya(), "yardim.txt")
    git(c, 292, 184)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    git(c, 600, 400)
    tus_vur(c, "ret")
    uygulama_hucre(c, *baslik(3), "Düzenle", arka=ODAK)
    tus_vur(c, "end")
    for i, satir in enumerate(metin.decode().splitlines()):
        uygulama_hucre(c, 192, 192+16*i, satir)
    print("USB yardim.txt Dosyalar → Düzenle OK", flush=True)
    tus_vur(c, "f4", "alt")
    tus_vur(c, "f4", "alt")
    # Güç menüsünün ilk satırı. Boyutları ilk karenin PPM başlığından oku.
    from psf_kahin import screendump
    g, h, _ = screendump(c.q.f, c.w / "boy.ppm", c.q.response)
    git(c, g-98, h-12)
    dugme_bekle(c, True)
    dugme_bekle(c, False)
    tus_vur(c, "ret")
    uygulama_hucre(c, *gorunum139.yalin(2, baslik=True), "Sistem Bilgisi", arka=PNC_ODAK)
    tus_vur(c, "f4", "alt")
    uygulamayi_kapat(c, konum, komut)


def kos(w):
    komutlar = denetle()
    masa = w / "masaustu.elf"
    with ThreadPoolExecutor(2) as havuz:
        cekirdek = havuz.submit(derle, w, "kemgu")
        elf("build/kemgu", Path("test/kullanici/masaustu.kem"), masa)
        programlar = ileti97.araclar(w)
        for ad in ("wc", "head", "uniq", "kedi", "tee", "herbiri", "echo"):
            hedef = w / (ad + ".elf")
            elf("build/kemgu", Path("test/kullanici", ad + ".kem"), hedef)
            programlar[hedef.name] = hedef.read_bytes()
        programlar[masa.name] = masa.read_bytes()
        cekirdek.result()
    yardim = kisa_yardim()
    # İlk imajdaki eksik araçlar ve takma adları, ikinci imajda kurulu olabilir.
    yalin = {masa.name: programlar[masa.name]}
    betik = {Path(yol).name: govde.encode() for yol, govde in betikler(KILAVUZ.read_text(encoding="utf-8")).items()}
    usb, nvme, sata = imajlar(w, yalin, dosyalar={"yardim.txt": yardim, **betik})
    es = EthernetEs()
    with es, boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=(
            "-netdev", es.qemu_netdev(), "-device", "e1000,netdev=n0")) as (q, p, s):
        kabuk = BoruConsole(w, q, p, s)

        def adlar(veri):
            gelen = sorted(veri.decode().split())
            beklenen = sorted(imaj_konulari(yalin))
            assert 'masaustu' in beklenen and 'echo' in beklenen
            assert not {'wc', 'head', 'bas', 'ara', 'grep', 'son', 'tail', 'sirala', 'sort'} & set(beklenen)
            if gelen != beklenen:
                raise ValueError(f"Yardım komutları farklı: {gelen}")

        kabuk.run("yardim", adlar)
        for satir in ('yardim wc', 'wc -l /veri/yardim.txt', 'yardim bas', 'bas /veri/yardim.txt'):
            kabuk.run(satir, b'HATA bu imajda yok\n')
        kabuk.run('yanlis93', b'HATA bilinmeyen komut\n')
        kabuk.run('yardim yanlis93', b'HATA yardim konusu bulunamadi\n')
        for komut, cikti in komutlar:
            kabuk.run(komut, cikti.encode())
        yardimi_ac(kabuk, yardim)
        kabuk.shutdown()

    usb, nvme, sata = imajlar(w, programlar, dosyalar={"yardim.txt": yardim, **ileti97.DOSYALAR})
    with boot(w, usb[0], nvme, sata, klavye="ps2", ag_aygitlari=("-nic", "none")) as (q, p, s):
        kabuk = BoruConsole(w, q, p, s)

        def kurulu_adlar(veri):
            beklenen = sorted(imaj_konulari(programlar))
            assert {'grep', 'ara', 'tail', 'son', 'sort', 'sirala'} <= set(beklenen)
            assert {'wc', 'head', 'bas', 'uniq', 'tekil'} <= set(beklenen)
            assert sorted(veri.decode().split()) == beklenen, veri

        kabuk.run("yardim", kurulu_adlar)
        # İkinci imajda kurulu araçların yardımını ve seçeneklerin etkisini aynı
        # oturumda dene. Temiz USB provası bunlar için yalnız eksik araç yanıtını alır.
        from dalga27_yardim import tablo
        yardimlar = dict(tablo())
        ek = sorted(set(imaj_konulari(programlar)) - set(imaj_konulari(yalin)))
        if not {"ara", "grep", "son", "tail", "sort", "sirala"} <= set(ek):
            raise ValueError(ek)
        for ad in ek:
            kabuk.run("yardim " + ad, (yardimlar[ad] + "\n").encode())
        eksik = sorted(yardimlar.keys() - set(imaj_konulari(programlar)))
        print("Ek yardım denetimleri", len(ek), *ek, flush=True)
        print("İki imajda da kurulu olmayan yardım konuları", len(eksik), *eksik)
        for ad in eksik:
            kabuk.run("yardim " + ad, b"HATA bu imajda yok\n")
        ileti97.dene(kabuk)
        # Son konum /veri. Sadece canlı imajın geçici /ram alanına yaz.
        veri = ileti97.DOSYALAR["zveri.txt"]
        for satir, cikti in (
            ("kedi < zveri.txt | wc -l", b"3\n"),
            ("wc -w < zveri.txt", b"3\n"),
            ("wc -c < zveri.txt", f"{len(veri)}\n".encode()),
            ("head -n 1 < zveri.txt", b"10,armut\n"),
            ("bas -n 2 < zveri.txt", b"10,armut\n2,elma\n"),
            ("uniq -cd < zveri.txt", b"      2 2,elma\n"),
            ("tekil -d < zveri.txt", b"2,elma\n"),
            ("tee /ram/a < zson.txt", b"ilk\nson\n"),
            ("tee -a /ram/a < zveri.txt", veri),
            ("kedi < /ram/a", b"ilk\nson\n"+veri),
            ("herbiri -n 2 echo < zson.txt", b"ilk son\n"),
        ):
            kabuk.run(satir, cikti)
            kabuk.run("echo $?", b"0\n")
        kabuk.shutdown()
    print(f"QEMU kılavuz: {len(komutlar)} komut ve çıktı eşit")


if __name__ == "__main__":
    bas = time.monotonic()
    with TemporaryDirectory(dir="build", prefix="kilavuz-") as td:
        kos(Path(td).resolve())
    sure = time.monotonic() - bas
    c = resource.getrusage(resource.RUSAGE_CHILDREN)
    print(f"Kılavuz süresi {sure:.1f} sn, işlemci {c.ru_utime + c.ru_stime:.1f} sn")
    # Dolu konakta duvar saati başkasının yükünü ölçer; sınır ikisinin küçüğüne uygulanır.
    if min(sure, c.ru_utime + c.ru_stime) > 180:
        raise SystemExit("Kılavuz süresi üç dakikayı aştı")
