# Dalga 250 · KEMGU derleyici maliyeti
Dört kaynak yaması eski tohumla kuruldu. Ürün kaynağına yazılmadı.
256 terimli toplamda dinamik LLVM komutu %78,86 azaldı.
512 çıplak işlevde üyelik aramasının komut sayısı %94,44 azaldı.
Derleyici girdisinde büyütme %35,22, metin birleştirme %43,83 azaldı.

## Teslim ve sınır

Taban `973a9b0c1`, görev `761011c63`. Bu koşumun doğrudan talimatı
`selfhost/` ve `src/` değişikliklerini yasaklıyor. Dört yama ürünün
KEMGU kaynağına yönelik. [Kurulum](../../tests/derhiz250/kur.py) her
çalıştırmada kaynak kopyasına sırasıyla uygular. Kopya yalnızca bu ağacın
`build/` dizininde yaşar. Tohum, çalışma zamanı, denetim kuralları ve altın
tablolar değişmedi. Ürün aktarımı ayrı bir işlem gerektiriyor.

## 1. Sayı ağacı

[C245-001](codex245_yamalar/C245-001.md) için en küçük tekrar `1 + 1 + 1`.
[Ağaç yaması](codex250_yamalar/01-agac.patch) her `Ayr` içinde düğüm başına
bir tam32 ayırır. Anahtar o ağaç, sürüm, düğüm ve sorudan oluşur. Alttaki
üç bit çifti sırasıyla sayı, tam ve kesirli sorularının bilinip bilinmediğini
ve yanıtı saklar. Özyineleme aynı yoldan geçer. Olumsuz yanıtlar da saklanır.
Sürüm 64 artar. `(2**31 - 1) & ~63` değerinde tablo bırakılır ve sürüm
sıfırlanır. Tip, geçerli kapsam veya bağlama sonucu paylaşılmaz.

Okunan yapısal alanlar `a_ad`, `a_tk`, `a_deg`, `a_cb`, `a_cs`, `cocuk`.
Aşağıdaki yazımlarda bütün eski ataların yanıtları da geçersiz olur.

| İşlev | Yazım |
|---|---|
| `dugum0`, `dugum1`, `dugum2`, `dugum3`, `dugum_n` | Düğüm ve çocuk ekleme |
| `gecici_dugum` | `dugum0` sürümü yeniledikten sonra çocuk dilimini tamamlama |
| `varsayilan_ekle`, `kref_tip_bagla` | Çocuk listesi, başlangıç ve adet |
| `desen_cesit_coz`, `imza_topla`, `birlesik_ayristir` | Değer veya ad yazma |
| `capraz_tip_kopyala` | Doğrudan yaprak ekleme |
| `dugum_bagla` | Altı değer yazımı, biri `dizi_yaz_0` aracılığıyla |
| `tip_yollari_duzle` | Tür, ad, değer, çocuk sayısı veya çocuk indisi |
| `arsiv_ac` | Paylaşılan veya kopyalanan tabloya geçiş ve çakışan adı düzeltme |

İlk denemedeki [C250-001](codex250_yamalar/C250-001.md) kapasite artışı
sorunu giderildi. Yeni düğümler eklenirken tablo her defasında ayrılmıyor.

## 2. Çıplak işlev

[C245-002](codex245_yamalar/C245-002.md) için [ikili arama](codex250_yamalar/02-arama.patch)
yalnız düğüm numarasıyla üyeliği sınar. `parse_islev_genel` yeni düğümlerin
artan numaralarını sona ekler. `arsiv_sakla` ve `arsiv_ac` sırayı korur.
Aralık yarı açıktır. Farkın yarısı alt sınıra eklenir. Ada göre arama değişmedi.
Boş dizide döngüye girilmez. 512 işlevlik programın tümünde komut azalması
%11,67. Derleyicinin kendi girdisinde aynı sorgu 936 474 → 1 021 608 komuta
çıktı. Küçük ve boş listelerde ek aritmetik pahalı.

## 3. Metin

[Metin yaması](codex250_yamalar/03-metin.patch) tek ondalık haneyi mevcut
sabitten verir. Negatifler dahil kalan değerleri `tam_metin` yazar. En küçük
ve en büyük tam64, 10 numaralı yazmaç ve boş önek ayrıca sınandı. Derleyicide
`tam64_str` birleştirmeleri 455 515 → 0. Bu işlevde istenen bayt 1 562 579 →
6 989 232. Çalışma zamanı her dönüşüm için 24 bayt ayırıyor.

Tohumda `mangle` iki birleştirme kullanıyor. Depo derleyicisinin bir sonraki
kuşağı aynı kodu zaten `kdl_metin_uc_r` ile tek çağrıya indiriyor. Seçili imza
üretimini kapsam sınamasının arkasına taşımak masaüstünde sayıyı değiştirmedi.
Bu deneme elendi. Aynı seçili içe aktarma için tam adı yeniden kurma kaldırıldı.
Tohumla kurulan ikilide masaüstünün `mangle` birleştirmeleri 212 006 → 100 126.

