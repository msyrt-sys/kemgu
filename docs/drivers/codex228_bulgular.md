# Dalga 228 · Hesap kitaplığı
Beş modülde 20 yeni işlev, 942 Python karşılaştırması ve 20 yakalanan bozma var.
İkinci turda blok çarpım 1,18 kat, Cholesky 2,81 kat, 4093 çiftlik FFT 1,25 kat hızlandı.
Üçüncü turdaki üç deneme %3 ölçütünü geçmedi ve geri alındı.
384 boyda LU, Cholesky ve çözme iki işçiyle hızlandı. Tek işçili OpenBLAS daha hızlı.
Doğrudan DFT deneyinde en büyük mutlak bileşen farkı 6,44×10⁻¹³ altında kaldı.

## Arayüz ve örnekler

[Çağrı kılavuzu](../../belgeler/stdlib/Cagrilar.md) her işlevi çalışan
örneğinin satırına bağlar. [Sözleşmeler](../../belgeler/stdlib/README.md)
imza, maliyet ve hata kodlarını verir. Yeni işlevler girdiyi değiştirmeden
`sonuç` döndürür. Başarısızlıkta 1 biçim, 2 sayısal alan veya aralık
hatasıdır. Büyük sayıdaki özel kodlar aşağıdadır.

### 1. Yoğun matrisler

[Örnekte](../../test/stdlib/test_seyrek.kem) satır öncelikli
`[4,2,2,5]` ve sağ taraf `[6,7]` için çözüm `[1,1]` olur.
`mat_blok_carp` için önbellek bütçesi bayttır. Sağ panelin derinliği
en az bir, en çok iç boyut olmak üzere bütçe / (16 × sütun) alınır.
Sekiz sütunluk her şeridi iki komşu satır paylaşır. Kalan satır veya
sütunlar dolgu okumaz. Çarpım terimlerinin sırası korunur.

`mat_lu` her n² öğelik blok için n² birleşik L/U öğesi ve k adımında
k ile takas edilen n adet sıfır tabanlı satır indisi verir. İndisler
kesirli64 içinde tamdır. L köşegeni örtük birdir. `mat_coz` her blok
için bir sağ taraf alır. Kısmi pivotlamada tam sıfır pivot hatadır.
Kötü koşullu sistem için ileri hata garantisi yoktur. `mat_cholesky`
tam simetri ve pozitif pivot ister, üst üçgeni sıfırlar.

Yeni kesirli64 ailesi CSR ile aynı `stdlib::seyrek` modülündedir.
Belge üreticisi test dosyasını modül adına göre seçer ve var olan
`test_matris.kem` değişiklik kapsamına girmiyordu. Mevcut tam32
`matris` ve `paralel` yolları ayrıca ölçüldü. Kesirli işlemlerde
`paralel` doğruysa çarpım satırları, diğer işlemler bağımsız sistemleri
ikiye böler. Tek sistemin ayrışımı seridir. İşçi kurulamazsa çağıran
tamamlar. `stdlib::paralel` içindeki görev düzeniyle aynı biçimde işçi
yalnız ana görevde ayrılan kendi kopyasına yazar. Kopya, başlatma ve
katılma süresi dahildir. İki işçi isteği, iki çekirdeğin eşzamanlı
çalışacağı garantisini vermez.

### 2. FFT

[Örnek](../../test/stdlib/test_fft.kem) gerçek iki değeri dönüştürür
ve ters dönüşümle geri alır. Karmaşık dizide her çift gerçek, sanal
sırasındadır. İleri üs eksi, ters üs artı ve ters ölçek 1/n.
Gerçek girişin tam tayfı döner. İkinin kuvvetlerinde bit terslemeli
kelebek, diğer uzunluklarda en az 2n−1 uzunluklu ikili evrişim ve
Bluestein kullanılır. Uzunluk 1..2²⁸ örnekle sınırlı, büyük dönüşümlerde
ayrıca yeterli bellek gerekir.

Kabul sınırı her bileşende |ölçülen − beklenen| ≤
2×10⁻¹⁰ × max(1, |beklenen|). Python doğrudan DFT, bileşenleri
[−1,1] aralığında üretilen 18 boyda (1–1024) iki yönü ve gerçek girişi
denetledi. En büyük fark 6,43041×10⁻¹³ oldu. NumPy ile 4093 ve 4096
boyları da aynı sınırda geçti. Bu, tüm büyüklükler için hata ispatı
değildir. Sonlu olmayan sonuçlar reddedilir.

