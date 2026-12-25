# Dalga 97 · Bulgular ve ölçüm sınırları

## Kullanıcı kılavuzu

- FAT32'de `yaz` yalnız yeni dosya oluşturur. İkinci yazma denemesinde
  `HATA var` ve ardından özgün içerik iki ayrı QEMU mimarisinde görüldü.
  `echo son > not.txt` satır sonuyla değiştirir. x86 imajına echo.elf
  eklenmezse yönlendirmede `HATA bilinmeyen komut` gelir.
- Kabukta tırnak içindeki `->` bile çıktı yönlendirmesiyle karışıyor.
  Bu yüzden ilk program düzenleyicide yazılıyor. ARM64 RAMFB deneme
  imajında /ram bulunamadı. Ortak alıştırmada FAT32 /ev kullanıldı.
- Kılavuzdaki her cümlenin QEMU karşılığı yok. Envanterde
  “ölçülmüyor” doğrudan kanıt bağlanmayan satırdır. Komut yardımının
  birebir eşleşmesi, seçeneğin kaynağa uygunluğu ve uygulamanın gerçekten
  çalışması ayrı denetimlerdir. Donanım ve fiziksel kurulum denenmedi.

## 1.0 sonrası

Bu koşumda ölçüt dışı bir özellik eklenmedi.

## Sistem belgeleri

- USB matrisi iki denetleyiciyle toplam 12 topoloji çalıştırıyor.
  Sayı ve benzersizlik aynı kapıda denetleniyor.
- `oku_satirlar` boş diziye sabitlenmiş değil. LF ve CRLF ile boş satır
  korunuyor, sonda satır ayracı fazladan satır üretmiyor. Yol hatalarını
  ve satırları geçici dosyalardan okuyan örnekle belge düzeltildi.
- ABI numaraları, imzalar, yazmaç sırası, dağıtıcı dalları ve adlandırılmış
  hata kodları kaynaklardan gelir. Serbest Türkçe girdi, dönüş ve hata
  açıklamalarını iki TSV sözlüğü tutar. Bu karşılaştırma bir işlevin
  her dönüş yolunun sözlükteki anlama uyduğunu ispatlamaz.
- Envanterin “ilgili deney” sütunu aynı konuya bakan kapıyı gösterir.
  Cümleyle bire bir ilişki yoksa “kapı” sütunu yine ölçülmüyor der.
  Standart kütüphanede her düz yazı satırını veya değişken girdili her
  parçayı çalıştıran genel bir yorumlayıcı yok.

## Sonuç tipi ve denetim kapsamı

`sonuc.md` içinde `E = metin` için yanlış LLVM çıktısı üretildiği
yazıyordu. Bu sınırlama eldeki derleyicide tekrarlanmadı. `tamam_yap`,
`hata_yap`, `harita`, `harita_hata`, `bagla` ve `opsiyonel_to_sonuc`
içeren örnekte hem başarı hem de metin hatası işlev sınırından taşındı.
Çıktı `42` ve `dosya yok` oldu. Bu örnekler bütün tip birleşimlerine
garanti vermez. Derleyicide doğrulanmış bir C97 kusuru çıkmadı.

07.43 durum dökümünden sonra `sonuc.md` için de çalıştırma denetimi
eklendi. “Güncel” yalnız ilgili sütundaki denetimi ifade eder. Donanım
yönergeleri için bu, yerel başvurularla sınırlıdır.
