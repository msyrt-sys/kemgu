# Dalga 220 · H8

30.12.2026, ARM64 Linux. Dal `codex/dalga220`, taban `e19e1e199`,
görev `31142629b`. Başlangıç 08.56. Yalnız yerel commit.
Seçim komutu `make -j1 test_secili TABAN=e19e1e199`. Önce seçici
çıktısını kontrol ettim. Tam, geniş ve dayanıklılık takımlarını
paralel koşum eki gereği başlatmadım. Doğrudan bölüm denetimi için
`make -f Makefile -f tests/drivers/mk/220-belge.mk belge220` kullanılır.

- 09.00 · 1. Kitap. Taban `calistir_kitap` 139 koşum (README dahil),
  72 ret. Yeni beş program ve 17. dersin iki eski örneği geçti.
  Sınanmayan parça, farklı çit ve yanlış çıktı kırmızı. İlk seçimin
  dokuz kapısından köprü kart + 323 testi geçti. Kayıt denetimi
  henüz izlenmeyen envanter satırını reddetti. İlk envanteri ekledim.
- 09.07 · 2. Kayıt yeniden yeşil, 1067 canlı satır. Sözlükte 235
  başlık, her iki kipte 231 doğrudan ret ve dört farklı ilk tanı,
  235 başarılı düzeltme. Kaynağa eklenen kod, çift başlık, farklı
  ilk tanı, hatalı ret ve bozuk düzeltme denetimleri kırmızı.
