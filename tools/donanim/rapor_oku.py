#!/usr/bin/env python3
"""KEMGU açılış tanısını bağlı ESP'den veya bir disk imajından okur."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import struct
import subprocess
import sys


DOSYALAR = {"GUNLUK.TXT": 40 * 1024, "PANIK.TXT": 4096,
            "DONANIM.TXT": 64 * 1024, "AYAR.TXT": 1024, "SERI.CFG": 1}
ESP_TURLERI = {"c12a7328-f81f-11d2-ba4b-00a0c93ec93b", "ef"}
GUNLUK_BASLIK = re.compile(rb"KEMGU ([1-9][0-9]{0,18}) ([0-9]{1,19}) ([1-9][0-9]{0,3})\n")
PCI_AYGIT = re.compile(r"PCI_AYGIT (\S+) ([0-9a-f]{4}:[0-9a-f]{4}) ([0-9a-f]{6}) "
                       r"IRQ/MSI/MSI-X \d+ \d+ \d+ (.+)")
PCI_BAG = re.compile(r"PCI_BAG (\d{1,5}) (.+)")
OTOMATIK_SURUCULER = {2: "NVMe", 8: "HDA", 256: "E1000", 512: "E1000E", 1024: "IGB",
                     2048: "VirtIO-net", 4096: "RTL8139", 8192: "I219"}


class Fat32:
    """Yalnızca EFI/KEMGU altındaki sabit 8.3 adları izle."""

    def __init__(self, imaj, bas, boy):
        self.imaj, self.bas, self.boy = imaj, bas, boy
        bpb = self.oku(0, 512)
        sektor, kume, ayrilan, kopya = struct.unpack_from("<HBHB", bpb, 11)
        toplam, fat_sektor = struct.unpack_from("<II", bpb, 32)
        bayrak = struct.unpack_from("<H", bpb, 40)[0]
        etkin = (bayrak & 15) if bayrak & 128 else 0
        self.kok = struct.unpack_from("<I", bpb, 44)[0]
        veri = ayrilan + kopya * fat_sektor
        if (bpb[510:] != b"\x55\xaa" or sektor not in (512, 1024, 2048, 4096)
                or kume not in (1, 2, 4, 8, 16, 32, 64, 128) or ayrilan == 0
                or etkin >= kopya or fat_sektor == 0 or veri >= toplam or toplam * sektor > boy):
            raise ValueError("FAT32 BPB geçersiz")
        self.fat = (ayrilan + etkin * fat_sektor) * sektor
        self.ilk = veri * sektor
        self.kume_boyu = kume * sektor
        self.kume_siniri = (toplam - veri) // kume + 2
        if self.kume_siniri * 4 > fat_sektor * sektor:
            raise ValueError("FAT32 küme tablosu kısa")

    def oku(self, ofset, boy):
        if not 0 <= ofset <= self.boy - boy:
            raise ValueError("ESP sınırı aşıldı")
        self.imaj.seek(self.bas + ofset)
        veri = self.imaj.read(boy)
        if len(veri) != boy:
            raise ValueError("ESP imajı eksik")
        return veri

    def kumeler(self, no, sinir):
        gorulen = set()
        while no < 0x0FFFFFF8:
            if not 2 <= no < self.kume_siniri or no in gorulen or len(gorulen) >= sinir:
                raise ValueError("FAT32 küme zinciri geçersiz")
            gorulen.add(no)
            yield self.oku(self.ilk + (no - 2) * self.kume_boyu, self.kume_boyu)
            no = struct.unpack("<I", self.oku(self.fat + no * 4, 4))[0] & 0x0FFFFFFF

    def girdi(self, kume, ad, dizin):
        kok, _, uzanti = ad.partition(".")
        kisa = (kok.ljust(8) + uzanti.ljust(3)).encode("ascii")
        for ham in self.kumeler(kume, 4096):
            for i in range(0, len(ham), 32):
                girdi = ham[i:i+32]
                if girdi[0] == 0:
                    raise FileNotFoundError(ad)
                if girdi[:11] == kisa and not girdi[11] & 8 and bool(girdi[11] & 16) == dizin:
                    ust = struct.unpack_from("<H", girdi, 20)[0]
                    alt, boy = struct.unpack_from("<HI", girdi, 26)
                    return (ust & 0xfff) << 16 | alt, boy
        raise FileNotFoundError(ad)

    def dosya(self, ad, sinir):
        efi, _ = self.girdi(self.kok, "EFI", True)
        kemgu, _ = self.girdi(efi, "KEMGU", True)
        kume, boy = self.girdi(kemgu, ad, False)
        if boy > sinir:
            raise ValueError("dosya boyu sınırı aşıldı")
        kalan = boy
        parcalar = []
        if boy:
            for parca in self.kumeler(kume, (boy + self.kume_boyu - 1) // self.kume_boyu):
                parcalar.append(parca[:kalan])
                kalan -= len(parcalar[-1])
                if kalan == 0:
                    break
        if kalan:
            raise ValueError("dosya zinciri kısa")
        return b"".join(parcalar)


def imaj_esp(yol, imaj):
    # sfdisk hem GPT'yi hem MBR'yi salt okunur olarak ve sektör boyuyla ayrıştırır.
    try:
        cikti = subprocess.run(["sfdisk", "--json", "--", str(yol.resolve())],
                               capture_output=True, check=True, timeout=10)
    except FileNotFoundError:
        raise ValueError("disk imajı için sfdisk gerekiyor") from None
    except subprocess.CalledProcessError:
        return Fat32(imaj, 0, yol.stat().st_size)
    tablo = json.loads(cikti.stdout)["partitiontable"]
    # Ham FAT önyükleme imzası sfdisk'e boş bir DOS tablosu olarak da görünebilir.
    if tablo.get("label") == "dos" and not tablo.get("partitions"):
        return Fat32(imaj, 0, yol.stat().st_size)
    esp = [p for p in tablo.get("partitions", []) if p["type"].casefold() in ESP_TURLERI]
    if len(esp) != 1:
        raise ValueError("imajda tam bir EFI sistem bölümü bekleniyor")
    sektor = tablo["sectorsize"]
    return Fat32(imaj, esp[0]["start"] * sektor, esp[0]["size"] * sektor)


def dosyalari_oku(yol, uyarilar):
    def topla(oku):
        sonuc = {}
        for ad, sinir in DOSYALAR.items():
            try:
                sonuc[ad] = oku(ad, sinir)
            except FileNotFoundError:
                continue
            except (OSError, ValueError) as hata:
                uyarilar.append(f"{ad} okunamadı ({hata})")
        return sonuc

    if yol.is_dir():
        dizin = yol / "EFI" / "KEMGU"

        def oku(ad, sinir):
            with (dizin / ad).open("rb") as f:
                veri = f.read(sinir + 1)
            if len(veri) > sinir:
                raise ValueError("dosya boyu sınırı aşıldı")
            return veri

        return topla(oku)
    if not yol.is_file():
        raise ValueError("bağlı ESP dizini veya normal imaj dosyası gerekli")
    with yol.open("rb") as imaj:
        return topla(imaj_esp(yol, imaj).dosya)


def acilislar(ham, uyarilar):
    kayitlar = []
    imlec = 0
    onceki = 0
    while imlec < len(ham):
        baslik = GUNLUK_BASLIK.match(ham, imlec)
        if not baslik:
            break
        no, zaman, boy = map(int, baslik.groups())
        son = baslik.end() + boy
        if no <= onceki or boy > 9216 or son > len(ham):
            break
        kayitlar.append((no, zaman, metin(ham[baslik.end():son])))
        onceki, imlec = no, son
    if imlec != len(ham):
        uyarilar.append("GUNLUK.TXT sonundaki eksik veya bozuk kayıt atlandı")
    return kayitlar


def metin(ham):
    return "".join(c for c in ham.decode("utf-8", errors="replace") if c.isprintable() or c in "\r\n\t")


def pci_kayitlari(rapor):
    aygitlar = {}
    baglar = {}
    for satir in rapor.splitlines():
        if es := PCI_AYGIT.fullmatch(satir):
            adres, kimlik, sinif, ad = es.groups()
            bdf = re.fullmatch(r"0000:([0-9a-f]{2}):([01][0-9a-f])\.([0-7])", adres)
            if bdf:
                bus, aygit, islev = (int(x, 16) for x in bdf.groups())
                aygitlar[bus * 256 + aygit * 8 + islev] = (adres, kimlik, sinif, ad.split(" | ")[-1])
        elif es := PCI_BAG.fullmatch(satir):
            baglar[int(es[1])] = es[2]
    for bdf, aygit in aygitlar.items():
        yield (*aygit, baglar.get(bdf))


# Her özellik bir kez sayılır. Sınıf eşleşmesi model kimliğini değiştirmez.
PROFILLER = {
    "G6 Mini": (
        ("Q470", "0601", ("0687",)),
        ("UHD 630", "03", ("9bc5", "9bc8")),
        ("I219-LM", "0200", ("0d4e", "0d4c", "0d53")),
        ("NVMe", "010802", ()),
    ),
    "M900 Tiny": (
        ("Q170", "0601", ("a146",)),
        ("HD 530", "03", ("1912",)),
        ("I219-LM", "0200", ("156f", "15b7")),
        ("SATA", ("0106", "0104"), ()),
    ),
}


def benzerlik(kayitlar):
    if not kayitlar:
        return
    yield "Bilinen makinelerle PCI benzerliği"
    for model, ozellikler in PROFILLER.items():
        ortak = []
        for ad, sinif, kimlikler in ozellikler:
            if any(tur.startswith(sinif) and (not kimlikler or
                   (kim.startswith("8086:") and kim[5:] in kimlikler))
                   for _, kim, tur, _, _ in kayitlar):
                ortak.append(ad)
        yield f"  {model} {len(ortak)}/{len(ozellikler)} — {', '.join(ortak) or 'eşleşme yok'}"


def pci_ozeti(kayitlar):
    yield from benzerlik(kayitlar)
    sayilar = []
    for sinif, ad in (("010802", "NVMe"), ("0c0330", "xHCI"), ("040300", "HDA"), ("0200", "Ethernet")):
        adet = sum(k[2].startswith(sinif) for k in kayitlar)
        if adet:
            sayilar.append(f"{ad} {adet}")
    if sayilar:
        yield "PCI denetleyicileri " + ", ".join(sayilar)
    eksik = [f"  {adres} {kimlik} {ad} — {durum or 'bağlanma kaydı eksik'}"
             for adres, kimlik, _, ad, durum in kayitlar if durum != "bağlı"]
    if eksik:
        yield "Bağlanmamış PCI aygıtları"
        yield from eksik
    else:
        yield "Bağlanmamış PCI aygıtı kaydı bulunamadı"


def ozet(dosyalar, uyarilar):
    kayitlar = acilislar(dosyalar.get("GUNLUK.TXT", b""), uyarilar)
    satirlar = []
    if kayitlar:
        no, zaman, gunluk = kayitlar[-1]
        satirlar.append(f"Açılış sayacı {no} ({len(kayitlar)} kayıt saklanıyor)")
        try:
            satirlar.append(f"Son açılış {datetime.fromtimestamp(zaman, timezone.utc):%Y-%m-%d %H:%M:%S UTC}")
        except (OSError, OverflowError, ValueError):
            uyarilar.append("Son açılışın zaman damgası geçersiz")
        asamalar = re.findall(r"^ACILIS_ASAMA ([^\r\n]+)", gunluk, re.M)
        if not asamalar:
            asamalar = re.findall(r"^ACILIS_TSC (\S+) \d+", gunluk, re.M)
        satirlar.append(f"Son kayıtlı aşama {asamalar[-1] if asamalar else 'bilinmiyor'}")
        kapanis = re.findall(r"^ONCEKI_KAPANIS (TEMIZ|KIRLI)$", gunluk, re.M)
        if kapanis:
            satirlar.append("Önceki kapanış " + {"TEMIZ": "temiz", "KIRLI": "kirli"}[kapanis[-1]])
        if kip := re.search(r"^(?:KEMGU )?(?:EFI |ACILIS_)?KIP (\w+)", gunluk, re.M):
            satirlar.append(f"Açılış kipi {kip[1]}")
        otomatik = re.findall(r"^OTOMATIK_GUVENLI ([0-9]{1,4})$", gunluk, re.M)
        if otomatik and (ad := OTOMATIK_SURUCULER.get(int(otomatik[-1]))):
            satirlar.append(f"Otomatik güvenli kipte kapalı sürücü {ad}")
    else:
        satirlar.append("Açılış sayacı ve aşaması için geçerli kayıt bulunamadı")
    donanim = metin(dosyalar.get("DONANIM.TXT", b""))
    modeller = re.findall(r"^MAKINE (HP EliteDesk 800 G6 Desktop Mini|Lenovo ThinkCentre M900 Tiny \(10FL\))$", donanim, re.M)
    if len(modeller) == 1:
        satirlar.append("Makine " + modeller[0])
        eksik = re.findall(r"^EKSIK (xHCI|HDA|I219-LM|NVMe|SATA)$", donanim, re.M)
        if eksik:
            satirlar.append("Beklenip bulunamayan aygıtlar " + ", ".join(eksik))
    elif len(modeller) > 1:
        uyarilar.append("Birden fazla makine kaydı bulundu")
    risk = re.findall(r"^RİSK (Ses|USB|Ağ|Ekran) ([^\x00-\x1f\x7f-\x9f]{1,64})$", donanim, re.M)
    if risk:
        if [ad for ad, _ in risk] == ["Ses", "USB", "Ağ", "Ekran"]:
            satirlar.append("İlk açılış için risk özeti")
            satirlar.extend(f"  {ad} — {yol}" for ad, yol in risk)
        else:
            uyarilar.append("Risk özeti eksik veya yinelenmiş")
    satirlar.extend(pci_ozeti(list(pci_kayitlari(donanim))))
    if "SERI.CFG" in dosyalar:
        ad = {b"0": "otomatik", b"1": "COM1", b"2": "PCI seri", b"3": "kapalı"}.get(dosyalar["SERI.CFG"])
        if ad:
            satirlar.append("Seri konsol tercihi " + ad)
        else:
            uyarilar.append("SERI.CFG geçersiz")
    panik = metin(dosyalar.get("PANIK.TXT", b"")).splitlines()
    if panik and panik[0] in ("PANIK", "PANIK ARM64"):
        satirlar.append(f"Panik kaydı ({panik[0]})")
        for kayit in panik[1:4] if panik[0] == "PANIK" else panik[1:2]:
            if kayit.strip():
                satirlar.append(f"  {kayit.strip()}")
        if len(panik) < 2:
            uyarilar.append("PANIK.TXT özeti eksik")
    else:
        satirlar.append("Geçerli panik kaydı bulunamadı")
    ayar = [s.strip() for s in metin(dosyalar.get("AYAR.TXT", b"")).splitlines() if "=" in s and
            s.split("=", 1)[0].strip() in {"surucu_kapali", "acilis_menu", "ag_log", "ag_log_duzey", "saat_dilimi"}]
    if ayar:
        satirlar.extend(["Açılış ayarları", *(f"  {s}" for s in ayar)])
    satirlar.extend(f"Uyarı: {uyari}" for uyari in uyarilar)
    return "\n".join(satirlar)


def main():
    secenek = argparse.ArgumentParser(description=__doc__)
    secenek.add_argument("--sol", action="store_true", help="SOL JSONL veya düz seri günlüğü")
    secenek.add_argument("esp", type=Path, help="bağlı ESP, disk imajı veya --sol ile seri günlük")
    args = secenek.parse_args()
    uyarilar = []
    try:
        if args.sol:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'g6'))
            from rapor import sol_oku, donanim
            dosyalar = {"DONANIM.TXT": donanim(sol_oku(args.esp))}
        else:
            dosyalar = dosyalari_oku(args.esp, uyarilar)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as hata:
        kaynak = "SOL" if args.sol else "ESP"
        secenek.exit(2, f"{kaynak} okunamadı: {hata}\n")
    print(ozet(dosyalar, uyarilar))


if __name__ == "__main__":
    main()