### 3. Görüntü ve ses

[Görüntü](../../test/stdlib/test_goruntu.kem) kanalları 0..255
aralığında tam32 değerleridir. 3×3 kutu ve Sobel kenar piksellerini
tekrarlar. Kutu en yakına yuvarlar. Sobel iki mutlak gradyanı toplar
ve 255 ile sınırlar. Ölçekleme her eksende hedef indisi × kaynak
boyu / hedef boyunun tabanını kullanır. RGB sırası ve 299, 587, 114
ağırlıkları griye dönüşümde geçerlidir.

[Ses](../../test/stdlib/test_ses.kem) tek kanallı PCM16 kullanır.
Karışım doygun toplamdır. Nedensel FIR katsayıları Q15, başlangıç
geçmişi sıfırdır. Doğrusal hız dönüşümü son örneği tutar. Çıktı boyu
tavan(n × çıkış / giriş). Kesirler sıfıra doğru kesilir. Hız azaltırken
örtüşmeyi önleyecek alçak geçiren süzgeci çağıran seçmelidir.

### 4. Büyük tamsayı

**Kriptografi için uygun değildir.** [Örnek](../../test/stdlib/test_buyuk_sayi.kem)
işaretli okuma, yazma, toplama, çarpma ve bölmeyi birlikte gösterir.
Sıfır `[0]`, diğer sayılar ±1 işaretinden sonra düşükten yükseğe
10⁹ tabanlı basamaklardır. Üst basamak sıfır olamaz. ASCII ondalıkta
artı ve eksi isteğe bağlıdır. Bölüm sıfıra doğru kesilir. Hata 1 bozuk
gösterim, 2 sıfıra bölme, 3 boy sınırıdır. En uzun çarpanda en az 64
basamak ve kısa çarpanda uzun boyun yarısından fazla basamak varsa
Karatsuba kullanılır. Öteki durumda okul çarpımı çalışır.

### 5. Seyrek matrisler

[CSR örneği](../../test/stdlib/test_seyrek.kem) boş satır da içerir.
İlk dizi sıfırla başlar, her satırın bitişini tutar ve kayıt sayısıyla
biter. İkinci dizide sütunlar satır içinde kesin artar. Üçüncü dizide
aynı sırada değerler vardır. `csr_carp` p yoğun sağ sütunla çalışır,
p=1 vektördür. `csr_iki_carp` iki CSR girdi alır. İkisi de yoğun
sonuç verdiğinden çıktı için m × p öğe gerekir.

## 6. Kıyas

ARM64 Linux, CPU 18 ve 19, L1 veri önbelleği 64 KiB. Aynı girdilerde
yedi ayrı süreçte en kısa duvar süresi, birim ns. Yalnız çağrı aralığı
ölçüldü. Girdi kurma ve çıktı yazma süre dışında. KEMGU sonuç tahsisi
ve denetimleri içerir. GCC -O3 ve OpenBLAS tek işçi, önceden ayrılmış
bellek ve yerinde ayrışım kullanır. C satırları bloklu çarpım, kısmi
pivotlu LU, alt üçgen güncellemesi ve iki üçgen çözümüdür. OpenBLAS
sütunu DGEMM, DGETRF, DPOTRF ve DGESV çağrılarını gösterir.
Her sütunda çıktı öğeleri bağımsız hesapla karşılaştırıldı.

| İş | Boy | KEMGU tek | İki istek | GCC | OpenBLAS |
|---|---:|---:|---:|---:|---:|
| mat_blok_carp | 192 | 718538 | 652761 | 1137088 | 357493 |
| mat_lu | 2 × 128 | 320053 | 330852 | 223699 | 171394 |
| mat_cholesky | 2 × 128 | 240036 | 355893 | 179331 | 105298 |
| mat_coz | 2 × 128 | 332789 | 320788 | 241268 | 176307 |
| mat_blok_carp | 384 | 5969665 | 6198147 | 9388751 | 2346943 |
| mat_lu | 2 × 384 | 6296133 | 4299642 | 6044610 | 1966699 |
| mat_cholesky | 2 × 384 | 3529344 | 2252591 | 9460160 | 1097343 |
| mat_coz | 2 × 384 | 5946624 | 3365662 | 5867711 | 2134668 |

