# On küçük KEMGU projesi

[Komut satırı girişini](../../ornekler/atolye/ana.kem) bir kez derle.
Her alt komut ayrı modülde. Çoğunun giriş noktası tek metin alır ve
`sonuç<metin, metin>` döndürür. Örnekler Bash içindir. Depo kökünde çalış.

```sh
make -j2 build/kemgu build/kdl_runtime.o
build/kemgu --llvm ornekler/atolye/ana.kem > build/atolye.ll
clang -O2 build/atolye.ll build/kdl_runtime.o -pthread -lm -o build/atolye
build/atolye ifade '2+3*4'
```

Beklenen sonuç 14. Bir argüman yerine `--dosya YOL` ya da `--dosya -`
ile standart giriş kullanabilirsin. Dosya ve akış okuyucusu NUL içermeyen
UTF-8 bekler. Her giriş en çok 1 MiB olabilir. Bozuk girdide hata metni ve
çıkış kodu 1, normal sonuçta 0 alırsın. Akışta birden çok ileti için
`--akis` kullan. [Ortak okuyucu](../../test/ornekler/programlar/ortak.kem)
ondalık bayt sayısı, LF ve veriyi okur. Yanıtın başında ayrıca durum
kodu ve boşluk vardır. Sıkıştırılmış veri giriş sınırını aşabilir.

## 1. Bir metni bul

```sh
printf 'ç\nelma\nağaç\nçay\n' | build/atolye ara --dosya -
```

İlk satır desendir. [Arama](../../ornekler/atolye/ara.kem) geriye kalan
satırları 1'den başlayarak numaralar. Sonuç `2:ağaç` ve `3:çay`.
Büyük ve küçük harfler farklıdır. Nokta ve yıldız kendisini eşler.
Boş desen reddedilir. Eşleşme yoksa çıktı satırı boştur.

## 2. JSON biçimle

```sh
build/atolye json '{"fiyat":1.00,"liste":[{},true]}'
```

[Biçimleyici](../../ornekler/atolye/bicim.kem) önce standart JSON okuyucusuyla
belgeyi doğrular. Sonra dizgilerin içini atlayarak yapı işaretlerine iki
boşluklu girinti ekler. 1.00 ve kaçışlar aynen kalır. Sayı ve derinlik
sınırlarını [JSON modülü](../../stdlib/json.kem) belirler.

## 3. CSV özetle

```sh
printf 'ad,puan\n"a,b",12\nç,-5\n' | build/atolye csv --dosya -
```

[Okuyucu](../../ornekler/atolye/tablo.kem) ilk kaydı başlık kabul eder.
Alan sayısı değişemez. Tırnak içinde virgül, iki tırnakla yazılan tırnak
ve satır sonu olabilir. Kayıtlar LF veya CRLF ile ayrılır. Son sütunda
−10⁹ ile 10⁹ arasında tam sayı beklenir. Çıktı `2,7,-5,12` sırasıyla
adet, toplam, en küçük ve en büyük değerdir.

## 4. Tek istekli HTTP

[HTTP modülü](../../ornekler/atolye/http.kem) isteği kurar, sunucuda
yolu seçer ve istemcide dönen gövdenin bayt sayısını doğrular.
[Python taşıyıcısı](../../ornekler/atolye/yerel.py) yalnız 127.0.0.1 kullanır.
İlk uçbirimde port 0 ver. Yazdırılan serbest portu ikinci uçbirimde 30
saniye içinde kullan. Örnekteki 45123 değerini gördüğün sayıyla değiştir.

```sh
python3 -B ornekler/atolye/yerel.py build/atolye sun 0
```

```sh
python3 -B ornekler/atolye/yerel.py build/atolye al 45123 /durum
```

Yanıt `hazır`. Kök yol `Merhaba Dünya` döner. Sunucu bir bağlantıdan
sonra kapanır. Örnek gövdesiz GET ve sabit uzunluklu, en çok 65536 baytlık
tek ileti içindir. İstemci HTTP/1.0 200 OK ve Content-Length bekler.
TLS, yönlendirme, kalıcı bağlantı ve parçalı aktarım yoktur.

