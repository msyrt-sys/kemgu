# Okuyucu T2

[Okuyucu](../test/kullanici/tarayici) küçük HTML belgelerini JavaScript
çalıştırmadan gösterir. Kurulu masaüstünün varsayılan menüsünde Okuyucu'yu
açın. Özel menü kullanıyorsanız bir satıra `okuyucu` yazın. Ctrl+L ile
adresi girin. Alt+Sol ve Alt+Sağ geçmişte gezinir. Bağlantıyı tıklayın
veya Yukarı, Aşağı ve tekerlekle sayfayı kaydırın.

![Yerel test sayfası](../docs/drivers/dalga56_ekranlar/14_masa.png)

## Adresten piksele

1. `indir --sayfa` HTTP(S) adresini normalleştirir. GET hedefi parçayı
   içermez. Göreli Location son URL üzerinden çözülür. HTTPS'ten HTTP'ye
   yönlendirme reddedilir. Mevcut TLS istemcisi güven deposundan zinciri ve
   sunucu adını doğrular. Hata sayfa gövdesi yerine durum satırında görünür.
   Adresi ve yanıtı alan masaüstü daha önceki belgeyi bırakır.
2. HTTP/1.1 yanıtında uzunluk, chunked veya bağlantı sonu ile sınırlanan
   gövde okunur. Sıkıştırılmış ve açılmış veriye ayrı ayrı 64 KiB tavanı
   uygulanır. Content-Type yoksa HTML varsayılır. Açık tür text/html
   olmalıdır. UTF-8 ve ASCII kabul edilir. ASCII dışı bayt bildirilmiş
   ASCII'yi geçersiz kılar. Bozuk UTF-8 [T1](Tarayici_T1.md) gibi U+FFFD
   olur. Başka kodlamada veya türde uyarı gösterilir.
3. HTML tarayıcısı style gövdelerini biriktirir. Betik ve yorum
   içindeki sözde etiketler stil oluşturmaz. T1 DOM ve hesaplanmış stil
   listesinden `agac` görünür kutuları ön sırayla üretir. Gizli bir
   öğenin çocukları da atlanır. Blok kardeşleri olan satır içi kümeler
   anonim blok alır. Kaynak indisi -1 olan bu blokların kenarı yoktur.
4. `blok` kenarları üst, sağ, alt, sol sırasına açar. Genişlik içerik
   genişliğidir. Yüzde, ebeveynin iç genişliğinden aşağı yuvarlanır.
   İki yatay auto pay eşit bölüşür. Kardeşler arasında komşu dikey
   payların büyüğü kullanılır. Negatif pay sıfıra kırpılır ve tanı eklenir.
5. `yerles` satır içinde normal boşlukları birleştirir. Normal kipte
   sığmayan sözcük yeni satıra gider, tek başına sığmazsa harflerine
   bölünür. pre boşlukları ve satır sonlarını korur. nowrap ile pre
   sağdan kırpılır. Hizalama satır bittiğinde yapılır. Glif genişliği
   punto değerinin yukarı yuvarlanmış yarısıdır. Kalın metin satır
   yüksekliğine bir piksel ekler. Sonuçta zemin, satır ve harf listeleri
   bulunur. Harfler tıklama için bağlantının DOM indisini taşır.
6. `goruntu` yalnız görünür pencereyi doldurur. `boya` kesişen zeminleri,
   kenarlıkları ve harfleri Dalga 58 yüzeyine yazar. Yazı tipi depodaki
   8×16 PSF'dir. Eksik glif için soru işareti kullanılır. Pencere
   birleştiricisi yalnız kesişen satır parçalarını kopyalar.
   Sayfa bölgesi girdi baytlarını, plan bölgesi stilleri, geometrileri,
   bağlantıları ve yazı tipini tutar. Genişlik değişince plan yenilenir.
   Metin tarayıcı ayrı bir uygulama olarak kullanılabilir.

## Sınırlar

Ortak bayt, URL ve ayrıştırma sınırları [T1 tablosunda](Tarayici_T1.md).
Aşağıdaki değerler [butce.kem](../test/kullanici/tarayici/butce.kem)
ile denetlenir. Masaüstünün 8 MiB kullanıcı yığını diğer pencerelerle
paylaşıldığı için belgeye aktarımdan daha küçük sınır uygulanır.

