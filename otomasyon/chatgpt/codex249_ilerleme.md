# Dalga 249 ilerlemesi

30 Aralık 2026, TSİ. Görev 99e128891, öncesi 3043b446a. Tek QEMU,
make -j1, elle çalıştırılan programlar sinirli.sh altında. Paralel ek gereği
tam, geniş ve dayanıklılık takımları kapalı. Seçicinin çıktısı önce
çalıştırmadan incelendi.

- 17.51 · 1. Eksik altı x86 nesnesini derledim. İlk boru hattı deneyi
  Python HTTPResponse tamponunun artan baytları atmasıyla durdu. Tek
  okuyucu ile 3 koşu geçti. TCG ortancaları sayfa 407679, dosya 10560534,
  ardışık 192911, 32 açık bağda istemci 60095 komut/istek. Kullanıcı
  memcpy girişleri 127, 923, 126,25 ve 34. QMP 32, eş 32. Durum,
  uzunluk, kapanış ve gövde bozmalarının dördü de kırmızı. Sekiz mikro
  pencere geçti. Seçici test_tumu önerdi, çalıştırılmadı.
- 17.53 · 2. İlk satır 11022 → 4117, üç alan 37073 → 13401. Üretimde
  iç içe gruplama 3953 → 3933 ile elendi, tek biriktirici 3533.
  Mikro 7 sn, QEMU 14 sn, istemci 46968 ve 17 kopya. http_test geçti.
  Bozmalar sırayla 11–18, sağlam 0. Seçici test_tumu.
- 17.54 · 3. Düz yolda 11038 → 1664 komut. Sayfa 91 → 78, dosya
  892 → 877 memcpy. Yüzde ve yüksek baytlar eski çözücüde. Sınırlar ve
  hata sırası için 19–25 kırmızı, http_test yeşil. Mikro 6 sn, QEMU
  18 sn. Seçici test_tumu.
- 17.55 · 4. Connection tek geçişte 5079 → 4240. Aynı TCP'de sayfa,
  dosya, art arda sekiz sayfa, son sayfa ve EOF doğrulandı. Mikro 6 sn,
  QEMU 17 sn. İki yerde eşleşen kırpma bozması tekilleştirildi. Sağlam
  çıkış 0 ve yirmi bozmada 11–30. Seçici test_tumu.
- 17.57 · 5. Üretim hs_iste, hs_yanit_tur ve hs_aralik_yanit ile
  100000 parçalı girdi. Taban ve yeni 9562916 baytta aynı. 58414
  bozuk, 14582 eksik, 14086 tam 200. Yalnız yeni tarafta kapanış
  bilgisini silince 4307 fark. Üç derleme 2,5 sn. Seçici test_tumu.
- 17.58 · 6. calistir_http249 önbellekle 19,73 sn. Gerçek konuğa
  CR ile LF arasında durup hs_iste girişini gördükten sonra iki istek
  verildi. İlk yanıt 200, çift Host 400 ve EOF. Genişletilen kapı
  18,81 sn. 28 sayaç bozması ve üç taban ölçümü reddedildi.
  Seçici test_tumu. Kayıt ve harita kontrolü dosya commitlerinden sonra.
- 17.59 · Ek tur 2. URL 23707 → 4946, üç alan 13206 → 11444, tarih
  7695 → 4097. Desteklenmeyen desen ve döngü çıkışı ilk denemede
  P220/T002 verdi. Aralık koşulları ve döngü bayrağıyla http_test,
  sekiz pencere (8 sn), 100000 karşılaştırma ve 24 bozma geçti.
  Seçici test_tumu.
- 18.01 · Ek tur 3. Üç alan 11444 → 10950, URL 4946 → 4375, MIME
  4360 → 408 komut. Mikro 6 sn, taban eşliği 2,7 sn, http_test yeşil.
  Uzantı taramasını bir erken kesince dört harfli uzantı kabul edildi
  fakat noktasız ad da kabul edildi (39). Nokta sınırını ayrıca bozunca
  38. Toplam 31 derlenmiş bozma 5,6 sn, beklentilerle aynı.
  Seçici test_tumu.