`si_tam` her `Ayr` için ayrı. İndisteki `si_nok` ve `si_ad` çifti tam adı
belirler. Aranan ad farklıysa doğrudan `mangle` kullanılır. `parse_kullan`
yalnız iki yeni alanı sona ekler, bu indis henüz tabloda yoktur.
`yeniden_si_coz` yolu, `tip_adlari_bagla` adı, `glob_yerlestir` iki diziyi
değiştirir. Üçü ve `arsiv_ac` eski tam adları bırakır.

## 4. Çocuk listeleri

[Çocuk yaması](codex250_yamalar/04-cocuk.patch) `parse_ver`, `parse_degisken`
ve `parse_eger` için çocukları doğrudan düğüme verir. `parse_sonek` ve
`parse_blok_ic` iç içe dilimleri aynı geçici dizide tutar. Kapanan dilim düz
çocuk tablosuna kopyalanır ve imleç başlangıca döner. Boş dilimin başlangıç
değeri korunur. Testte yedi çocuklu iç çağrıdan sonra dıştaki iki çocuğun
sırası ve iç dizinin yedi indisi ayrı doğrulanır.

## Sayaçlar ve ek havuz

[Dalga 245 sayacı](../../tests/derhiz245/olc.py) tohumun ürettiği LLVM
bloklarındaki komutları yürütülme sayısıyla çarpar. C çalışma zamanı içi
ve LTO sonrası makine komutları kapsam dışı. İstekler bölgeye ayrılması için
verilen baytların toplamıdır. Yol uzunluğu küçük sayı farkları yaratabilir.
[Tur betiği](../../tests/derhiz250/tur.py) önce tabanı, sonra üç denemeyi
ve seçilen bileşimi aynı dizinde çalıştırır. Her girdide asıl derleyiciyle
çıktı ve tanı karşılaştırılır.

| Girdi | Komut önce → sonra | İstenen bayt önce → sonra | Büyütme önce → sonra | Birleştirme önce → sonra |
|---|---:|---:|---:|---:|
| Derleyici | 11 319 767 991 → 11 350 495 410 | 160 945 219 → 160 830 570 | 522 903 → 338 742 | 1 040 442 → 584 369 |
| Masaüstü | 6 068 785 676 → 5 961 812 040 | 127 680 164 → 125 579 103 | 283 994 → 207 471 | 781 571 → 438 928 |
| 20 satır | 3 240 164 → 3 234 421 | 165 833 → 169 199 | 276 → 272 | 275 → 77 |
| 1000 satır | 166 878 472 → 165 798 587 | 3 442 153 → 3 629 531 | 302 → 298 | 26 583 → 3 997 |
| 256 terim | 45 423 213 → 9 603 359 | 249 074 → 257 889 | 215 → 213 | 670 → 266 |
| 512 çıplak | 183 736 496 → 162 289 178 | 4 096 595 → 3 991 874 | 5 129 → 2 041 | 11 296 → 11 293 |

Kendi ölçüsünde en çok kazanan aramayı sabit tuttum. Diğer üç kalemde
ikinci ve üçüncü deneme ilk sürümden bağımsız üretildi. Aşağıdaki komut
sayıları derleyici girdisinde yalnız belirtilen yardımcıları kapsar.

| Yol | İlk | İkinci | Üçüncü |
|---|---:|---:|---:|
| `sayi_sor` | 39 684 669 | 38 646 951 | 39 277 917 |
| `tam64_str` + `hane_str` | 10 648 439 | 6 774 264 | 4 432 097 |
| `cocuk_it` + `gecici_dugum` | 24 953 507 | 24 619 397 | 24 625 507 |

Sürümü doğrudan karşılaştırma ve baştan tüm düğümlere yer açma ayrı ayrı
%3 altında kaldı. Çocuk imlecini ya da son sınırını yerel değişkene alma da
iki yardımcı toplamında eşik altında. Sayılarda işaretsiz tek sınama seçildi.
Yalnız sıfırı sabit tutmak daha az LLVM komutuna rağmen dönüşüm isteklerini
6 989 232 → 8 650 248 bayta çıkardı. Son ölçümde ilk ve son sürüm arasındaki
tek kaynak farkı işaretsiz sınama.

## 5. Eşlik yöntemi

[İki kuşak](../../tests/derhiz250/kusak.py) eski `build/kurucu` ile
başlar. Tohumun derlediği aday ve `build/codegen` aynı yamalı girdiyi
`--llvm --tahliye` ile derler. Eşleşen IR'dan kurulan ikinci kuşak 900 KiB
yığınla aynı kaynağı tekrar derler. Son adayda üç çıktı da 372 768 satır
ve bayt bayt eşit. `--checkdump` ile 754 dosyada tanı sırası, çıktı ve
çıkış kodları aynı. Bunların 624'ü hatalı örnek.

[Yazanlar](../../tests/derhiz250/yazanlar.py) kaynakta görülen yazım ve
geçersiz kılma sayılarını işlev başına denetler. 21 ağaç ve 4 ad kancası
sırayla çıkarıldığında bu kontrol her seferinde başarısız olur. Bu sayım
tek başına dolaylı yazımların tümünü veya doğru sırada yapıldığını kanıtlamaz.
[İç sınama](../../tests/derhiz250/sina.kem.in) derleyicinin giriş işlevini
geçici kopyada değiştirerek gerçek `Ayr` üzerinde sonuçları denetler.

