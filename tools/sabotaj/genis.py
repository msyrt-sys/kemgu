"""Tekil ölçümleri Make hedefleriyle eşleştir. Hiçbir hedef çalıştırmaz."""
import argparse
import csv
from functools import lru_cache
from pathlib import Path
import re

from takim import alt_tarifler, kok_verisi, veriler

RAPOR = Path("docs/drivers/codex158_genis.tsv")
ESKI = Path("docs/drivers/codex120_genis.tsv")
ALAN = ["hedef", "rc", "saniye", "tepe_KiB", "atlama"]
BASLIK = ["grup", "hedef", "ürün", "tam_hedef", "köprü_girdisi", "saniye", "tepe_KiB", "rc",
          "atlama", "D120_saniye", "D120_KiB", "D120_rc", "öneri", "gerekçe"]
URUN = {
    "25": "Kabuk, klavye ve aygıtlar", "26": "Önyükleme ve aygıtlar", "27": "Kabuk ve disk",
    "28": "Dosya sistemi ve kabuk", "29": "Kabuk araçları", "30": "Ağ ve medya",
    "31": "Kullanıcı oturumu", "32": "Dosya sistemi ve medya", "33": "Giriş çıkış",
    "34": "Sıkıştırma ve ağ", "35": "Kabuk uygulamaları", "36": "Donanım ve iletişim",
    "37": "SSH", "39": "TLS ve sertifikalar", "41": "Kurulum ve kurtarma",
    "42": "Masaüstü", "43": "Masaüstü uygulamaları", "44": "Aygıtlar",
    "45": "Masaüstü", "46": "Önyükleme ve günlük", "47": "Depolama ve güç",
    "48": "Masaüstü ve düzenleyici", "49": "Dosya yöneticisi ve depolama",
    "50": "Oturum ve ağ ayarları", "51": "Sistem izleme", "52": "Kabuk ve masaüstü",
    "53": "Derleme ve açılış", "54": "Donanım ve yürütülebilirler", "55": "Geliştirme ve aygıtlar",
    "56": "Kod üretimi", "57": "Derleme ve hata ayıklama", "58": "Ağdan açılış",
    "59": "HTML ve CSS", "60": "Tarayıcı yerleşimi", "61": "Tarayıcı ve formlar",
    "62": "Tarayıcı etkileşimi", "63": "PCI ve ses", "65": "Seri hat ve ses",
    "66": "Hibrit uygulama", "69": "MAVLink", "73": "PXE ve hat",
}
OZEL = {
    "calistir_arm_masa100": "ARM masaüstü çizimi ve etkileşim",
    "calistir_x86_ayar100": "x86 masaüstü ekran ayarları",
    "calistir_x86_gop100": "x86 UEFI GOP ekran kipleri",
    "calistir_x86_klavye100": "x86 masaüstü klavye girdisi",
    "calistir_x86_pencere100": "x86 masaüstü pencere yönetimi",
    "calistir_sftp105": "ARM ve x86 SFTP dosya aktarımı",
    "calistir_arm_kuyruk_hazir": "ARM SMP iş kuyruğu hazır durumu",
    "calistir_kem_os_arm": "ARM çekirdeği ve konuk açılışı",
    "calistir_kem_os_dtb_arm": "ARM DTB ile bellek keşfi",
    "calistir_panik_bare_metal": "İşletim sistemi olmadan panik yordamı",
    "calistir_tcp_kayip_pcap": "TCP paket kaybı sonrası yeniden iletim sayısı",
    "calistir_tcp_sack": "TCP seçici alındı bildirimi",
    "calistir_uart_16550_bare_metal": "16550 UART çapraz derlemesi",
    "calistir_uart_pl011_bare_metal": "PL011 UART çapraz derlemesi",
    "calistir_yazdir_bare_bare_metal": "PL011 ile çıplak donanımda yazdırma",
    "calistir_kripto_check": "Kriptografi modüllerinin tip denetimi",
    "calistir_kural_korpus": "Derleyici kuralları ve tanı korpusu",
    "calistir_kural_sabotaj": "Derleyici kural ölçümünün olumsuz kontrolleri",
    "calistir_programlar": "Örnek programların derlenmesi ve çalışması",
    "calistir_smp_queue_test_arm": "ARM SMP dinamik iş kuyruğu",
    "calistir_stdlib_check": "Standart kitaplık tip denetimi",
    "calistir_uretilenler": "Üretilmiş dosyaların güncelliği",
    "calistir_dalga30_x86": "x86 DHCP, iki konuk", "calistir_dalga32_arm": "ARM medya",
    "calistir_dalga32_x86": "x86 ext3", "calistir_dalga33_x86": "x86 9P",
    "calistir_dalga34_x86": "x86 gzip", "calistir_dalga34_arm": "ARM HTTP",
    "calistir_arm_sabotaj102": "ARM RAMFB çizim kâhini", "calistir_arm_sabotaj103": "ARM masaüstü",
    "calistir_arm_sabotaj104": "ARM masaüstü açılışı", "calistir_arm_sabotaj105": "ARM masaüstü ömrü",
    "calistir_sabotaj107": "PXE, masaüstü ve uzun koşu kâhinleri",
    "calistir_x86_sabotaj100": "Masaüstü menü, pencere ve kabuk kâhinleri",
    "olcum104_iki_mimari": "Masaüstü açılış ölçümü, ARM ve x86",
}


