| A · Girdi | Kip | 130 öncesi µs / KiB | 138 tabanı µs / KiB |
|---|---|---:|---:|
| Kabuk | check | 323768 / 90744 | 278455 / 118400 |
| Kabuk | llvm | 568646 / 120780 | 502369 / 219776 |
| Çekirdek | check | 355948 / 113432 | 311433 / 134812 |
| Çekirdek | llvm | 551922 / 112548 | 487053 / 220524 |

# Dalga 138 · H0 yükleyici

## A · Ölçüm

29 Aralık, 00.58–01.05 TSİ. ARM64 Linux, işlemci 17, aynı çalışma zamanı,
tohum ve Clang 18 `-O2 -flto`. Dalga 130 öncesi `9ef6234a`, bu dalganın
tabanı `2a4bbc52`. Tohumdan yeniden üretilen IR ile hazır taban IR'ı
`cmp` ile eşleşti. Önceki derleyicinin izlenen kaynağını `git show` ile
`build/` altına çıkarıp aynı `konak.kem` ile kurdum. Ölçümler 2 GiB
systemd kapsamında. Girdiler değişmeden [9 AB/BA çifti](codex138/ilk.tsv)
çalıştı. 0 eski, 1 taban. 17 girdi × 2 kip × 18 süreç, 612 başarı.
CPU kullanıcı ve sistem toplamı, bellek `wait4` tepe RSS. Küçük programda
Python başlatıcısının 28504 KiB tabanını gördükten sonra `olc.c` içindeki
küçük başlatıcıyla bütün ölçümleri yeniledim. İki aracın geçmişleri farklı.
Örneğin renk IR'ında tabanda `kdl_yazdir_puts` bildirimi var. Tarihsel
IR eşitliği teslim ölçütü değil. Yeni sürüm `2a4bbc52` ile karşılaştırılır.

Kabuk ve çekirdek sırasıyla UEFI kabuk ve ARM64 Makefile birleşimleri.
Geri kalanlar Dalga 130'un `kullan stdlib::` kullanan en büyük beş
programı, iki birleşik giriş hariç `main` ve `kullan` içeren en büyük
beş kaynak (bayt sırası), sıfır ve tek modül, 400 kollu üç sığ grafik.
`olcum138.py` bunları izlenen girdilerden seçer. Birleşik girdilerde
`--mimari x86_64-none` ve `--mimari arm64` kullanıldı.

[Arşiv dökümü](codex138/dokum.tsv) yalnız ölçüm IR'ında ana
`kontrol_program` dönüşünde alınır. Birden fazla geçiş varsa en büyük
toplam seçilir. Eski derleyicide bu arşiv yoktur, tüm sütunları sıfırdır.
Dizi başlığı ve ayrılmış kapasite, adres başına bir kez, önce ham ağaca
sonra imzaya yüklenir. Dizin sütunu kalan dizileri içerir. Dizgiler ayrı,
NUL dahil. Son iki sütun toplamın içindeki boş kapasite ve farklı adreslerde
yinelenen metindir. Diziye çevrilmiş kaynak baytları ağaca dahildir.
Erişilemeyen eski tamponlar, ayırıcı gideri ve geçici çalışma alanı bu
sayıma girmez. Kabukta ağaç 20319327, imza 6971232, dizin 18272, metin
1948178 bayt. Sayaçlı ve sayaçsız çıktılar 34 ölçümde eşleşti.
A bölümünde seçici eşlenmeyen yeni dosyalar için tam takım istedi.
Paralel koşum eki gereği çalıştırılmadı.
Harita parçası eklendikten sonra aynı seçici QEMU kullanan
`calistir_bm_x86_belge15` hedefini içerdi. QEMU yasağı nedeniyle bu
seçim de koşulmadı. İstenen konak kapıları teslimde doğrudan koşulur.

## B1 · LLVM geçişlerinin ömrü

01.13. [11 çift](codex138/b1.tsv), taban ve birinci aday. Kabuk IR
499050 → 480010 µs, 219776 → 129760 KiB (en yüksek 129920 KiB).
Çekirdek IR 488691 → 470728 µs, 220520 → 146100 KiB. 374 çiftin
çıkış kodu ve iki akışı eşleşti. İlk turda dosya okunur, ikinci turda
aynı arşivle denetim ve kaynak çözümü tamamlanır. Üçüncü tur taze Ayr
ile IR üretir. Mevcut döngü tahliyesi eşik aşılınca ikinci turun geçici
verilerini bırakabilir. Küçük girdilerde ve yüksek eşikte bu geri
kazanım garanti edilmez. Tohumun izlenen yoldan ürettiği IR ölçülen
kopyayla eşleşti. Döngüyü sıradan koşullu döngüye çeviren deneyde
birleşik aday 199296 KiB ile kapıyı düşürdü.

## B2 · Gövde kümeleri

01.15. [9 çift](codex138/b2.tsv), B1 ve ikinci aday. Küme tavanı
24 → 64. İlk tur en çok 12 gövde alır, birikmiş kaynak 16 KiB'ye
ulaşınca yeni gövde almaz. İkinci tur kalan üyeleri sırayla denetler.
Böylece çok küçük modüllerde ilk tur mevcut tahliye eşiğine daha sık
ulaşır. Büyük modüllerin tümünü ilk turda tutma riski de azalır.
Küme sayısı ve boyutu performans ayarlarıdır.

306 çift eşleşti. Kabuk IR 479721 → 473073 µs ve 129760 → 108960 KiB.
Çekirdek IR 474563 → 476886 µs ve 146108 → 134944 KiB. 400 kollu
yelpaze, ortak, yıldız denetim sürelerinin çift oranları sırasıyla
0,8465 / 0,7899 / 0,8877. Her biri 9 çiftin 9'unda hızlı. İlk turu
tek gövdeye indiren sabotaj çağrı zincirinde 67392 KiB ile 64 MB
sınırını aştı. Tohumdan çıkan IR ölçülen kopyayla eşleşti.

## B6 · Doğrudan yol sayısı

01.21. B3–B5 [denemeleri elendi](codex138_bulgular.md). Bağ sayısının
256 ile sınırlı tahminini yalnız farklı doğrudan yolların sayısı da
256'yı aşınca büyütüyorum. En çok 512 yol, bir ortak yaprak ve ağaç
dizisinde varsa önceki kök için yer ayrılıyor. Yeni dosyalar gelirse
normal büyüme sürüyor. Birleşik adayda ağaçlar ve imzalar LLVM kaynak
çözümünden sonra birlikte bırakılabilir.

[B2 ile 9 çift](codex138/b60.tsv) aynı tohum ve `-O0`, 72 karşılaştırma,
sıfır fark. 400 kollu yelpaze, ortak ve yıldız IR tepeleri sırasıyla
29056 → 26592, 33120 → 30592 ve 38716 → 36032 KiB. Tek modül
4192 → 4192 KiB. [Son arşiv ölçümünde](codex138/son_dokum.tsv) kabuk
boş kapasitesi yeniden 6346904 bayt. Yelpazede 1662356 → 573076,
ortakta 1780268 → 690988, yıldızda 2134036 → 1044756 bayt.
`kapi_secici.py --taban 2a4bbc52` derleyici için `test_tumu` seçti.
Paralel koşum eki gereği bölüm kapıları doğrudan çalıştırılıyor.
