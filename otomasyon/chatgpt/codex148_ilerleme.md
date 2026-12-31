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

## C · Programlar ve ek havuz

- [Üç program](../../examples/okur/README.md) 205, 204 ve 200 satır. İlk tip denetimlerinde tanı yok. C148-011 için ASCII değerlerini ve çalışan bir örneği 09’a ekledim. Dizin 63 iş oldu. 02 ve 06’ya L013 ve T045 için ret örnekleri eklendi.
- Geçici kopyalarda mozaik çevresinde 4 yerine 3 kullandım (12 yerine 4). Sonuncu adayı seçen eşitlik dalını kaldırdım (A yerine B kazandı). Sudoku alt toplamını ikiyle çarptım (288 yerine 18.874.368). Üç program da derlendi ve sonuç karşılaştırmasında reddedildi. İlk Sudoku bozma betiği çok satırlı metni okuyamadı. Onu ölçüm saymadım. Ayrıca 02 bağlantısını 03 diye etiketleyince ve rota tarifinde R2 yerine R3 yazınca iki denetim de reddetti.
- `python3 -B tests/orta145/ek.py` sekiz eski programda 256/256 geçti. Yeni programlarda 48 kısa ve 192 tohumlu girdi geçti. `python3 -B tests/orta145/okur.py --ek` havuzunu 64 mozaik, 81 pusula dizisi ve 287 tamamlanmış Sudoku ile genişlettim. İlk tam tahta kısa kümedeydi. Toplam 148 + 160 + 364 = 672 koşum. Kısa vakalar bu sayıya dahil.
- `calistir_orta145` 123 eski, 48 yeni vaka, beş argüman ve dosya çağrısı, rota dersi ve dizini denetliyor. 30 eski kaynağı tabanla karşılaştırdım. Yalnız içe aktarma yolları değişti. Kapsam dışı dalga 145 raporundaki üç bağı korumak için eski dizin adı yeni dizine göreli sembolik bağdır. Bağları yerelde denetledim. Üretilen haritadaki 161 tüketici statik üst sınırdır.
- Seçicinin C ve D taban önizlemesi de tam takım verdi. Yalnız yeni kaynakları seçince konak ve kitap hedefleri geliyor. İlk üretim denetimi yalnız yüzey haritası ile tanı dizinini bayat buldu.

## D · Teslim

- İlk toplu komutta `test_alistirmalar` yeni dersin üç soru ve çözüm bağlantısını eksik buldu. 18’e üç soru yazdım. İlk 51 bağımsız çözüme üç yeni çözüm ekledim. `python3 -B tools/belge/ornek_denetle.py build/okur148-tam.md` 54/54 geçti. Dosya yerel derleme dizininde (SHA-256 bf37b1aadef66bba9b059e727c8139a395148610327acd235972956ec4a6950f). Anahtara eklenen üç yanıtı ayrıca çalıştırdım. Tüm çıktılar aynı.

### Sonuçlar · 04.43

- İlk toplu çağrıda kitap hatası yüzünden make 2 döndü. `calistir_chatgpt_kopru` aynı çağrıda sonuna kadar çalıştı. Kart ve 322 test geçti. Düzeltmeden sonra `bash otomasyon/chatgpt/dogrula.sh --kart` ile 8 + 3 örneği ve kartı tekrar denetledim.
- `make -o selfhost/konak.kem -j2 -f Makefile -f tests/drivers/mk/145-orta.mk calistir_kitap calistir_belge_baglari calistir_orta145 calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` çıkış kodu 0. Atlama ve uyarı yok. Kitapta 13 iç test, 129 koşum, 36 beklenen ret ve 0 parça. 54 sorunun 54 çözüm bağlantısı sırayla eşleşti. 138 belge, 949 kapı, 94 gerekçeli istisna, 631/631 çağrı kalıbı. Orta program kapısı 23,478 saniye. Ek havuzun son tekrarı da 672/672.
- Bir kez `make -j1 -o selfhost/konak.kem uretilenler_yenile` çalıştırdım. 65 dosyadan yalnız yüzey haritası ve kitap tanı dizini yenilendi. Son denetimde değişmesi gereken dosya sayısı sıfır. Bu iki dosya son ayrı commit için ayrıldı.
- `git diff --check 68fae3fc` temiz. Dalga tabanına göre 57 yol, taşımanın iki ucunu ayrı sayınca 88. B.3 gereği mevcut örnek listesi `test/kapi_haritasi.d/145-orta.tsv` güncellendi. Kök Makefile, derleyici, kitaplıklar, diğer dalgalar ve görev dosyası değişmedi. Yerel `origin/main` ile görev tabanı arasında zaten 489 yol farklıydı. Son fark 508 yol. Ağdan güncelleme yapılmadı.
- 04.17–04.43 (+03), yaklaşık 26 dakika. A–D ve ek havuz tamamlandı. QEMU, tam takımlar, birleştirme, rebase, push ve PR yapılmadı. Entegrasyon koşumu Claude’a ait.
