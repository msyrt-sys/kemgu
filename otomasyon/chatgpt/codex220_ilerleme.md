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
- 09.13 · İkinci seçimde belge envanteri başlığı kırmızıydı.
  Ortak beş sütunlu biçim ve beş yeni belgeyle düzeldi. Seçimi
  `make -j2 test_secili TABAN=e19e1e199` ile yineledim. Konak
  şemsiyesinde `calistir_hiz185` 81 yerine 83 vektör saklaması
  saydı. Tek başına `python3 -B tests/hiz185/kapi.py sirala` da
  aynı yerde durdu. Kapsam dışındaki sayacı değiştirmedim.
  Ayrı kitap koşusu üçer çözüm aradı. 12 çözüm eklendi.
  `calistir_kitap` 156 koşum (README dahil), 72 ret, sıfır parça.
  `calistir_belge_baglari` ve `calistir_kapi_kayit` geçti.
- 09.14 · 3. Başvuru. 417 genel işlevin sınamadaki çağrısı ve
  kaynak satırı, iki şablondaki 13 işlevin birlikte derlenmesi geçti.
  İlk matris çağrısında aynı diziyi iki kere geçirmek L002 verdi.
  İkinci matrisi ayrı kurdum. Altı bozma kırmızı. Bağ denetimi
  geçici modül adını depo dosyası sandı, yazımı düzelttim.
- 09.19 · 3. Seçim tekrar hız185 sayacında durdu. Satır
  çapalarını tanı sanan belge154 için örneklerin satır numarasını
  görünür yazdım. URL'deki şablon uzantısını kodladım. Belge154,
  belge220, dil tanımı (40 kural ve 153 doğrulama), kural171
  (20 karar), kapi178, kapsam ve taşınabilirlik geçti.
- 09.19 · 4. Boş dizine kurulum. Kurulum metni, README'deki
  değişiklik ve her iki çıktının bağlantısı kuruldu. Çelişen çıktı,
  değişmeyen kaynak ve eski build dizini reddedildi. Ayrı temiz
  koşumda paketler zaten kurulu. İnternet ve fiziksel aygıt yok.
- 09.22 · 4. Temiz Linux ARM64 kurulumu 419 saniyede tamamlandı.
  Yeni kurucu, derleyici ve çalışma zamanı ile önce 42, sonra 21.
  Dil sunucusundan başlatma ve kapanış yanıtı geldi. Seçim yine hız185
  yüzünden kırmızı. Dört seçimde tam takım yok.
- 09.22 · 5. 28 metinde 18 sözcüğü aşan cümle denetimi. 16. dersteki
  20 sözcüklü cümleyi böldüm. 23 kısaltma, altı sayı, 20 karar,
  masaüstü, kabuk ve altı uygulama geçti. Uzun cümle, kayıp açıklama,
  eski sayı, yanlış çapa, tuş ve kabuk yanıtı bozmaları kırmızı.
  `calistir_belge154` ve `belge220` geçti.
- 09.29 · 6. C220-001…004 ilk tanı ayrımları, C220-005 sayaç.
  Sayacı işlevlere ayırınca aynı 263246 sonuç, ağda 81 ve genel
  sıralamada iki saklama. Beş öğeli bağımsız programda da iki.
  Derleyici ve sayaç kaynaklarında değişiklik yok.
- 09.30–09.32 · Ek havuzun ikinci turu. Üç boşluğu ölçtüm.
  Tek tanılı yanlışlar 225/235 → 235/235. Üç kipte kodları,
  dökümlerde konumları karşılaştırdım. T040 tekrarını C220-006
  olarak ayırdım. Bağlı kaynak derlemesi 0/45 → 45/45. Masa
  turunda denetlenen adım 6/17 → 17/17. Çift tanı, farklı konum,
  eksik çağrı girdisi, yanlış sıra ve eksik uygulama reddedildi.
- 09.32 · 5. Seçim 09.22–09.32 arasında sürdü. Kılavuzun 36
  komutu QEMU yanıtıyla eşleşti. Temiz klon 42, 21 ve LSP verdi.
  ARM64'te 3 örnek ve 7 ortak komut, x86_64'te 79 ve 178 komut,
  iki masaüstü, her iki mimaride kapanış geçti. Yazılı iki sudo
  ve bir fiziksel USB adımı atlandı. Tek hata C220-005.
