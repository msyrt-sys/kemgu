# Dalga 148 · Okur denemesi

29 Aralık 2026, AArch64, +03. Taban ve görev 68fae3fc. Yerel dal `codex/dalga148`.
Başlangıç 04.17. Konak derleyicileri hazırdı. `make -j2 -o selfhost/konak.kem build/kdl_runtime.o` ile çalışma zamanı nesnesini kurdum. Önce eski ilk ders geçti (2 koşum, 1 ret). Derleme öncesi MemAvailable eşiği 10 GiB.

## A · 04.21

- C145-001…010 için beş derste sekiz çalışan örnek ve iki P046 reddi ekledim. 01, 02, 06, 09 ve 16 için `tools/belge/ornek_denetle.py` 22 koşum ve 4 ret bildirdi. On altıncı dersin iki kutusunu ayrıca beş gerçek çağrıyla sınadım.
- Başta 54 iş bağlantısı var. `calistir_belge_baglari` geçti. Olmayan çapa reddedildi.
- Geçici kopyalarda koltuk çıkarma, metne katılan sayı, olumsuzlama, alan değeri, kesit boyu, bayt maskesi, argüman sayısı ve açılamayan dosya sonucu değiştirildi. Sekizi de derlendi ve çıktı karşılaştırması sekizini de reddetti. Asılları geçti.
- `python3 -B tools/kapi/kapi_secici.py --taban 68fae3fc` önizlemesi `calistir_bm_x86_belge15` seçti. QEMU yasağı nedeniyle `test_secili` yerine ilgili konak kapıları kullanıldı. Kitap kapısının üretim önkoşulu son yenilemeye kaldı.

## B · 04.23

- 30 kaynak, bir README ve 67 içe aktarma yolu taşındı. Kapı ve B.3’teki örnek listesinin seçici deseni güncellendi. Sekiz girişin tip denetimi, `make -j1 -o selfhost/konak.kem -f Makefile -f tests/drivers/mk/145-orta.mk calistir_orta145` ile 123 vaka geçti (20,814 sn).
- 18. ders rota programının girişini dört adımda kuruyor. Dört koşum geçti. Bedeli bir artırınca 4 yerine 5 geldi ve denetim reddetti. Son kutu uygulama kaynağıyla da karşılaştırıldı. Dizin 55 iş oldu.
- Bağlantı kapısında yeni dersin envanteri eksikti. Dalganın kendi TSV kaydını ekleyince 138 belge geçti. Seçici önizlemesi artık `test_tumu` seçti. Paralel koşum ekine göre başlatılmadı.

## C · Bağımsız çözümler · 04.26

17 derste 3’er soru saydım. Anahtarı okumadan önce her birine ayrı bir program yazdım. `python3 -B tools/belge/ornek_denetle.py build/okur148.md` 51 koşum, 0 ret, 0 parça verdi. Çalışma dosyası yerel derleme dizininde (SHA-256 86d6e9186e582b333791b3a1c65ece52c719983e5f85b73072f112b4688676c5). Ardından anahtarı açıp kodları ve çıktıları karşılaştırdım. Eksik işlev adlarını derslere eklemek için modül imzalarını kontrol ettim. Yeni programlar için yalnız düzeltilmiş kitaptaki işlemleri kullanıyorum.

Anahtar da 51/51 geçti. Bit girdisi, JSON öğe sayısı, şubat yılı ve bölüm değişince dört geçici örnek de çıktıdan reddedildi. C148-001…010 [bulgulara](../../docs/drivers/codex148_bulgular.md) yazıldı.
