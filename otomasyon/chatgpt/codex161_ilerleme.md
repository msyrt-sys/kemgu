# Dalga 161 · çevrimdışı kabul kaydı

Taban `0dc571f57`, dal `codex/dalga161`. Başlangıç 29.12.2026 09.14 TSİ.
Yalnız yerel Git geçmişi ve dosyalar. Tam, geniş ve dayanıklılık takımları
entegrasyona bırakıldı.

- [x] 1 · Beş kanıtın üreticisi, alanları ve geçerlilik koşulları
  tools/kabul/README.md içinde. Dış tabloya iki sütun eklendi. Fiziksel
  tablo değişmedi. Üç kayıt testi geçti. Kapı ve seçici bağı baştan kuruldu.
  09.19 · `make -j2 test_secili TABAN=0dc571f57` 147 sn, rc=2.
  Köprü kart + 322 test, kayıt 967 kapı, kanıt 3/3, sıfır atlama.
  Seçicinin önkoşulu üretilen yüzey haritasının bayatlığını yakaladı.
  Üretilen tablolar kapanışta tek commit ile yenilenecek.