| Sabit | Sınır | Birim |
|---|---:|---|
| EN | 4096 | Yerleşim genişliği, piksel |
| BOY | 65536 | Sayfa yüksekliği, piksel |
| PUNTO | 64 | Yazı yüksekliği, piksel |
| GLIF | 32768 | Plandaki glif sayısı |
| PENCERE_BAYT | 4096 | Masaüstü sayfa baytı |
| PENCERE_ETIKET | 96 | Girdideki küçük işareti sayısı |
| PENCERE_CSS | 512 | Gömülü CSS baytı |
| TUVAL_EN | 536 | Görünür içerik genişliği, piksel |
| TUVAL_BOY | 256 | Görünür içerik yüksekliği, piksel |
| YON_SINIR | 5 | Takip edilen yönlendirme |
| WEB_GECMIS | 16 | Pencere başına adres |

## Tablolar

En çok görünen hücreye sahip satır sütun sayısını belirler. i numaralı
sütun, iç genişliğin i ile çarpımının sütun sayısına tam bölündüğü
konumda başlar. Artan pikseller sütunlara dağılır. Bir sonraki satır
en yüksek hücrenin altından başlar. colspan, rowspan ve içeriğe göre
otomatik genişlik yoktur.

## Alternatif metin ve kod

img için yalnız alt özniteliği yazılır. Eksik veya boş alt metin
glif üretmez. Bağlantının içindeki alternatif metin tıklanabilir.
pre ve code aynı eş aralıklı PSF yazı tipini kullanır. pre içindeki
boşluklar ve satır sonları korunur.

## Bilinen eksikler

- Tam CSS biçimlendirmesi yoktur. inline-block yalnız doğrudan metin ve
  sabit genişlik için alan ayırır. Komşu blokların payları birleşir,
  iç içe blokların payları birleşmez. Kenar çizgisi düz ve yazı rengindedir.
  Liste stilleri none veya madde imiyle gösterilir.
- Harici stil, satır içi style özniteliği, resim indirme, orantılı
  yazı, iki yönlü metin, form ve betikler desteklenmez. URL alt kümesi
  boşluksuz ASCII'dir. Sayfa içi parça konumuna atlama yoktur.
- Ekran büyüdüğünde tuval sınırının ötesi kullanılmaz. Kaydırma dikeydir.
  Çizim görünmeyen glifleri atlar, her kaydırmada planın tamamını tarar.
  Ctrl+F ve Ctrl+S yalnız Metin tarayıcıda kullanılabilir.

## Doğrulama

Önce `make -j8 build/kemgu build/codegen build/kdl_runtime.o build/kdl_runtime_mmio.o`,
ardından `make -f tests/drivers/Makefile.drivers test-dalga60` çalıştırın.
`dalga60-kutu`, `dalga60-yerlesim` ve `dalga60-ag` iki derleyicinin
çıktılarını karşılaştırır. Kutu ve geometri TSV dosyalarını aynı dizindeki
Python üreteçleri standart çıktıya yazar. `dalga60-ekran` iki farklı
belgenin piksellerini ve Python beklentisini gerçek QMP screendump ile
karşılaştırır. PNG belgeleri bu karşılaştırmada okunmaz. `dalga60-getir`
ve `dalga60-masa` geçici imaj ve yalnız 127.0.0.1 sunucuları kullanır.
Her iki TLS zinciri geçicidir. Yalnız biri konuğa güvenilir kök olarak
yüklenir. `dalga60-envanter` iki lexer ile sıfır tavanı denetler.

## Sentetik sayfa ölçümü

Spark konağında `taskset -c 10 make -f tests/drivers/Makefile.drivers dalga60-olcum`.
Bu ölçümde 50.000 HTML baytı, 1.000 paragraf, 30.000 harf ve
20.000 piksel sayfa yüksekliği var. Masaüstü sınırı bu konak deneyine
uygulanmaz. Her aşama ayrı süreçte beş kez ölçüldü. Süre,
CLOCK_MONOTONIC ile girdi üretiminden belirtilen aşamanın sonuna
kadar geçen sürenin ortancasıdır. Bellek, GNU time ile ölçülen en yüksek
süreç RSS değeridir. Derleme süreye dahil değildir.

| Son aşama | C (ms) | Self-host (ms) | C (KiB) | Self-host (KiB) |
|---|---:|---:|---:|---:|
| Hesaplanmış stil | 55,89 | 56,40 | 14.112 | 14.116 |
| Yerleşim | 68,90 | 69,77 | 16.864 | 16.996 |
| İlk görünümün çizimi | 71,34 | 72,80 | 17.632 | 17.636 |

Çizim 536×256 piksellik gerçek bir bellek yüzeyine yapılır.
Görünür 390 harf ve 9.282 mavi piksel her tekrarda denetlenir.
Çizim süresine PSF çözümü dahil. Aşamalar birikimlidir, farkları
tek başına aşama süresi olarak yorumlanmamalıdır.
