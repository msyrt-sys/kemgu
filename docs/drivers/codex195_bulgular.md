# Dalga 195 · Kitaplık ölçümü

## Sonuç

Altı işten geniş üs, aynı çıktıyı veren C karşılığının %80'ini geçti.
Düz JSON dizgisi ve sabit sınıf araması hızlandı. Süzmedeki kazanım
yalnız yerel olarak üretilen seçmeli modülde. UTF-8 denemeleri geri alındı.

[Ölçüm](../../tests/hiz195/olc.py) komutu `python3 -B tests/hiz195/olc.py`.
ARM64, CPU 19, Clang -O3, yük ortalamaları 22,39 / 22,21 / 22,93.
Her sütun yedi ayrı sürecin ortancasıdır. Sıra her tur döner.
Aynı derleyici, çalışma zamanı ve girdilerle 4f71b93e6 tabanı ve
çalışma ağacı ölçüldü. Süreler çağrı başına nanosaniye. Son sütun
100 × C süresi / yeni süre. Daha yüksek oran daha iyi.

| İş | C | Taban | Yeni | Hızlanma | C hızının yüzdesi |
|---|---:|---:|---:|---:|---:|
| JSON, 8192 ASCII baytı | 1.006 | 12.211 | 7.421 | 1,65× | 13,6 |
| Tek bayt, 187 arama girişi | 224,8 | 2.985,3 | 3.000,1 | 1,00× | 7,5 |
| Tek bayt, genel metin.say | 202,2 | 2.941,3 | 2.846,3 | 1,03× | 7,1 |
| Sabit sınıf, Z ve iki rakam | 551,3 | 9.172,9 | 4.161,7 | 2,20× | 13,2 |
| UTF-8, 65.537 ASCII kod noktası | 52.949 | 79.143,6 | 80.790,5 | 0,98× | 65,5 |
| Süzme, 1.048.576 tam32 | 698.853,5 | 1.894.784,2 | 1.124.990,6 | 1,68× | 62,1 |
| İkili64, geniş üs, JSON biçimi | 1.652,2 | 963,3 | 316,7 | 3,04× | 521,7 |

Aynı kalan iki gövdede de süre değişti. 187'nin sayacında %0,5 ve
UTF-8'de %2,1 daha uzun sürenin nedeni bu ölçümle ayrıştırılamıyor.
Yük altındaki küçük farklar için gerileme olmadığı iddia edilemez.

### Karşılaştırmanın sınırı

[Konak programı](../../tests/hiz195/olc.c) 185'in saati ve dizi
girdileriyle 187'nin çağrılarını kullanır. 185'in JSON deneyi denetleyip
metni kopyalıyordu. 187 yeniden yazıp başına sonuç etiketi de ekliyordu.
Her ikisi de çıktı üretiyordu. Yeni C yolu 187 ile aynı etiketli dizgiyi
üretiyor ve tümünü karşılaştırıyor. C yalnız ölçülen girdi dilini kabul
eder. Örneğin sınıf aramasında baştaki bayt ve iki rakamı denetleyip
konumu metin olarak döndürür. KEMGU genel desen derlemesini de yapar.
UTF-8 ve süzmede önce tüm dizi karşılaştırılır, her ölçümde uzunluk
denetlenir. Her iki tarafta aynı bölge ayırıcısı kullanılır.

Geniş üste 187'nin C tarafı sabit 17 rakam yazıyordu. JSON biçimi için
C çalışma zamanının 15–17 rakamlı gidiş dönüş kuralı kullanıldı. Bu iş
skaler. 256 değer için çıktı dizesi de aynıdır. Ayrı en kısa biçim
deneyinde KEMGU 986,2 → 307,6 ns. Bu biçim için C oranı hesaplanmadı.

## Süre ve komutların dağılımı

- **JSON.** Tam bir düz dizgide 16'lı bloklar doğrudan denetlenir. Tırnak,
  kaçış, denetim baytı veya ASCII dışı okuma eski ayrıştırıcıya gider.
  Düz yazımda her baytı eklemek yerine açılış tırnağını taşıyan metin
  kullanılır. Kaçış sonrasında da dizindeki temiz bloklar topluca geçilir.
  Kaçışlı 8 KiB örnekte 2.277.749 LLVM komutu 862.849'a indi. Birden fazla
  tarama ve kopya devam ediyor. Tam sayı 18 rakama kadar birikmiş değerden
  döner, ondalık için 15 rakam sınırı değişmedi.
- **Sayma.** Genel giriş dört grupta tek yatay toplam yapar. 187'nin iç
  sayacında bu zaten vardı. Hazır dizi üzerinde C 94,4 ns, KEMGU 139,3 ns.
  Aynı boyda yalnız `metin_baytlari` 2.485 ns. Çalışma zamanı sonlandırıcıyı
  bayt bayt arayıp yeni diziye kopyalıyor. Bu ayrı süreler toplanamaz.
  `vektor_bit_say` ile 16'lı kuyrukta makine kodu 28 bayt büyüdü ve
  ek maske dönüştürme gerekti. Değişiklik geri alındı.
- **Sabit sınıf.** İlk komutu sabit ASCII baytı olan, başa bağlı olmayan
  desende iki yarının eşleşme maskeleri birleştirilir. Canlı durum yokken
  adaysız 64 bayt geçilir. Başlangıç konumunda veya taşan canlı durumda
  skaler Shift-And korunur. Hazır dizinin kurulması ve desen derlemesi sürer.
