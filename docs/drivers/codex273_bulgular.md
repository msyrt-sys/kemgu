# Dalga 273 · Büyük yerel HTML ve ARM64 okuma

1 MiB yerel HTML'de başlık, bağlantı, liste ve tablo iki masaüstünde de çalıştı.
ARM64'te 1 MiB üstü PNG ve içerik araması olağan FAT imlecine dönebiliyor.
İki konukta da 74/74 olay geçti. Bunların 46'sı kitaplık sayfası açıyor.
Örnek sayfa 2.797.232 bayt ek yer tuttu. Kaydırmada artmadı, kapanışta geri verildi.
x86_64 üretim ELF'i 1.556.824 bayt. Ham ARM64 akış ve kayıt sınırı değişmedi.

## 1. Dosya akışı

Taban h0/k121. ARM64'te `afd_akis` kip 1 için gerçek boyu buluyor.
Tek ayırma 4.096 bayt başlıkla bütün dosyayı kapsıyor. Veri 1 MiB'ı
aşarsa ayırmadan önce -12 geliyor. Daha küçük istek -27 döndürüyor.
PC akışının üst sınırı 64 MiB. Tabanda aynı 800×450 PNG, ARM64'te
hata kutusu açtı. [C273-001](codex273_yamalar/C273-001.md) örneği
ve çekirdek için öneriyi içeriyor.

Görüntüleyici ve içerik araması önce okuma akışını deniyor. Yalnız
1 MiB üstünde -12 gelirse boyu yeniden denetleyip aynı tanımlayıcıyı
başa alıyorlar. Aramada dosya başına 1 MiB yerine 4 MiB, tarama başına
yine 8 MiB sınırı var. Pozitif kısa okumalar birikiyor. Ş'nin ilk
baytı 1 MiB'ın sonuna kondu, arama iki parçadan Şafak sözcüğünü buldu.
PNG'nin son baytı çıkarıldığında hata kutusu açıldı.

Bu yol aynı boyda eşzamanlı değişime karşı anlık kopya sağlamıyor.
Çekirdek, kip 2 ile yazma, pano ve iki akış isteyen F5 kopyası kapsam
dışında kaldı. 1 MiB üstü kayıt için mimari eşliği sağlanmadı.

## 2. Büyük sayfa

65.536 bayta kadar eski metin tarayıcısı çalışıyor. Üstünde 1.048.576
bayta kadar eskiden yalnız düz metin vardı. Yerel dosya en çok 16 KiB
parçalarla doğrudan hedef diziye okunuyor. Ayrıştırma okuma bitince
başlıyor. İlk bağlantının tırnaklı hedefi iki okuma arasına düşüyor.
h1–h6, href, id, madde işaretleri, sıra numaraları ve tablo hücre
ayraçları var. Yorumlar ve script, style, title içeriği görünmüyor.
Altı yaygın varlık çözülüyor. Tam HTML veya CSS desteği yok.

Sadece görünür satırlarda UTF-8 glifleri üretiliyor. Ctrl+S için özgün
baytlar, arama için katlanmış boşluklarla UTF-8 metin ve her 32 satır
için bir dizin kaydı tutuluyor. Bu nedenle toplam bellek dosya boyuna
da bağlı. Dalga 268 özgün kopyayı FAT'tan okuyup bire bir karşılaştırıyor
ve HTML için en az dosya boyu kadar ek yer arıyor.

Bağlantı ve kimlikler özgün baytlara konum ve uzunlukla başvuruyor.
16.384 biçim geçişi aşılırsa başlık uyarı veriyor, son kayıt nötr
oluyor ve devamı aranabilir metin kalıyor. [C273-002](codex273_yamalar/C273-002.md)
son bağlantının kapanışını ele alıyor. Numaralandırma 16 düzeye kadar.
Kapanışsız 20.000 maddede çıktı girdiyi geçmesin diye yer daraldığında
kısa işaret kullanılıyor.

## 3. Gezinme

Tab ve Shift+Tab bağlantıyı seçiyor. Enter veya fare, yerel adres
çözümünden sonra hedef bölüme gidiyor. Aynı dosyada açık kopya
kullanılıyor. Geri ve ileri için kaydırma konumu saklanıyor. Ctrl+L
ile yalın dosya adresi yeniden girildiğinde disk yeniden okunuyor.
Eksik hedef ve başarısız arama ayrı iletilerle sınandı. Ctrl+F ve F3
ile son Türkçe sözcük bulundu. HTTP ve grafik görünümün gövde sınırı
değişmedi.

## 4. Açılış, kaydırma ve bellek

Her makinede tek sanal işlemci, QEMU TCG, 1280×800, tr-q, yeni FAT.
Dalga 207 eklentisi olay sınırları arasında masaüstü ELF'indeki
komutları sayıyor. Sayılar çekirdek maliyetini ve konak süresini
göstermiyor. Son koşuda 1 MiB belge için ölçülen değerler aşağıda.

