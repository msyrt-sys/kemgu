# ARM64 seri kabuğu

[ARM64 konuğunu aç](../kurulum/qemu.md#arm64). Masaüstüne geçmeden önce
`kemgu>` istemini bekle. Aşağıda yalnız `>` sonrasını yaz.

```oturum
> konsol listele
KONSOL 1 etkin
KONSOL 2
KONSOL 3
KONSOL 4
> echo elma | wc -w
1
> ayir /paylasim
HATA 9p bagli degil
```

Birinci konsol etkin. Boru, tek sözcüğü sayaca aktarır. Bu imajda
sayaç hazırdır. `ayir` bağlı bir 9P paylaşımını ayırır. Bu denemede
paylaşım olmadığı için son satır beklenen hatadır.

`ayir /mnt/<ad>`, `bagla` ile eklediğin tek bağı kaldırır. Ad yoksa ya da
bir program oradaki dosyayı açık tutuyorsa hata verir, hiçbir bağ değişmez.
Adsız `ayir` kök dahil bütün bağları kaldırır ve makineyi durdurur.

ARM64 seri konsolunda Yukarı ok, Tab ve geçmiş araması yok.
Geri silme tek bayt siler. Türkçe bir harfi düzeltmek için
Ctrl+C ile satırı iptal edip yeniden yaz. İki seri kabukta da
iptalin hemen ardından `echo $?` yazarsan 130 görürsün.

## Dosyada ara

Bu ek alıştırma için echo, kedi, grep ve wc kurulu olmalı. ARM64'te
`grep` tek başına yerleşik aramayı çalıştırır. Seçenekleri
kullanmak için iki mimaride de `baslat grep` yaz. `-i` yalnız ASCII
harflerinde büyük ve küçük harfleri eşler. Örneğin `İzmir` ararken
baştaki noktalı büyük İ'yi olduğu gibi yaz.

Yazılabilir bir dizinde yeni bir dosya adı seç. `>` var olan
dosyanın içeriğini siler.

1. `echo İzmir mavi > renk.txt` ile ilk satırı yaz.
2. `echo Ankara gri >> renk.txt` ile ikinci satırı ekle.
3. `baslat grep -n ^İzmir < renk.txt` ilk satırı `1:İzmir mavi` olarak gösterir.
4. `cat renk.txt | baslat grep İzmir | wc -l` eşleşen satır sayısını verir.

Üçüncü adımdan hemen sonra `echo $?` ile aramanın sonucunu oku.
0 eşleşme, 1 eşleşme yok, 2 hata demek. `HATA grep desen` görürsen
köşeli ayraçların ve parantezlerin kapandığını kontrol et. Dosya
açılamıyorsa `pwd` ile dizini, `ls` ile dosya adını ve `ls -l`
ile izinleri denetle.
