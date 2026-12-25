# Dalga 96 · Bulgular

- **C96-001 · KAPANDI (D-1048) · sessiz kabul.** Tek bir modül arayüzünden (`--arayuz-dizini`) okununca programın bütün
  özellik sınırı denetimleri (T030, T031) susuyordu. En küçük örnek `test/birim_korpus/c96_001`: kaynakla T030,
  arayüzle KABUL. Arayüz özellik ve `uygula` bilgisini taşımıyor, eksikliği bir bayrak "emin değilim" diye
  geçiştiriyordu. Artık böyle modül arayüzünde `JENERIK OZELLIK` satırı taşır ve kaynaktan okunur; bayrak kalktı.
  3.250 geçersiz programda kaynak ve arayüz aynı kararı veriyor.
- **C96-002 · KAPANDI (D-1049) · bayat nesne.** Artımlı araç nesneyi yazıp karmasını yazmadan öldürülür, kaynak da eski
  hâline dönerse eski karma yeni nesneyi doğruluyordu. Program eski kaynağı değil, silinmiş değişikliği koşuyordu.
  Kayıt artık nesnenin kendi karmasını da tutar, dosyalar tek adımda yerine geçer.