Aynı tamsayı değerleriyle mevcut `mat_carp` ve `mat_carp_paralel`
192 boyda 292660 ve 293332 ns, 384 boyda 2371248 ve 2896695 ns.
192 boy mevcut paralelleşme eşiğinin altında. Bu süreler kesirli64
ile aynı aritmetiği ölçmez.

| İş | Girdi | İlk ns | Son ns |
|---|---|---:|---:|
| csr_carp | 256 × 256, %5 doluluk, vektör | 9904 | 9840 |
| csr_iki_carp | 256 × 256, iki seyrek girdi | 234211 | 231203 |
| fft_gercek | 4096 | 58161 | 53025 |
| fft_karmasik | 4096 | 58433 | 54241 |
| fft_gercek | 4093 | 579176 | 475446 |
| fft_karmasik | 4093 | 593576 | 465846 |
| rgb_gri | 128 × 128 | 74913 | 66097 |
| bulaniklastir | 128 × 128 | 57009 | 49728 |
| sobel | 128 × 128 | 55072 | 49536 |
| olcekle | 128 → 256, kare | 151986 | 144178 |
| ses_karistir | 16384 çift | 54833 | 47856 |
| ses_suz | 16384 örnek, 32 katsayı | 90385 | 82385 |
| ses_ornekle | 16384 → 32768 | 129857 | 118738 |
| buyuk_oku | 3600 ondalık basamak | 4368 | 3936 |
| buyuk_yaz | 3600 | 9216 | 7921 |
| buyuk_topla | 3600 + 1800 | 6304 | 4672 |
| buyuk_carp | 3600 × 3600 | 211219 | 187779 |
| buyuk_bol | 3600 / 1800 | 160866 | 148802 |

İlk sütun 12f1ba820 sürümüdür. Dal tabanında bu 20 işlev yoktu.
Gövdesi değişmeyen işlevlerin iki ölçümü arasındaki oynama kazanç
sayılmadı. Karatsuba için ayrı bir denemede eşik yalnız geçici
kopyada 100000 yapılarak okul çarpımıyla aynı girdiler karşılaştırıldı.
11 sürecin en kısa süresinde 1800, 3600 ve 7200 basamakta okul yolu
100194, 402534 ve 1620742 ns, Karatsuba 65504, 191363 ve 594280 ns.
576 basamakta ilk yedi koşum ve sonraki on bir koşum sıralamayı
değiştirdi. Küçük boyda sonuç belirsiz.

## Ek turlar ve kalanlar

İlk seri süresi en uzun üç işleme aynı boylarla dönüldü. Üçüncü turda
ikinci tura karşı %3 kazanç göstermeyen değişiklikler geri alındı.

| İş | İlk ns | İkinci ns | Üçüncü ns | Korunan değişiklik |
|---|---:|---:|---:|---|
| Blok çarpım | 864715 | 730169 | 720378 | İki satır sağ şeridi paylaşıyor |
| Cholesky | 693049 | 246707 | 258916 | Yalnız alt üçgen, üstte geçici satır |
| Karmaşık FFT 4093 | 593576 | 475750 | 502983 | Sinüs polinomu Horner düzeninde |

Dört satırlık çarpım, açık vektörlü üçgen güncellemesi ve kare fazın
ikinci yarısını simetriden üretme kalmadı. Paralel kopya gideri ve
OpenBLAS farkı sürüyor. Süreler paylaşımlı konakta ölçüldü, kapı eşiği
olarak kullanılmıyor.

```sh
make -j1 -f Makefile -f tests/drivers/mk/228-hesap.mk calistir_hesap228
python3 -B tests/hesap228/kapi.py --boz
python3 -B tests/hesap228/kiyas.py
MAT228=384 python3 -B tests/hesap228/kiyas.py mat_blok_carp mat_lu mat_cholesky mat_coz
```

[Kâhin ve bozma kaynakları](../../tests/hesap228/kapi.py) ve
[ilerleme kaydı](../../otomasyon/chatgpt/codex228_ilerleme.md).

## Kapanışta kalan kapılar

Hesap ve altın tablolar geçti. Belge 154'te paralel programlama
dizini, lint'te görüntüleyici tuş koşulu, ChatGPT köprüsünde adaş
işlevin eksik bölge argümanı kaldı. [C228-001–003 için küçük örnekler
ve yama önerileri](codex228_yamalar/README.md). Köprüdeki 323 sürücü
sınamasının 322'si geçti. Kalan UTF-8 testinin yerel adını geçici
kopyada değiştirmek 139 çıkışını giderdi.
