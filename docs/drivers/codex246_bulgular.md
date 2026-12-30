# Dalga 246 · Kitaplık hızının altıncı ölçümü

- Aynı koşuda 90 satırın 16’sında taban süre / yeni süre oranı en az 1,03 oldu. Küçük girdide en yüksek süre artışı %2,48.
- C’yi en az %3 geçen satır sayısı aynı koşuda 58’den 57’ye indi. Tek kayıp değişmeyen sözlük karşılaştırmasında. Uzun kontrol ölçümünde iki sürüm de C’nin gerisinde.
- En büyük kazanç 16 baytlık kesir yazımında görüldü. Süre 44,72 ns’den 36,31 ns’ye indi.
- İki ek turdan sonra en büyük açık hâlâ 32 KiB kümede. KEMGU 51.536 ns, C 6.696 ns harcadı.
- Üç modülde 60 genel bildirim aynı kaldı. Kit246 her grupta 100.128 turu ve toplam 20 bozmayı 60 saniyenin altında tamamladı.

## 1. Makine kodu ve karşılaştırma

[Dalga 237](codex237_lig.tsv) tablosunda C süresi / son süre oranı 1,03’ün altındaki [35 satır](codex246_sira.tsv) 14 işe ait. ARM64 kodunda sekiz satırı arama, sekizini ayırma ve kopyalama, altısını ayırma ve yazma, onunu dönüşüm, üçünü üyelik olarak sınıflandırdım. Bu dağılım birincil farkı gösterir. Ayrı ayrı zaman paylarını ölçmedim.

[Son koşuda](codex246_lig.tsv) C eşiğinin altında 33 satır var. Dalga 237’ye göre eşiği geçen iki iş 64 bayt uzun desen ile 2 KiB JSON dizgisi. İkisi de güncel tabana göre %3 hızlanmadı. Bu iki satırı kod kazancına katmadım. Aynı koşuda tek eşik kaybı 32 KiB sözlükte 80 → 88 ns. [C246-001](codex246_yamalar/README.md) çağrı sayısı artırılınca farkın nasıl değiştiğini gösteriyor.

## 2. Sayı dönüşümü

Tabloda taban süresi yeni süreye bölündü. Sayılar için gerçek metin boyları sırasıyla 3, 10, 19 ve 3, 9, 16 bayt. Diğer işler 64, 2048 ve 32768 bayt.

| İş | Küçük | Orta | Büyük |
|---|---:|---:|---:|
| Tam okuma | 1,049 | 0,974 | 0,997 |
| Tam yazma | 0,990 | 1,000 | 1,075 |
| Kesir okuma | 0,995 | 1,046 | 1,050 |
| Kesir yazma | 0,977 | 1,057 | 1,232 |
| Tablo kurma | 1,069 | 1,101 | 1,051 |
| Tablo büyütme | 1,187 | 1,180 | 1,093 |
| Zincir tarama | 1,167 | 1,015 | 0,984 |
| ASCII kod noktaları | 1,117 | 1,000 | 1,000 |
| Karma kod noktaları | 0,976 | 1,130 | 1,103 |

Sekizli bloklardan sonra iki rakam daha varsa tek adımda işleniyor. Arada nokta veya geçersiz bayt varsa tekil tarama önceki konumdan başlıyor. Kesir okuyucu 48 çıkarıp işaretsiz aralık denetimi yapıyor. Büyük tam sayı yazarı dört basamağı iki çifte ayırıyor. Negatif yarıda kalması en küçük tam64 değerinin büyüklüğünü taşır. Kesir yazarı pozitif payın basamak sayısını dörder dörder hesaplıyor. Yuvarlama, üs seçimi ve yazım biçimi aynı.

## 3. Tablo ve küme

Değer sorgusu ilk iki yuvada doğrudan döner. Üyelik taramasında 16’dan az kalan yuvayı aynı işlev bitirir. Sarma gerekiyorsa zincir baştan ilk kovaya kadar devam eder. Sabit kapasiteli tabloda büyütmeyi çağıran yapıyor. Kurma ve büyütme ölçümleri son değer sorgularını da içeriyor. Tek başına eklemede kalıcı bir iyileştirme ölçmedim.

C karşılığı tamsayı anahtarını çarpıp maskeliyor. Yalnız birer baytlık işaret alanlarını sıfırlıyor. KEMGU dışarıdan da okunabilen üç tam32 alanını başlatıyor. Genel küme yalnız eşitlik kullanıyor. Altılı tarama önek okumasını paylaşsa da her yeni aday önceki sonuçlarla karşılaştırılıyor. [Ek turlarda](codex246_ek.tsv) dörtlü ve beşli tarama yavaşladı. İkinci yuvada doğrudan değer okuma 2 KiB kurmada üç ölçümde de en az 1,060 kat kazandırdı. Üçüncü turda boş yuvaya öncelik ve ortak döngü çıkışı eşiği geçmedi.

## 4. Küçük girdiler

64 baytlık tam ASCII öneki 13,19 → 11,81 ns oldu. İlk karma blokta tek karakter çözümü, ardından 32 baytlık tarama var. Son örtüşen blok yalnız en az bir tam grup okunmuşsa ve görünüm bütün metni kapsıyorsa yükleniyor. Kısa karma 24,64 → 25,25 ns, büyük karma 3328 → 3016 ns oldu. Sözlük, liste, tekrar, Türkçe i ve yalın JSON dizgisi denemelerinin elenme nedenleri [ilerleme kaydında](../../otomasyon/chatgpt/codex246_ilerleme.md).

## 5. Eski ve yeni sürüm eşliği

Lig215’in uç değerlerini korudum. Her turda büyük tam sayı, ikili gösterime tam sığan kesir, rastgele ondalık metin, iki kat kapasiteli tabloya taşıma ve anahtar sorgusu da var. Aynı derleyicide ayrı bölgelerde tam çıktı, kesrin bitleri, hata iletisi ve tablo içeriği karşılaştırılıyor. Bağımsız örnekler Python ile sayıları, silinmiş yuvadan sonraki erişimi ve her konumda geçersiz UTF-8 baytını denetliyor. Derleyicide yanlış sonuç gözlemedim.

## 6. Yeniden çalıştırma

Depo kökünde, yerel geçmişte dalganın ilk commit’i ve build altında derleyici ile çalışma zamanı nesnesi bulunmalı.

```sh
/home/msyrt/sinirli.sh python3 -B tests/kit246/makine.py >build/makine246.txt
/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/kit237/kiyas237.py 4c318fac4
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kit246
```

Aynı ikilide C, taban ve yeni gövdeler ölçüldü. Her iki bağlantı sırasında 25 süreç, her süreçte dönüşümlü beş tur ve kol başına en kısa iş parçacığı süresi kullanıldı. Küçük yerinde sıralamanın bağımsız kopyaları saat dışında hazırlandı. Kapı süreleri yeniden ölçmeden kaydedilmiş ham veriyi sınar. Ardından canlı eşlik ve tek taraflı bozmaları çalıştırır.
