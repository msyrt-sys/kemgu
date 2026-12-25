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
