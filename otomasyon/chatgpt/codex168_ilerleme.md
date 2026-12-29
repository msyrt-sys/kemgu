# Dalga 168 · G540

Taban `15d8be3cd`, dal `codex/dalga168`, Linux aarch64. Başlangıç 29.12.2026 15.18 TSİ.
Süreç başına 2 GiB adres alanı, en çok iki make işi. Paralel koşum ekine göre tam, geniş
ve dayanıklılık takımları ile QEMU çalıştırılmadı. Seçici `python3 tools/kapi/kapi_secici.py
--taban 15d8be3cd` ilk iki bölümde eşlenmeyen yollardan, ardından `selfhost/*` kuralından
`test_tumu` seçiyor. Bu nedenle `test_secili` üzerinden takımı başlatmadan ilgili kapılar doğrudan koşuldu.

- [x] 1 · 15.23 · Tohumun ürettiği IR ile mevcut IR ve iki kurulu ikili kendi aralarında
  birebir. `oturum.py` tabanda 14.400 adımda 2.796 KiB açıklıkla kırmızı.
  17 × 20.000 ölçüm adımı, her oturumda ayrıca 2.000 ısınma. Sayaçlı didChange
  deneyi 22.000. okumada 22.000 açış, 0 kapatış ve 22 yuva bloğu gösterdi.
- [x] 2 · 15.23 · Yedi veri grubunun ömrü ve eski bırakılma noktaları bulgularda.
  1.000 ile 22.000. okumada bölge bakiyesi aynı (3). Yuva artışı ise 21 blok.
- [x] 3 · 15.24 · Girdiyi açma ve kapatma artık aynı turda. Tohum IR üretti.
  Sayaçlı ikili 2.000 ısınma + 100.000 değişiklikte 0,00 B/adım, ilk ve son
  RSS 5.517.312 bayt. 102.000. açılışta önceki 101.999 okuma kapalı, tek blok.
- [x] 4 · 15.34 · Tohumdan üretim derlemesi başarılı. Kısa kapı 2,10 sn,
  uzun kapı doğrudan 8,97 sn. Her ikisinde 101 örnek, 0,00 B/adım.
  Eski ikili kısa kapıda 161,17 B/adım ile kırmızı. Yapay basamak denetimleri
  4 ve 64 KiB için geçti. Önceden 22.000 belge açarak geçerli kapatmaları
  da ayrı ölçtüm. 22.000 ve 44.000. okumalar arasında eski ikilide yuva
  blokları 22'den 43'e çıkarken RSS eğimi tek başına bunu göstermiyor.
- [x] 5 · 15.37 · Üç CLI kipinde ayrı ayrı 5.514 yol ve 58 LSP oturumunda
  dönüş kodu, stdout ve stderr farkı 0. `oturum.py` 2.000 + 2.000 + 14.400
  adımda geçti. Son satırda açıklık 68 KiB, p50/p95 282/570 µs (önce 292/449).
  18 ölçüm satırında ve 100.000 karma adımda düzeltme sonrası eğim sıfır.
  `make -j2 -f Makefile -f tests/drivers/mk/98-girdi.mk -f tests/drivers/mk/153-editor.mk
  calistir_girdi98 calistir_lsp_kahin calistir_editor153 calistir_ilkgun159
  calistir_duzenleyici160 calistir_lsp_test` geçti (11,29 sn, 79 girdi denetimi,
  58/58 LSP, Node atlama 0). `calistir_lsp_test` aynı kâhine bağlı.
  C168-001 sabit iki çıktı yuvası kayda alındı, değiştirilmedi.
- [x] 6 · 15.38 · Tek bırakma satırı geçici kopyadan çıkarıldı, IR'de
  kapatma çağrıları 3 → 2. Derlenen bozma 161,17 B/adım ile kırmızı (rc=1).
  Üretim ikilisi yeşil. Ek olarak EOF ve sıfır uzunlukta giriş yuvasının
  bırakıldığını gözledim. Dört eşleştirilmiş gecikme ölçümü bulgularda.
- [x] 7 · 15.39 · `calistir_codegen_bootstrap` 12,39 sn (363.473 IR satırı,
  737 tanı karşılaştırması). `calistir_chatgpt_kopru` 75,62 sn (kart + 322 test).
  `calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi
  calistir_belge_baglari calistir_uretilenler calistir_kapi_secici` birlikte
  14,08 sn, rc=0. Kayıt 979 farklı kapı, 94 gerekçeli istisna. Bütçe
  içindeki 58 koşucu sınamasından yalnız `kurulum_test.test_shellcheck`
  atlandı (ShellCheck kurulu değil, indirme yapılmadı). LSP atlaması yok.
  `make -j2 -f tests/drivers/Makefile.drivers lint` 7,88 sn, rc=0, uyarı yok.
  İlk üretim denetiminde yalnız kapı yüzey haritası bayat çıktı.
  `make -j2 uretilenler_yenile` ile tek harita değişti, ardından 65/65 güncel.

## Teslim

Yaklaşık 22 dakika. 18 ölçüm senaryosu, iki yeni kapı, tek düzeltme ve bir
bağımsız bozma. Ek deneyler karma 100.000 adım, üç CLI kipinde ve ham LSP
akışında eşlik, eşleştirilmiş gecikme ve akış kapanış izleri. Bir açık bulgu
(C168-001). Ayrıntılar [ölçüm raporunda](../../docs/drivers/codex168_bulgular.md).

`git diff --check 15d8be3cd` temiz. Görev tabanına göre 11 yolun tamamı
izinli, ortak mk dosyasına eklenen tek satır include. Yerel `origin/main`
ile görev tabanı arasında işe başlamadan önce 801 yol farkı var. Bu farklar
dalganın değişikliği değil. Görev dosyası aynı kaldı. Harita ayrı son commit.