## 5. Günlükten bir depo kur

```sh
printf '' >> build/ornek234.log
build/atolye gunluk build/ornek234.log $'koy renk mavi\nal renk'
build/atolye gunluk build/ornek234.log $'al renk\nsil renk\nal renk'
```

[Depo](../../ornekler/atolye/depo.kem) var olan günlüğü yeniden okur.
İkinci çağrı önce `mavi`, sonra `-` verir. Her alan tek sözcüktür.
`-` yokluk işaretidir. Yalnız değişiklikler yazılır. Bellek içi deneme
için aynı komut metnini `depo` alt komutuna ver. Yarım kayıtla biten
günlükte yeni yazma reddedilir. Tek yazıcı ve 1 MiB günlük sınırı vardır.
Güç kesintisine karşı atomiklik veya fsync güvencesi yoktur.

## 6. Metni sıkıştır ve geri aç

```sh
printf 'çççççç\n' | build/atolye sik --dosya - | build/atolye coz --dosya -
```

[Koşu uzunluğu kodlaması](../../ornekler/atolye/dizi.kem) bir sayının
ardından iki nokta ve tek Unicode kod noktası yazar. Altı ç harfi
`6:ç` olur. Ardışık tekrarlar seyrekse metin büyür. Çözücü en çok
1 MiB üretir. İki komut da çıktıya fazladan satır sonu eklemez.

## 7. İfade yorumla

```sh
build/atolye ifade '-(3-6)*2'
```

[Okur](../../ornekler/atolye/ifade.kem) tekli işaret, parantez ve dört
işlemi destekler. Bu ifade 6 eder. Bölme sıfıra doğru kesilir. Ara
sonuçlar dahil mutlak değer en çok 10⁹, özyineleme derinliği en çok 64.

## 8. Satranç hamlelerini listele

```sh
build/atolye hamle '7k/8/8/8/8/8/8/K7 w - -'
```

[Hamle üreticisi](../../ornekler/atolye/hamle.kem) her adayı tahtada
deneyip şahın tehdit altında kalıp kalmadığını sınar. Örnekte
`a1a2 a1b2 a1b1` döner. Rok, geçerken alma ve dört terfi hesaba
katılır. [FEN okuyucusu](../../test/ornekler/programlar/satranc/tahta.kem)
dört veya altı alan alır. Geçerli oyun konumu ver. Sayaçlar, geçmiş
hamlelerin mümkünlüğü ve beraberlik kuralları denetlenmez.

## 9. Işın izle

```sh
build/atolye isin 128 > build/kureler.pgm
```

[Çizici](../../ornekler/atolye/isin.kem) her piksel merkezinden paralel
bir ışın çıkarır. İki kürenin kesişimlerinden en yakınını seçer. Yüzey
normali ışığa döndükçe piksel açılır. Kenarı 2–256 piksel arasındaki
kare görüntü, düz metin PGM (P2) olarak çıkar.

## 10. Birim dönüştür

```sh
build/atolye birim '98 F C'
```

[Dönüştürücü](../../ornekler/atolye/birim.kem) sonucu `110/3 C` olarak
verir. Kesri Öklid algoritmasıyla sadeleştirir. Ölçü grupları mm/cm/m/km,
s/dk/sa ve C/F. Girdi tam sayıdır ve mutlak değeri en çok 10⁹ olabilir.

## Kendin sına

```sh
make -f Makefile -f tests/drivers/mk/234-ornek.mk calistir_ornek234
python3 -B tests/ornek234/boz.py
python3 -B tests/ornek234/olc.py
```

[Birim sınamaları](../../tests/ornek234/birim.kem) ile
[Python kâhinlerini](../../tests/ornek234/kahin.py) karşılaştır.
[Ölçüm notlarında](../../docs/drivers/codex234_bulgular.md) sürelerin
kapsamı ve kalan sınırlamalar var.
