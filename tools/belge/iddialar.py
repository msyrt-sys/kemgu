"""Kılavuzdaki davranışları, adları ve örnekleri kaynak konumuyla dışa aktar."""
from collections import Counter
import csv
from pathlib import Path
import re
import sys
from tempfile import mkdtemp

from secenekler import BAYRAK, KISA, TAKMA, denetle

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests/belge97"))
import abi
import iletiler
from durum97 import rapor

BELGELER = ("Kullanici_Kilavuzu", "Program_Yazma", "Syscall_ABI", "Ag", "Klavye_Duzeni", "USB_Olaylari")
TUS = re.compile(r"\b(?:(?:Ctrl|Alt|Shift|Super)\+)*(?:[A-ZÇĞİÖŞÜ0-9](?!\w)(?<=\+.)|F\d{1,2}|"
                 r"Ctrl|Shift|Super|AltGr|Alt|Tab|Enter|Esc|Delete|Home|End|PrintScreen|PgUp|PgDn|"
                 r"Boşluk|Caps Lock|Num Lock|Sol|Sağ|Yukarı|Aşağı|Ok)\b")
YOL = re.compile(r"(?<![\w.:/])/(?:[\w.-]+/?)+|\b[\w-]+\.(?:txt|elf|kem|dat|png|cfg|ks|ll)\b")
YOK = "ölçülmüyor"


# Hangi deneyi yinelemeli? Konu yakınlığı cümleye kanıt sayılmaz.
ILGILI = {
    "Ag": {
        "IPv4 ve komşu çözümü": "calistir_bm_x86_ag_l3",
        "UDP, DHCP ve DNS": "calistir_bm_x86_ag_udp",
        "IPv4 parçaları": "calistir_bm_x86_ag_parca",
        "TCP bağlantıları": "calistir_bm_x86_tcp_temel",
        "TCP yeniden iletimi": "calistir_bm_x86_tcp_kayip",
        "TCP seçenekleri ve verim": "calistir_bm_x86_tcp_secenek",
        "Kullanıcı soketleri": "calistir_bm_x86_soket",
        "Kullanıcı araçları": "calistir_bm_x86_ag_arac",
        "HTTP": "calistir_bm_x86_http",
        "TFTP ve teşhis": "calistir_bm_x86_tftp_teshis",
        "USB Ethernet": "calistir_bm_x86_usb_ag",
        "ARM virtio-mmio": "calistir_kem_os_arm_ag",
    },
    "Kullanici_Kilavuzu": {
        "ARM64 RAMFB masaüstü": "calistir_arm_masa_eslik",
        "Seri konsol": "calistir_kurulum",
        "Ağdan açılış": "calistir_kurulum_qemu",
        "Türkçe klavye düzenleri": "calistir_bm_x86_klavye16",
        "Yerel ağ ve HTTP": "calistir_bm_x86_http",
    },
    "USB_Olaylari": {"Uç halkaları ve bağımsız ölçümler": "calistir_x86_usb_cok_uc"},
}
# Tam metin eşleşir. Deneydeki komut, sayaç veya teldeki ölçü değişirse
# doğrudan eşlemenin geçerliliğini yeniden incele.
KANIT = {
    "Ag": {
        "`ag ayarla 192.0.2.2/24 192.0.2.1` statik adresi kurar ve gratuitous ARP yollar.": "calistir_bm_x86_ag_l3",
        "Bir kayıt 30 saniye yaşar.": "calistir_bm_x86_ag_l3",
        "Yerel echo istek ve yanıtları fiziksel NIC'e verilmeden IP ve ICMP katmanlarından geçer.": "calistir_bm_x86_ag_l3",
        "`ag yanki` 9000 numaralı portta yankıyı açar.": "calistir_bm_x86_ag_udp",
        "`ag durum` kira evresi, adres, DNS ve NTP sunucusunu gösterir.": "calistir_bm_x86_ag_udp",
        "Yerel UDP çıkışında MTU 1500’dür.": "calistir_bm_x86_ag_parca",
        "Giden son parça dışında yük uzunluğu sekizin katıdır.": "calistir_bm_x86_ag_parca",
        "Aynı datagramın bütün parçalarında kimlik ortaktır ve başlık sağlaması ayrı hesaplanır.": "calistir_bm_x86_ag_parca",
    },
    "USB_Olaylari": {
        "`calistir_x86_usb_cok_uc` QMP ile bu adresleri ölçer.": "calistir_x86_usb_cok_uc",
        "Klavyeyi ve depoyu aynı hub arkasında kullanırken CCID'nin bulk-IN ve interrupt-IN uçlarının ayrı halka kullandığını sınar.": "calistir_x86_usb_cok_uc",
        "`calistir_x86_usb_matris` iki xHCI modeli, USB sınıfları ve hub derinlikleriyle 12 topoloji çalıştırır.": "calistir_x86_usb_matris",
        "İkisinde ikinci hub altında dört aygıt bulunur.": "calistir_x86_usb_matris",
        "`calistir_x86_usb_cikar_tak` çalışan konuktan USB aygıtlarını çıkarır.": "calistir_x86_usb_cikar_tak",
        "Çıkarılan disk nesli eski bağın başka bir diske yazmasını engeller.": "calistir_x86_usb_cikar_tak",
    },
}