| Derlenen bozma | Beklenen ve gözlenen çıkış |
|---|---:|
| Alt dal değiştiğinde sürümü ilerletme | 14 |
| Arşiv açılışında eski yanıtı koru | 19 |
| Sürüm sarıldığında tabloyu koru | 21 |
| İkili aramada eşleşmeyi reddet | 32 |
| Ondalık dönüşümden önce sayıyı artır | 41 |
| Yıldız açılımında eski nitelikli adı koru | 46 |
| İç çağrıdan çıkarken dış imleci sıfırla | 51 |

## 6. Yeniden üretim

Depo kökünden, Linux ve LLVM ile aşağıdaki komutlar çalışır.
[Kapı](../../tests/derhiz250/kapi.py) iki kuşakta olumlu ve olumsuz örneği
üç hedefte dener. Dinamik komut, büyütme ve birleştirme için beş ayrı
karşılaştırma yapar. Her birinde yalnızca adayın gözlemini tabana çevirmek
kapıyı düşürür. Ayrıca sürümü değiştirmeyen yama iç sınamada 14, kapıda 1
verdi. Kapının 60 saniyesine tam tarama veya LTO bağlı değildir.

```bash
sinir=/home/msyrt/sinirli.sh
"$sinir" make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_derhiz250
"$sinir" python3 -IB -X utf8 tests/derhiz250/tur.py
"$sinir" taskset -c 12 python3 -IB -X utf8 tests/derhiz250/kusak.py
```

Son komut yedi bozmayı, tam eşliği ve süre ölçümünü içerir. CPU 12 bu
koşumun seçimidir. Sabitlenmiş ölçümlerde altı AB/BA çiftinin en kısa
duvar süresi ve ayrı altı çalışmanın en yüksek RSS değeri kullanıldı.
Ölçümde yalnız süre ve RSS adımı tek çekirdeğe bağlandı. Depo ve aday
aynı `-O2 -flto` tarifi ve aynı çalışma zamanı nesnesiyle kuruldu.

## Tüm kaynaklar

`git ls-files -z -- '*.kem'` ile 5 750 yol bulundu. Hem ilk bileşimde hem
son yamada üç hedef ayrı ayrı tarandı. [Karşılaştırıcı](../../tests/derhiz245/eslik.py)
her yolda `--llvm` için çıkış kodunu, stdout ve stderr baytlarını olduğu gibi
karşılaştırdı. Tek başına derlenemeyen modül parçaları da dahil. Her taramada
17 250 çift, sıfır fark, sıfır atlama.

| Hedef | Başarılı çift | Aynı ret |
|---|---:|---:|
| Konak, aarch64 Linux | 3 457 | 2 293 |
| arm64 | 3 457 | 2 293 |
| x86_64-none | 3 443 | 2 307 |

Son aday ayrıca `tools/altin/cikti.py` ile 4 632 satırda sıfır fark,
`tools/altin/sonuc.py --isci 1` ile 4 089 satırda eşleşme verdi. Bunlar
depo ikilisiyle çalışan make hedeflerine ek olarak yapıldı.

## Süre, bellek ve kalanlar

| Girdi | Son taramada taban ms | Aday ms | Süre azalması | Taban KiB | Aday KiB |
|---|---:|---:|---:|---:|---:|
| Derleyici | 833,747 | 807,388 | %3,16 | 98 580 | 102 004 |
| Masaüstü | 472,970 | 444,047 | %6,12 | 64 420 | 64 108 |
| 1000 satır | 10,226 | 10,081 | %1,42 | 7 388 | 7 572 |
| 20 satır | 1,366 | 1,322 | %3,24 | 4 192 | 4 372 |

İlk adayın ayrı serisinde aynı sırayla %3,36, %3,74, %4,38 ve %0,70 ölçüldü.
İki büyük girdide de süre azalması her iki seride %3'ün üzerinde. Küçük
girdilerde iki seri aynı eşiği birlikte geçmedi. Yük değiştiği için iki
serinin süre farkını tek hane değişikliğine bağlamıyorum. 1000 satırdaki
%1,42 kazanç sayılmadı. İlk adayda derleyici tepe belleği 3 364 KiB,
son adayda 3 424 KiB arttı. Bellek artışını tek bir ayırmaya bağlayacak
ölçüm yok. Ürün aktarımı öncesinde bu artışın kaynağı incelenmeli.

Kapanışta ayrıca çalıştırılan 20 hedef geçti. `test_secili` içinde
[Dalga 241 beklentisi](codex250_yamalar/C250-002.md) kırmızı kaldı.
Öneri yalnız geçici kopyada sınandı. Yeni kapı yamaları değişmemiş
tabana uygular. Ürüne aktarım sırasında eski karşılaştırma girdisi
ayrıca korunmalı ve kurulum buna göre güncellenmeli.

[İlerleme ve kapılar](../../otomasyon/chatgpt/codex250_ilerleme.md).
