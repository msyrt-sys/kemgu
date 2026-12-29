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
