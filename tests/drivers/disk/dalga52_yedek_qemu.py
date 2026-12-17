"""Seçili ve artımlı USB yedeklerini FAT ve zipfile ile denetle."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA, gpt
from dalga12_kahin import boot, wait_for
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, imaj, komut, veri_yukle
from dalga41_yedek_qemu import KAPALI_AG, fat_oku, kur
from dalga43_surec import CEKIRDEK, cekirdek_derle
from surec_imaj import dosyali_fat, usb_hazirla

BAGLA = "bagla --yazilabilir usb0p1"
USB = "/diskler/usb0p1"
KOK = "/ev/belge"
TAM_YEDEK = "yedekle /diskler/usb0p1/tam.zip /ev/belge"
ARTIM_YEDEK = "yedekle --artimli /diskler/usb0p1/tam.zip /diskler/usb0p1/artim.zip /ev/belge"
ARTIM_GERI = "geri_yukle --degistir /diskler/usb0p1/artim.zip /ev/belge/bir.txt"
SIKISTIR = "yedekle --deflate /diskler/usb0p1/sikismis.zip /ev/oran"
ARTIM_SIKISTIR = "yedekle --deflate --artimli /diskler/usb0p1/tam.zip /diskler/usb0p1/artim-s.zip /ev/belge"
YOL = "ev/BELGE/bir.txt"
SABIT_YOL = "ev/BELGE/iki.txt"
ESKI = b"degisiklik-eski"
YENI = b"degisiklik-yeni"
SABIT = "aynı içerik".encode()
TEKRAR = "tekrar eden veri\n".encode() * 320
TEKRAR_YOL = "ev/ORAN/tekrar.txt"


def basar(c, satir, sonuc=None):
    cikti = komut(c, satir)
    assert b"HATA " not in cikti, (satir, cikti)
    if sonuc:
        assert sonuc in cikti, (satir, cikti)
    return cikti


def zip_ac(part, ad):
    return ZipFile(BytesIO(fat_oku(part, (ad,))))


def sikisma_raporu(part, ad, cikti, uye, beklenen):
    desen = rb"YEDEK GIRDI_BAYT (\d+)\nYEDEK ZIP_BAYT (\d+)\nYEDEK ZIP_YUZDE (\d+)\nYEDEK SURE_US (\d+)\n"
    rapor = re.search(desen, cikti)
    assert rapor, cikti
    ham, boy, oran, sure = map(int, rapor.groups())
    zip_baytlari = fat_oku(part, (ad,))
    with ZipFile(BytesIO(zip_baytlari)) as arsiv:
        assert arsiv.testzip() is None and arsiv.read(uye) == beklenen
        assert arsiv.getinfo(uye).compress_type == ZIP_DEFLATED
        assert ham == sum(g.file_size for g in arsiv.infolist())
    assert boy == len(zip_baytlari) and oran == boy * 100 // ham and sure > 0, rapor.groups()
    print(f"DALGA52 DEFLATE {ad} girdi={ham} ZIP={boy} oran=%{oran} süre={sure} µs", flush=True)
    return oran


def zip_bilgi(zip_dosya):
    ilk, *satirlar = zip_dosya.read("yedek-bilgi.tsv").decode("utf-8").splitlines()
    assert ilk == "KEMGU YEDEK 1"
    sonuc = {}
    for satir in satirlar:
        ad, tarih, saat, boy, ozet = satir.split("\t")
        assert ad not in sonuc
        sonuc[ad] = (int(tarih), int(saat), int(boy), ozet)
    return sonuc


def guncelle_baytlar(veri):
    """FAT girdisine dokunmadan ayırt edilecek aynı boyda içerik yaz."""
    fat = Fat(veri.read())
    ust = fat.directory(fat.root)["BELGE"][0]
    ad = next(s for s in fat.directory(ust) if s.casefold() == "bir.txt")
    kume, boy, dizin = fat.directory(ust)[ad]
    yol = f"BELGE/{ad}"
    assert not dizin and boy == len(ESKI) == len(YENI) and fat.get(yol) == ESKI
    once = fat.timestamp(yol)
    konum = (veri.start + fat.first + (kume - 2) * fat.spc) * 512
    with veri.disk.open("r+b") as f:
        f.seek(konum)
        f.write(YENI)
    fat = Fat(veri.read())
    assert fat.timestamp(yol) == once and fat.get(yol) == YENI
    return once[-1], once[-2]


def kos(w, derleyici, kaynak):
    cekirdek_derle(w, derleyici, kaynak)
    kurulum, _ = usb_hazirla(w, {})
    nvme = imaj(w, "hedef.img", HEDEF_SEKTOR)
    sata = imaj(w, "kucuk.img", 32 * 2048)
    veri = kur(w, kurulum, nvme, sata)
    veri_yukle(w, veri, {"belge": {"bir.txt": ESKI, "iki.txt": SABIT},
                        "oran": {"tekrar.txt": TEKRAR},
                        "diger": {"gizli.txt": b"secim disinda"}, "ayarlar": {}})
    bos = w / "aktarim.fat"
    dosyali_fat(bos, {"": {"bozuk.zip": bytes(40)}})
    aktarim, = gpt(w / "aktarim.img", [(bos, 0, DATA)])
    with boot(w, nvme, aktarim, sata, acilis="nvme", **KAPALI_AG) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        basar(c, BAGLA)
        basar(c, TAM_YEDEK, b"YEDEK TAMAM")
        sikisma = basar(c, SIKISTIR, b"YEDEK TAMAM")
        red = komut(c, SIKISTIR)
        assert b"HATA " in red and b"YEDEK ZIP_BAYT" not in red, red
        basar(c, "sil /ev/oran/tekrar.txt")
        basar(c, f"geri_yukle {USB}/sikismis.zip /ev/oran/tekrar.txt", b"GERI YUKLE TAMAM")
        liste = basar(c, f"yedek_liste {USB}/tam.zip")
        assert YOL.encode() in liste and b"gizli.txt" not in liste, liste
        bozuk = komut(c, f"yedek_liste {USB}/bozuk.zip")
        assert b"HATA" in bozuk and b"TAMAM" not in bozuk
        c.expected = c.output()
        c.shutdown()
    assert sikisma_raporu(aktarim, "sikismis.zip", sikisma, TEKRAR_YOL, TEKRAR) < 100
    assert fat_oku(veri, ("oran", "tekrar.txt")) == TEKRAR
    with zip_ac(aktarim, "tam.zip") as dosya:
        assert dosya.testzip() is None
        assert set(dosya.namelist()) == {"ev/", "ayarlar/", "ev/BELGE/", YOL, SABIT_YOL, "yedek-bilgi.tsv"}
        assert dosya.read(YOL) == ESKI and dosya.read(SABIT_YOL) == SABIT
        bilgi = zip_bilgi(dosya)
    tarih, saat = guncelle_baytlar(veri)
    assert bilgi[YOL] == (tarih, saat, len(ESKI), sha256(ESKI).hexdigest())
    with boot(w, nvme, aktarim, sata, acilis="nvme", **KAPALI_AG) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        basar(c, BAGLA)
        basar(c, ARTIM_YEDEK, b"YEDEK TAMAM")
        artim_sikisma = basar(c, ARTIM_SIKISTIR, b"YEDEK TAMAM")
        assert b"HATA" in komut(c, f"geri_yukle {USB}/tam.zip {KOK}/yok.txt")
        basar(c, f"sil {KOK}/bir.txt")
        basar(c, f"sil {KOK}/iki.txt")
        basar(c, f"geri_yukle {USB}/tam.zip {KOK}/bir.txt", b"GERI YUKLE TAMAM")
        assert b"HATA" in komut(c, f"cat {KOK}/iki.txt")
        basar(c, ARTIM_GERI, b"GERI YUKLE TAMAM")
        c.expected = c.output()
        c.shutdown()
    with zip_ac(aktarim, "artim.zip") as dosya:
        assert dosya.testzip() is None and dosya.read(YOL) == YENI
        assert SABIT_YOL not in dosya.namelist()
        assert zip_bilgi(dosya)[YOL] == (tarih, saat, len(YENI), sha256(YENI).hexdigest())
    sikisma_raporu(aktarim, "artim-s.zip", artim_sikisma, YOL, YENI)
    with zip_ac(aktarim, "artim-s.zip") as dosya:
        assert SABIT_YOL not in dosya.namelist()
    assert fat_oku(veri, ("belge", "bir.txt")) == YENI
    print(f"DALGA52 YEDEK OK {derleyici}, artım + CRC + seçili geri yükleme", flush=True)
    return nvme, aktarim, sata


def kesinti(w, derleyici, aygitlar):
    metin = CEKIRDEK.read_text(encoding="utf-8")
    nokta = ("        eğer yazildi {\n"
             "            eşleş kd_tani_flush(a,tani) { hata(e) => { ver hata(e); } tamam(v) => { } }")
    assert metin.count(nokta) == 1
    metin = metin.replace(nokta, nokta + """
                güvensiz {
                    eğer dalga52_kes ve asama==0 {
                        bm_yaz("D52 YEDEK KES");
                        satıriçi_asm { mimari: x86_64 şablon: r#"cli
1: hlt
jmp 1b"# }
                    }
                }""")
    nokta = "eşleş kd_mutasyon(d,y,FatYazIslem::Yaz(b)) {"
    bas = metin.index("işlev kd_yedek_yaz(")
    i = metin.index(nokta, bas)
    metin = metin[:i] + "güvensiz { dalga52_kes=doğru; }\n        " + metin[i:]
    deney = w / "kes"
    deney.mkdir()
    kaynak = deney / CEKIRDEK.name
    kaynak.write_text(metin + "\nküresel değişken dalga52_kes: mantıksal = yanlış;\n", encoding="utf-8")
    cekirdek_derle(deney, derleyici, kaynak)
    usb, _ = usb_hazirla(deney, {})
    nvme, aktarim, sata = aygitlar
    # Kurulu disk normal çekirdeği taşır; kesinti kancasını USB'den açıp
    # kurulu aygıta test çekirdeğini yalnız imaj üzerinde baştan yüklüyoruz.
    kes_disk = imaj(deney, "kes.img", HEDEF_SEKTOR)
    kes_veri = kur(deney, usb, kes_disk, sata)
    veri_yukle(deney, kes_veri, {"belge": {"bir.txt": bytes(2048)}, "ayarlar": {}})
    with boot(deney, kes_disk, aktarim, sata, acilis="nvme", **KAPALI_AG) as (q, p, ser):
        c = acilis_konsolu(deney, q, p, ser)
        basar(c, BAGLA)
        once = ser.stat().st_size
        c.input(f"yedekle {USB}/kes.zip {KOK}")
        wait_for(p, lambda: b"D52 YEDEK KES" in ser.read_bytes()[once:], seconds=30)
        q.call("quit")
        assert p.wait(timeout=10) == 0
    ham = Fat(aktarim.read())
    assert all(ad.casefold() != "kes.zip" for ad in ham.directory(ham.root))
    with boot(w, nvme, aktarim, sata, acilis="nvme", **KAPALI_AG) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        assert b"HATA " in komut(c, f"yedek_liste {USB}/kes.zip")
    print(f"DALGA52 YEDEK KESINTI OK {derleyici}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("derleyici")
    p.add_argument("--kaynak", type=Path, default=CEKIRDEK)
    p.add_argument("--kesinti", action="store_true")
    a = p.parse_args()
    with calisma_dizini(prefix="d52y-") as tmp:
        w = Path(tmp)
        aygitlar = kos(w, a.derleyici, a.kaynak)
        if a.kesinti:
            kesinti(w, a.derleyici, aygitlar)
