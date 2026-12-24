# Dalga 87 bulguları

## Derleyici

Bu çalışmada en küçük örneğiyle doğrulanmış bir C87-xxx derleyici kusuru
bulunmadı. Derleyici kaynaklarında yerel değişiklik yapılmadı.

## 1.0 için kalan kanıt

1. **H7, kart**. Ürün ve NOP imajı TCG'de aynı toplamı veriyor. Her iki
   imaj da kuyrukta önbelleksiz Normal bellek kullanıyor. Pi 3B üzerinde
   döküm ve seri kayıtlar alınana kadar bariyerlerin etkisi açık.
2. **H5, güç kesintisi**. Kurulum iki GPT kopyasını aynı FLUSH grubuna
   koyuyor. NBD deneyi önbelleğe alınan yazıların FLUSH öncesi kaybolduğu
   modelde eski veya yeni düzeni doğruluyor. Sektörler birbirinden bağımsız
   kalıcılaşırsa aynı garanti ölçülmedi. Sınama yalnız veri bölümü ekliyor,
   yabancı ESP'ye ve önyükleme sırasına dokunmuyor.
3. **H5/H4, 24 saat**. İki saatin son 60 örneği geçti. Gerçek çekirdek
   yığını 1.828.272–2.287.360 bayt arasında dalgalandı. Bu koşunun karar
   sınırı 2.677,58 bayt/tur. Yapay sızıntı sınaması yöntem denetimidir.
   24 saatlik kabul ve fiziksel donanım sonucu açık.

## 1.0 sonrası

Daha geniş GPT girdi düzenleri, ayarlanabilir bölüm boyutu ve yarıda
kalan oturumların otomatik sürdürülmesi bu dalgaya alınmadı.

## Önerilen LOOP metni

Dalga 87, H5 ortak GPT kurulumunda NVMe ve AHCI için altı ret yolunu,
bölüm yazma sınırlarını ve FLUSH kesintilerini doğruladı. H7 Pi kabuğunda
dört çekirdekli ortak kuyruk ve bağımsız sabotaj imajı hazır. H5/H4
QEMU provası 120/120 geçti. Kart deneyi ve 24 saatlik kabul bekliyor.
