#!/usr/bin/env python3
"""[D-867] G2/G3 KAPI KAYIT DENETİMİ.

G2: D-645'te yeni kapı `test_tumu` satırı yerine `.PHONY` satırına eklendi — kapı KOŞMADI, `rc=0`.
G3: kapı listesi iki yerde (`.PHONY` + `test_tumu`) ayrı ayrı tutuluyor (D-407 ayrışma yüzeyi).
Bu araç make veritabanından (tarifler + `.PHONY`) şu koşulları denetler:
  (1) test_tumu'dan ulaşılan her `calistir_*` kapısı `.PHONY`dir (aynı adlı dosya kapıyı sessizce atlatmasın);
  (2) `.PHONY` + tarifi olan her `calistir_*` kapısı ya test_tumu'dadır ya da `test/olcum/kapi_disarida.tsv`de
      GEREKÇESİYLE yazılıdır; listedeki bayat desen de (artık eşleşmiyor) kırmızıdır (D-534);
  (3) yalnız sürücü mk'lerinde (`tests/drivers/Makefile.drivers`) tarifi olan her `calistir_*` kapısı test_tumu'dan
      bir alt make çağrısıyla koşar ya da aynı listede gerekçelidir. (1) ve (2) yalnız kök Makefile'ı okuduğu için
      bu kapılar görünmüyordu (`calistir_ps_qmp` ve sekiz komşusu tam takımda hiç koşmamıştı).
  (4) dalgaNN-* hedefleri, yalnız önkoşulu bulunanlar dahil, her iki dosyada aynı denetime tabidir.
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_tarifleri import onkosul_agaci, tarifleri_ayir, veritabani_oku  # noqa: E402

KOK = Path(__file__).resolve().parents[2]
LISTE = KOK / "test/olcum/kapi_disarida.tsv"
SURUCU_MK = "tests/drivers/Makefile.drivers"
ALT_MAKE = re.compile(r"""["']?\$\(MAKE\)["']?\s+([^;&|\n]*)""")
# Ortamdan bağımsız okuma (yuzey_haritasi ile aynı; QEMU/OVMF'ye bağlı önkoşul sabitlenir).
os.environ.setdefault("KEMGU_TARIF_EK", "PAKET_DEPOSU_ON=kem_os_paket_deposu")


def phony_hedefleri(veritabani):
    sonuc = set()
    for blok in veritabani.partition("# Files\n")[2].split("\n\n"):
        if re.search(r"^#\s+Phony target", blok, re.M):
            m = re.search(r"^([^#\s:]+):(?![=:])", blok, re.M)
            if m:
                sonuc.add(m[1])
    if not sonuc:
        raise SystemExit("🔴 make veritabanında hiç .PHONY hedefi okunamadı (ayrıştırıcı bozuk?)")
    return sonuc


def alt_make_ulasimi(kok_tarifler, surucu_tarifler, hedef="test_tumu"):
    """Hedeften önkoşul ve alt make çağrılarıyla gerçekten koşan adlar.

    İki veritabanı ayrı gezilir: köke dahil edilmeyen bir sürücü mk'sindeki `test_tumu: X` satırı birleşik
    okumada X'i takımda gösterir, oysa `make test_tumu` onu koşmaz.
    """
    bekleyen = [(hedef, False)]
    gorulen = set()
    while bekleyen:
        ad, surucu = dugum = bekleyen.pop()
        tarifler = surucu_tarifler if surucu else kok_tarifler
        if dugum in gorulen or ad not in tarifler:
            continue
        gorulen.add(dugum)
        bekleyen.extend((on, surucu) for on in tarifler[ad].onkosullar)
        for cagri in ALT_MAKE.findall(tarifler[ad].komut.replace("\\\n", " ")):
            sozcukler = cagri.replace("$@", ad).split()
            bekleyen.extend((s, SURUCU_MK in sozcukler) for s in sozcukler)
    return {ad for ad, _ in gorulen}


def dalga(ad):
    return re.fullmatch(r"dalga[0-9]+-\S+", ad) is not None


def surucu_disarida(kok_tarifler, surucu_tarifler):
    """Yalnız sürücü mk'lerinde tarifi olup test_tumu'dan koşmayan kapılar."""
    kosan = alt_make_ulasimi(kok_tarifler, surucu_tarifler)
    return sorted(k for k, t in surucu_tarifler.items()
                  if ((k.startswith("calistir_") and t.komut) or dalga(k))
                  and k not in kok_tarifler and k not in kosan)


def disarida_oku():
    desenler = {}
    for no, satir in enumerate(LISTE.read_text(encoding="utf-8").splitlines(), 1):
        if not satir.strip() or satir.startswith("#"):
            continue
        desen, ayir, gerekce = satir.partition("\t")
        if (not ayir or not gerekce.strip() or desen in desenler
                or any(c in desen for c in "*?[]")
                or not (re.fullmatch(r"calistir_\w+", desen) or dalga(desen))):
            raise SystemExit(f"🔴 {LISTE.relative_to(KOK)}:{no} geçersiz satır (desen<TAB>gerekçe)")
        desenler[desen] = gerekce.strip()
    return desenler


def main():
    from kapi_haritasi import harita_oku
    from kapi_secici import kurallari_oku
    kurallar = kurallari_oku(harita_oku())
    veritabani = veritabani_oku(KOK, "Makefile")
    tarifler = tarifleri_ayir(veritabani)
    phony = phony_hedefleri(veritabani)
    birlesik = veritabani_oku(KOK, "Makefile", SURUCU_MK)
    surucu = tarifleri_ayir(birlesik)
    if len(surucu) <= len(tarifler):
        raise SystemExit(f"🔴 {SURUCU_MK} hedefleri okunamadı")
    tumu = {k for k in onkosul_agaci(tarifler, "test_tumu") if k.startswith("calistir_")}
    desenler = disarida_oku()
    # Yalnız seçiciye bağlı her hedef tarifli, kayıtlı, gerekçeli ve .PHONY olmalı.
    ek = set(tarifler["kapi_secili_ek"].onkosullar) if "kapi_secili_ek" in tarifler else set()
    secilen = set().union(*kurallar.values())
    for ad in ek:
        if (ad not in secilen or ad not in desenler or ad not in phony
                or ad not in tarifler or not tarifler[ad].komut or ad in tumu):
            raise SystemExit(f"Geçersiz seçici ek kapısı: {ad}")
    eksik = secilen - tumu - ek - {"test_tumu"}
    if eksik:
        raise SystemExit(f"Haritada takım dışı kapılar: {sorted(eksik)}")
    hata = 0
    dalgalar = {k for k in surucu if dalga(k)}
    for k in sorted(dalgalar):
        if not (surucu[k].komut or surucu[k].onkosullar):
            print(f"  🔴 {k} — dalga hedefinde tarif veya önkoşul yok")
            hata = 1
    for k in sorted((dalgalar - phony_hedefleri(birlesik)) | ((dalgalar & tarifler.keys()) - phony)):
        print(f"  🔴 {k} — dalga hedefi .PHONY değil")
        hata = 1
    for k in sorted(tumu - phony):
        print(f"  🔴 {k} — test_tumu'da ama .PHONY DEĞİL (aynı adlı dosya kapıyı sessizce atlatır)")
        hata = 1
    erisilen = alt_make_ulasimi(tarifler, surucu)
    disarida = sorted(k for k in tarifler if k not in erisilen and
                      (dalga(k) or (k in phony and k.startswith("calistir_") and tarifler[k].komut)))
    kullanilan = set()
    for k in disarida:
        eslesen = {k} & desenler.keys()
        if not eslesen:
            print(f"  🔴 {k} — .PHONY ve tarifli ama test_tumu'da YOK; takıma ekle ya da "
                  f"{LISTE.relative_to(KOK)}'ye gerekçesiyle yaz (G2: yama yanlış satıra gitmiş olabilir)")
            hata = 1
        kullanilan.update(eslesen)
    surucu_disi = surucu_disarida(tarifler, surucu)
    for k in surucu_disi:
        eslesen = {k} & desenler.keys()
        if not eslesen:
            print(f"  🔴 {k} — tarifi yalnız sürücü mk'lerinde ve test_tumu'dan KOŞMUYOR; kök Makefile'da bir "
                  f"şemsiyeyle bağla ya da {LISTE.relative_to(KOK)}'ye gerekçesiyle yaz")
            hata = 1
        kullanilan.update(eslesen)
    for d in sorted(set(desenler) - kullanilan):
        print(f"  🔴 {LISTE.relative_to(KOK)}: '{d}' BAYAT — dışarıdaki hiçbir kapıyla eşleşmiyor (takıma girdi ya da silindi)")
        hata = 1
    if not hata:
        print(f"Kapı kayıt denetimi geçti: test_tumu {len(tumu)} kapı (hepsi .PHONY); "
              f"{len(dalgalar & erisilen)}/{len(dalgalar)} dalga hedefi bağlı, "
              f"dışarıda {len(disarida)} kök + {len(surucu_disi)} sürücü kapısı, hepsi gerekçeli "
              f"({len(desenler)} tam ad).")
    return hata


if __name__ == "__main__":
    sys.exit(main())