def urun(h):
    if h in OZEL:
        return OZEL[h]
    if h.startswith("calistir_bm_x86_rtc_"):
        return "x86 gerçek zaman saati · " + h.split("_")[-1]
    ad = h.removeprefix("calistir_")
    m = re.fullmatch(r"dalga(\d+)[_-]?(.*)", ad)
    konu, parca = (URUN[m[1]], m[2]) if m else ("", ad)
    return " · ".join(s for s in [konu, re.sub("[-_]", " ", parca)] if s)


@lru_cache(None)
def kopru():
    veri = kok_verisi()
    tum, = re.findall(r"^CHATGPT_TESTLER := (.*)$", veri, re.M)
    k = set(tum.split())
    dosyalar = {ad: set(s.split()) for ad, s in re.findall(
        r"^D84_(dalga\S+|calistir_\S+) := (.*)$", veri, re.M)}
    saf = set(dosyalar)
    # Karma tarifler önce birim girdilerini doğrular, sonra ayrı bir
    # konuk veya konak deneyi yapar. İkinci adımı kapsanmış sayma.
    for ad, tarif in alt_tarifler().items():
        satirlar = tarif.komut.strip().splitlines()
        girdiler = re.findall(r"\$\(call d84_dogrula,([^)]*)\)", tarif.komut)
        if not girdiler:
            continue
        hedef = ad.removeprefix("_")
        if len(girdiler) == len(satirlar):
            saf.add(hedef)
        for satir in girdiler:
            for desen in satir.split():
                bulunan = {yol.as_posix() for yol in Path().glob(desen)}
                dosyalar.setdefault(hedef, set()).update(bulunan or {desen})
    return {ad: f"{len(k & g)}/{len(g)}" for ad, g in dosyalar.items()}, saf


def oneri(h, grup, ortak, olcu):
    if ortak:
        return "ortak", "Tam takımın da önkoşulu"
    girdiler, saf = kopru()
    ortak_girdi = girdiler.get(h, "0/0").split("/")
    if h in saf and ortak_girdi[0] != "0" and ortak_girdi[0] == ortak_girdi[1]:
        return "geniş", "Köprü aynı girdileri doğruluyor"
    if h == "calistir_programlar":
        return "geniş", "Kitap kapısı aynı kısa örnekleri çalıştırıyor"
    if "onkosul" in h or h == "dalga39-derleyiciler":
        return "geniş", "Hazırlık kontrolü, ürün davranışı üst hedefte sınanıyor"
    if re.search("g6|amt|m900|sol$", h):
        return "geniş", "Bu koşumun erişim kapsamı dışında"
    if h == "calistir_dalga30_x86":
        return "geniş", "DHCP için eşzamanlı iki konuk gerekli"
    if not olcu:
        return "geniş", "Yeni ölçüm yok, eski maliyet tek başına yeterli değil"
    if int(olcu["rc"]) or int(olcu["atlama"]):
        return "geniş", "Hata veya atlama açıklanmalı"
    if float(olcu["saniye"]) > 10 or int(olcu["tepe_KiB"]) > 262144:
        return "geniş", "Tekil süre 10 s veya tepe 256 MiB üstünde"
    if re.search("olcum|profil|stres|omur|uzun|pcap|envanter|kilavuz|belge", h):
        return "geniş", "Ölçüm, stres veya belge denetimi"
    return "aday", "Geçti, en çok 10 s ve 256 MiB. Yineleme ve kapsam kontrolü gerekli"