- **UTF-8.** Her sonuç kod noktası için uzunluğu ilerleten bir ekleme
  gerekir. Ayrılan kapasite yazılabilir uzunluk sağlamaz. 16 şeridi
  genişletip sabit veya değişken indisle eklemek ve dörtlü döngü
  tabanı geçmedi. Hatalı devam baytının nasıl tüketildiği korunuyor.
- **Süzme.** Dört bitlik maske 15 ise dört öğe doğrudan eklenir.
  Diğer maskelerde düşük bitten yüksek bite sırayla yazılır. Girdi
  değiştirilmez. Sonuç dizisine her geçen öğe için ekleme maliyeti kalır.
- **Geniş üs.** [Üreteç](../../tests/hiz195/kuvvet.py) 2 ve 5'in 128'in
  katı kuvvetlerinden 15 adet 36 basamaklı önek çıkarır. Geri kalan üs
  en çok 127. İlk aşağı yuvarlamanın bağıl hatası 10⁻³⁵'ten küçük.
  Beş gözeye indirirken en az 36 basamaklık yer değeri korunur. Kalan
  en çok 11 çarpımın kırpmalarıyla toplam bağıl hata 10⁻³³'ün altında.
  Son değer 10⁴⁵'ten küçük olduğundan önceki 10¹² elde sınırı geçerlidir.
  Kararsız kalıntı ve uyuşmayan ölçeklerde tam çarpıma dönülür.
  187'nin 115.100 sayı denetimi de geçti.

## Eşlik ve bozmalar

`make -j2 -f Makefile -f tests/drivers/mk/195-hiz.mk calistir_hiz195`
yerel taban nesnesini kullanır. 24 saniye. [İki sürüm](../../tests/hiz195/eslik.c)
ayrı bölgelerde aynı baytları işler. 502.500 girdinin her birinde altı
işin sonuçları eşleşti. JSON'da 297.850 kabul, 204.650 hata görüldü.
Boylar 0..200, her boy 2.500 tur. On altının katlarının iki yanında ve
üzerinde tırnak, ters bölü, vekil, kesik ve bozuk UTF-8 örnekleri var.
Ek koşumda 187'nin üreticileriyle 150.280 JSON ve 20.000 desen de eşleşti.

[Kapı](../../tests/hiz195/kapi.py) temel blokların yürütülme sayısını
LLVM komut adediyle ağırlıklandırır. Çalışma zamanı ve ölçüm çağrıları
bu sayının dışında. On ayrı derlenebilir bozmada yalnız beklenen çıktı
farkı kabul edildi. Sınırda canlı durum, maskenin üst yarısı, denetim
baytı, kaçış sonrası kopya, 18. rakam, sayım, UTF-8, süzme, üs ve
25 bitlik grup hesabı bu kapsamda.

## Seçmeli modüller ve kalan sınırlar

`python3 -B tests/hiz195/secmeli.py` iki modülü ayrı bir build dizinine
kurar. 32 bit karma yedi bit döndürülür. Başlangıç grubu artık en büyük
kapasitenin tamamına erişir. 20.480 hesap Python ile karşılaştırıldı.
En büyük boyda 4.096 anahtarın 1.000'i eski sınırın üzerine çıktı.
Büyük tabloyu ayırmadan ilk indis işlevi ölçüldü. Gerçek ithalatla 17
yuvalı dolu tablo, silme ve güncelleme, 8.193 öğede görevli eşleme,
indirgeme ve süzme için 20.850 değer doğrulandı.

Kalıcı kurulum yapılmadı. Görevdeki kitaplık listesi iki şablonu,
yeni genel modülleri ve sözleşme aracının yenileyeceği
`belgeler/stdlib/README.md` dosyasını kapsamıyor. Ayrıca paralel
modülün düz bağlama maliyeti sınırı aşıyor.

**C195-001.** [Boy deneyi](../../tests/hiz195/boy.py) boş main ile
aynı programa tek ithalat eklenmiş sürümü karşılaştırır.
`kullan paralel::*;` ile `build/kemgu --llvm` çıktısında dört dış
lambda simgesi kalır. Clang -O3 ile 67.696 → 96.409 bayt. Matris ve
sıralama gövdeleri de tutuluyor. `-ffunction-sections -fdata-sections -Wl,--gc-sections`
ile 67.678 → 67.678. Yerel seçmeli tüketici bu bayraklarla bağlanır.
JSON, regex, metin, dizi ve gruplu için her iki bağlamada da fark sıfır.

**C195-002.** `vektor_tablo` kullanılmadı. [Dalga 194](codex194_bulgular.md)
boşluk süzmede C hızının %114,5'ini ölçmüştü. O deney bayt dizisi ve
hazır çıktı tamponu kullanıyor. Bu oran tam32 süzmesine aktarılamaz.
x86_64 için SSSE3 gereksinimi sürüyor.

**C195-003.** Özgün 185 kapısında Clang -O3 iç `serit185` simgesini
kaldırıyor. Ayrıca eski sayaç `kdl.alk` ve `kdl.yazk` çağrılarını
kaçırıyor. `python3 -B tests/hiz195/incele185.py` yalnız geçici kopyada
işlevi dışa açıp iki çağrı kalıbını genişletir. Bütün eşikler aynı
kalır. Bu koşum geçti, özgün kapı kırmızı kaldı.
