# H0 · Modül yükleme tabanı

[Grafikler](aile.tsv) ve [gerçek girdiler](gercek.tsv) aynı ARM64 iş ağacında
9ef6234a ile ölçüldü. Her satırda ilk süreç mevcut LTO ikilisiyle
`--checkdump` çalıştırır. CPU kullanıcı ve sistem toplamı, tepe RSS
`wait4` sonucudur. Küçük süreçlerin RSS alt sınırına Python başlatıcısı
dahildir. İkinci süreç aynı IR'ın sayaç eklenmiş LTO kopyasını çalıştırır.
Dönüş kodu, çıktı ve sayaç biçimi ayrıca denetlenir.

Sayaçlar sırasıyla kaynak okuma isteği, sözcükleme, ayrıştırma, çapraz
işlev imzalarını taşıma ve modül yükleme çağrılarıdır. İlk üçü ana
dosyayı içerir. İmza sayacı taşınan satır adedini ölçmez.
`yük_us` dıştaki `kullan_yukle_hepsi` içinde geçen süreç CPU süresidir.
İçe aktarılan gövdelerin denetimi dahildir. İç çağrılar iki kez sayılmaz.
Payda aynı sayaçlı sürecin `clock()` değeridir. Linux'ta birim mikrosaniye.
Tek koşum sürelerinden karmaşıklık sonucu çıkarılmadı.

## Altı grafik

N ana dosya dışındaki dalların veya zincir halkalarının sayısı.
Elmasın iki düğümü önceki kattaki iki düğümü de alır. Tek N'de
son katta bir düğüm vardır. Yıldızda N kardeş aynı yaprağı
`genel kullan pay::*` ile yayımlar. Ortak ve büyük ailelerinde
aynı yaprak sırasıyla 1 ve 64 işlev içerir.

| N=400 | Okuma | Sözcükleme ve ayrıştırma, her biri | İmza | CPU ms | KiB |
|---|---:|---:|---:|---:|---:|
| Zincir | 80201 | 80601 | 80200 | 3593 | 34364 |
| Yelpaze | 401 | 801 | 400 | 38 | 14684 |
| Elmas | 80001 | 80401 | 80000 | 3613 | 30364 |
| Yıldız | 1602 | 2003 | 801 | 80 | 33564 |
| Ortak | 802 | 1203 | 801 | 57 | 15324 |
| Büyük | 802 | 1203 | 801 | 113 | 15532 |

Zincirde imza sayısı N(N+1)/2, çift boylu elmasta N²/2.
Her gövde kendi erişebildiği alt grafiği yeniden dolaşıyor.
Öteki dört ailede ölçülen çağrı sayıları doğrusal. İşlevlerin
içindeki aramaların ve kalan derleme adımlarının maliyeti ayrıca değişebilir.

## Gerçek girdiler

| Grup | Program | Yükleyici CPU µs | Süreç CPU µs | Pay |
|---|---:|---:|---:|---:|
| stdlib | 5 | 81238 | 100372 | %80,9 |
| günlük122 | 30 | 30172 | 105771 | %28,5 |
| sürücü | 334 | 6128543 | 7182607 | %85,3 |

Program ölçütü üst düzey `işlev main`, sürücü testinde ayrıca
`tests/drivers/**/*_test.kem`. stdlib grubunda doğrudan
`kullan stdlib::` içeren programlar kaynak bayt sayısına göre sıralandı.
İlk beş, TLS kripto sürücü testi ile zamanlayici, depo, renk, bicim.
TLS testi iki grupta yer alır. Grup payları süre toplamlarından
hesaplandı. Her satırın tanısı OK.