def satirlar(olcum):
    genis, (tum, _, _) = veriler()
    girdiler, _ = kopru()
    with ESKI.open(encoding="utf-8", newline="") as f:
        eski = {r["hedef"]: r for r in csv.DictReader(f, delimiter="\t")}
    yeni = {}
    with olcum.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, fieldnames=ALAN, delimiter="\t"):
            h = r["hedef"]
            if (h not in genis or None in r or not 0 < float(r["saniye"]) < 7200
                    or int(r["tepe_KiB"]) <= 0 or int(r["atlama"]) < 0 or int(r["rc"]) < 0):
                raise ValueError(f"Geçersiz ölçüm {r}")
            yeni[h] = r  # Önkoşul tamamlandıktan sonraki tekrar geçerli.
    if not yeni:
        raise ValueError("Boş ölçüm")
    for h, grup in sorted(genis.items(), key=lambda x: (x[1], x[0])):
        olcu = yeni.get(h, {})
        once = eski.get(h, {})
        yield [grup, h, urun(h), "evet" if h in tum else "hayır", girdiler.get(h, "-"),
               olcu.get("saniye", "ölçülmedi"), olcu.get("tepe_KiB", "-"), olcu.get("rc", "-"),
               olcu.get("atlama", "-"), once.get("saniye", "-"), once.get("tepe_KiB", "-"),
               once.get("rc", "-"), *oneri(h, grup, h in tum, olcu)]


def dogrula():
    with RAPOR.open(encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f, delimiter="\t")
        if rows.fieldnames != BASLIK:
            raise ValueError("Geniş takım sütunları değişti")
        kayitlar = list(rows)
    g, (tum, _, _) = veriler()
    if len(kayitlar) != len(g) or {r["hedef"] for r in kayitlar} != set(g):
        raise ValueError("Geniş takım listesi güncel değil")
    k, _ = kopru()
    for r in kayitlar:
        h = r["hedef"]
        if None in r or r["ürün"] != urun(h):
            raise ValueError(f"Ürün veya sütun farkı: {h}")
        olcu = {} if r["saniye"] == "ölçülmedi" else r
        if olcu:
            if not (0 < float(r["saniye"]) < 7200 and int(r["tepe_KiB"]) > 0
                    and int(r["rc"]) >= 0 and int(r["atlama"]) >= 0):
                raise ValueError(f"Geçersiz ölçüm: {h}")
        elif any(r[a] != "-" for a in ("tepe_KiB", "rc", "atlama")):
            raise ValueError(f"Ölçülmeyen hedefte sonuç var: {h}")
        if (r["öneri"], r["gerekçe"]) != oneri(h, g[h], h in tum, olcu):
            raise ValueError(f"Öneri ölçümle uyuşmuyor: {h}")
        if (r["grup"] != g[h] or r["tam_hedef"] != ("evet" if h in tum else "hayır")
                or r["köprü_girdisi"] != k.get(h, "-")):
            raise ValueError(f"Takım üyeliği değişti: {h}")
    print(f"Geniş takım: {len(g)} hedef, {len(set(g) & tum)} ortak hedef")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--olcum", type=Path, help="Başlıksız hedef, rc, saniye, tepe_KiB, atlama TSV'si")
    a = p.parse_args()
    if a.olcum:
        veri = list(satirlar(a.olcum))
        with RAPOR.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(BASLIK)
            w.writerows(veri)
    dogrula()