def birimler(s):
    # Markdown satır kaydırması cümleyi bölmesin. Kod, tablo ve liste ayrı kalır.
    paragraf = []
    blok = None
    for no, satir in enumerate(s.splitlines() + [""], 1):
        if blok is not None:
            if satir.startswith("```"):
                blok = None
            elif satir.strip():
                yield no, blok, satir
            continue
        if not satir or re.match(r"^(?:#|\||```|<!--|\d+\. |[-*] )", satir):
            if paragraf:
                yield bas, "metin", " ".join(paragraf)
                paragraf = []
            if satir.startswith("```"):
                blok = satir[3:] or "kod"
            elif satir.startswith("#"):
                yield no, "başlık", satir.lstrip("# ")
            elif satir.startswith("|") and satir.strip("| -:"):
                yield no, "tablo", satir
            elif not satir or satir.startswith("<!--"):
                continue
            else:
                bas = no
                paragraf.append(satir)
        else:
            if not paragraf:
                bas = no
            paragraf.append(satir.strip())
    if blok is not None:
        raise ValueError("Açık kod bloğu")


def ayir(ad, metin):
    kilavuz = ad == "Kullanici_Kilavuzu"
    konu = ""
    for no, tur, s in birimler(metin):
        if tur == "başlık":
            konu = s
            continue
        if tur not in ("tablo", "metin"):
            kapi = YOK
            if kilavuz:
                kapi = "calistir_kilavuz"
            elif ad == "Program_Yazma" and tur == "kem":
                kapi = "calistir_bm_x86_belge15"
            yield no, konu, tur, s, kapi
            continue
        kapi = YOK
        if kilavuz and konu == "Yedi adımda ilk oturum" and re.match(r"^[1-7]\. ", s):
            kapi = "yedi97"
            s = s[3:]
        if tur == "tablo":
            sutun = [x.strip() for x in s.strip("|").split("|")]
            ilk = sutun[0].strip("`")
            if kilavuz and konu == "Kabuk komut başvurusu" and sutun[0].startswith("`"):
                yield no, konu, "komut", ilk, "calistir_bm_x86_belge15"
                for b in sorted(set(re.findall(r"(?<![\w!-])" + BAYRAK, sutun[1]))):
                    bayraklar = ["-" + h for h in b[1:]] if TAKMA.get(ilk, ilk) in KISA else [b]
                    for bayrak in bayraklar:
                        yield no, konu, "seçenek", ilk + " " + bayrak, "calistir_belge_baglari"
                konu_satir = konu + " / " + ilk
            elif kilavuz and konu == "Uygulamalar" and ilk != "Uygulama":
                yield no, konu, "menü", ilk, "calistir_kilavuz"
                konu_satir = konu + " / " + ilk
            elif ad == "Syscall_ABI" and len(sutun) in (3, 6) and ilk.lstrip("-").isdigit():
                yield no, konu, "ABI", s, "calistir_belge_baglari"
                continue
            elif ad == "Klavye_Duzeni" and re.fullmatch("[0-9A-F]{2}", ilk):
                yield no, konu, "tuş", s, "calistir_bm_x86_klavye16"
                continue
            else:
                konu_satir = konu + " / " + ilk
                if kilavuz and konu == "Dosya komutlarında ortak hatalar":
                    kapi = "calistir_kilavuz"
                if kilavuz and konu == "Masaüstü":
                    yield no, konu, "girdi", ilk, kapi
            s = " ".join(sutun[1:] if kilavuz and konu in ("Kabuk komut başvurusu", "Uygulamalar") else sutun)
        else:
            konu_satir = konu
        temel = kapi
        for parca in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9`])", s):
            if not parca:
                continue
            kapi = KANIT.get(ad, {}).get(parca, temel)
            yield no, konu_satir, "ifade", parca, kapi
            for deger in re.findall(r"`([^`]+)`|\*\*([^*]+)\*\*", parca):
                x = "".join(deger)
                yield no, konu_satir, "ileti" if x.startswith("HATA ") else "ad / örnek", x, kapi
            for desen, tip in [(TUS, "tuş"), (YOL, "yol")]:
                for x in desen.findall(parca):
                    yield no, konu_satir, tip, x, kapi


def envanter(dizin):
    denetle()
    abi.denetle(abi.oku(abi.BELGE), dizin)
    iletiler.envanter(dizin)
    yollar = [*Path(".").glob("*.md"), *Path("belgeler").rglob("*.md")]
    (dizin / "durum.tsv").write_text("".join(rapor(yollar)), encoding="utf-8")
    with (dizin / "iddialar.tsv").open("w", encoding="utf-8", newline="") as f:
        yaz = csv.writer(f, delimiter="\t", lineterminator="\n")
        yaz.writerow(["belge", "başlangıç", "konu", "tür", "iddia", "kapı", "ilgili deney"])
        for ad in BELGELER:
            p = Path("belgeler", "KEMGU_OS_" + ad + ".md")
            say = Counter()
            eksik = set(KANIT.get(ad, {}))
            for satir in ayir(ad, p.read_text(encoding="utf-8")):
                if satir[2] == "ifade":
                    eksik.discard(satir[3])
                deney = ILGILI.get(ad, {}).get(satir[1].split(" / ")[0], "")
                yaz.writerow([p, *satir, deney])
                say[satir[-1]] += 1
            if eksik:
                raise ValueError(f"{p}: deneyle eşleşmeyen cümleler {eksik}")
            if not say:
                raise ValueError(f"{p} boş")
            print(ad, sum(say.values()), dict(say))


if __name__ == "__main__":
    Path("build").mkdir(exist_ok=True)
    dizin = Path(mkdtemp(dir="build", prefix="belge97-"))
    envanter(dizin)
    print(dizin)