| Olay | ARM64 komut | x86_64 komut |
|---|---:|---:|
| Aç | 88.595.754 | 90.653.036 |
| PgDn | 4.014.323 | 4.367.173 |
| End | 3.905.576 | 4.234.941 |
| Çapa | 3.941.806 | 4.274.558 |
| Geri | 3.790.921 | 4.094.766 |
| İleri | 3.923.822 | 4.254.161 |
| Son sözcüğü ara | 65.690.770 | 70.316.770 |

Dalga 248 sayacı tepe için öbeğin ulaştığı üst adresi, dolu alan için
serbest liste çıkarıldıktan sonraki baytları veriyor. Başlıklar ve
hizalama dahil. Tablodaki tepe 74 olayın tamamını kapsıyor.

| Bayt | ARM64 | x86_64 |
|---|---:|---:|
| İlk ve son pencere kapandıktan sonra | 991.696 | 1.155.536 |
| HTML ek, açılış = PgDn = End | 2.797.232 | 2.797.232 |
| Öbek tepesi | 4.669.568 | 4.833.408 |
| Üretim ELF | 1.370.560 | 1.556.824 |

PC tabanı 1.552.440 bayt. Artış 4.384 bayt, görev payı 3.616 bayt,
imaj payı 16.040 bayt. Büyük terminal kaydının yinelenen yazımlarını
birleştirdim. Grafik okuyucuda paket alanlarını ayrı ayrı taşımak
yerine tek dizi yuvasında tuttum. Ölçüm kodu eklenmiş geçici PC ELF'i
1.573.192 bayt ve üretim imajına girmiyor.

## 5. Başvuru kitaplığı

`belgeler/kitaplik/*.html` altındaki 46 sayfa iki konukta da ayrı
pencerelerde açıldı. Her sayfada adres, başlık, kaynak boyu, harf ve
bağlantı sayısı denetlendi. Beklenti Dalga 264'ün Python HTMLParser
okuyucusundan geliyor. Her sayfanın ayrı sonuç ve bellek kaydı var.
Eklentinin 64 aralık sınırı nedeniyle kitaplık komut sayısı toplu
ölçüldü. ARM64 1.136.464.481, x86_64 1.252.994.421 komut.

## 6. Yeniden çalıştırma

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_html273
KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1 /home/msyrt/sinirli.sh python3 -B tests/html273/boz.py
```

Çekirdek önkoşulları ve PC hazırlığı ayrı. 60 saniye sınırı iki ELF
derlemesiyle sıralı konuk koşularını kapsıyor. Son soğuk deney 43,91 sn.
Her konuk tek kabuk başlangıcı, sıralı olaylar, tam bellek dizisi ve
tek bitiş vermeli. Kapanış, tepe, belge alanı ve kaydırma koşulları
ölçüm üzerinde ayrı ayrı bozuluyor. Kaynak bozmaları geçici ARM64
ELF'inde çalışıyor. Yalnız beklenen ret dizisi kabul ediliyor.

## Ek havuz · İki iyileştirme turu

İlk eşdeğer 70 olayda en pahalı üç tekil işlem seçildi. Kitaplık
46 açılışın toplamı olduğundan sıralamaya girmedi. Üçüncü turun
ardından küçük etkili deneme geri alındı ve dört sınır olayı eklendi.

| İşlem | İlk | İkinci | Üçüncü deneme | Teslim |
|---|---:|---:|---:|---:|
| ARM içerik | 155.136.863 | 94.319.618 | 79.639.580 | 79.638.803 |
| ARM aç | 124.167.440 | 104.136.568 | 88.601.038 | 88.595.754 |
| ARM fare | 99.145.088 | 4.106.616 | 4.005.269 | 4.096.824 |
| PC içerik | 172.275.149 | 103.069.373 | 84.194.898 | 84.196.065 |
| PC aç | 131.837.569 | 108.165.151 | 91.258.471 | 90.653.036 |
| PC fare | 106.125.390 | 4.435.919 | 4.332.872 | 4.429.270 |

İkinci turda olası ilk harfi eleme, hedef diziye okuma ve aynı
sayfayı yeniden kullanma var. HTML ek alanı 3.125.040 bayttan
2.797.232 bayta düştü. Üçüncü turda ASCII büyük harf katlaması
daraltıldı, kesintisiz UTF-8 aralıkları toplu eklendi ve satır
sonu taramasının üst sınırı döngü dışına alındı.

Glifler arasında son biçimi saklamak %3 altı kaldı, geri alındı.
Ayrı 7.000 bağlantılı ARM64 örneğinde etiket kümesini her seferinde
tarama yerine doğrudan karşılaştırma ile açılış 196.407.924 komuttan
29.602.790 komuta düştü. Bu örnek taşmayı sınayan 8.192 bağlantılı
son olaydan ayrı.

Derleyici kusuru gözlenmedi. Kapı sonuçları ve koşum sınırları
[ilerleme notunda](../../otomasyon/chatgpt/codex273_ilerleme.md).
