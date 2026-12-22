# Dalga 75 · H5

Taban c7003b90, görev 3c985914. Kök Makefile doğrudan tam takımı
seçtiğinden yalnız include bağlantısı ayrı hazırlık commit’i 58c6c99c
oldu. Kayıt ve seçici kapıları geçti. İlk seçimin tabanı bu commit.

## B5 · Seri sayaçlar

Kabuk yardımı ve iki kılavuz ürünü yenilendi. İlk açılışta girdi
yokken ana döngüye dönülmediği görüldü. Ortak bekleme yolunda da
örnek alınıyor. Heap hesabı ayırıcı kilidi altında, yazım kilit
dışında ve tahsissiz. PXE konuğunda geçersiz altı aralık, yardım,
periyot ve durdurma sınandı. QMP, saati, serbest listeyi, süreç
tablosunu ve TCP sayaçlarını okuyor. Tık çarpanını 10 yerine 5
yapan ayrı çekirdek t=790 ms ile QMP karşılaştırmasında reddedildi.

Seçici 5 · 58c6c99c · 12 kapı · ilk rc=2, PCI16 henüz oluşmayan
kdl_runtime.o istedi. Nesne üretildikten sonra aynı seçim rc=0.
İki derleyicide boşta 878544 ve 944160 bayt. Koşucu alt testi skipped=1.

## B6 · Eşzamanlı yük

Kısa ve uzun kipler, ortak ağ ve eğim kodu, ölçütler için
[H5 deneyi](dayanim.md). İlk 22 turda 91 tam yankı ve EOF görüldü.
10 örneklik hareketli en düşük değer, tahliye anı iki örnek arasında
kalınca tabanı olduğundan yüksek gösterdi. 47 örneklik iki kayıtta
blok boyuna göre düzeltilmiş eğim 0, tur başına eklenen 80 bayt
ile 80 B/s çıktı. Isınmada hata, 33 MiB tepe, TCP'nin durması ve
kullanıcı eğimi mutasyonları da iki kayıtta reddedildi.

Canlı süreç ile QMP eşlemesi 8388608 bayt. Dilimler arasında çekirdek
tahsisi değişebildiğinden çekirdek sayılarını boşta iki kez ve yük
sonunda karşılaştırıyoruz. 34 saniyelik uzun kipte C 169, self 143
bağlantı kapattı. İkisinde de 34 süreç ve dosya turu, 35 örnek,
düzeltilmiş eğim 0, hata 0. Tepeler 1436032 ve 1501648 bayt.
