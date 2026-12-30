# Dalga 258 · Büyük ext2 dizinlerinde yazma

- 5.000 girdili dizinde oluşturma, üzerine yazma, taşıma ve silme çalışıyor.
- 1 KiB bloklarda altı büyüme sınırı geçti. Çift dolaylı tablonun ikinci dalı da sınandı.
- 50.000 işlem boyunca on ara imajın bütün dosya adları ve içerikleri Linux araçlarıyla doğrulandı.
- 161 yazma kesitinin her birinde onarımın ardından ikinci dosya sistemi denetimi temiz çıktı.
- 5.000 girdide oluşturma ilk çalışan sürüme göre %57,61 ucuzladı. Arama hâlâ doğrusal.

## 1. Önce

Taban `h0/k120` (808494326), görev kaydı a44c18027. Dalga 251'in 4 KiB
bloklu imajında 5.000 dosya 30 dizin bloku tutuyordu. Okuyucu tek ve çift
dolaylı bloklara erişebiliyordu. Yazıcının `ext2_yer` işlevi 12 bloku aşan
dizinde ad aramaya başlamadan dönüyordu. `ext2_ekle` de 13. bloku eklemiyordu.
Bu yüzden dosya oluşturma, üzerine yazma, silme, alt dizin ve sembolik bağ
ekleme, dizin silme ve taşıma etkileniyordu. Taşıma hem kaynak ve hedefte
hem de taşınan dizinin üst kaydında aynı aramayı kullanıyor.

Taban QEMU seri günlüğünde iki kez `ext2 dizin yazma siniri` çıktı.
Dalga 251'deki ret komut sayıları başarı maliyetiyle karşılaştırılamaz.
Yeni FS251 kapısı D5000'de dosyanın ilk boş inode ile bloku aldığını, sonra
adın bulunamadığını da sınar.

## 2. Büyüme ve yayın sırası

Arama okuyucunun blok eşlemesini kullanır. Çok bloklu dizinde salt taranan
bloklar yazılacaklar listesine girmez. Plan içinde değiştirilmiş kayıtlar
sonraki aramada görünür. Yeni dal açılırken tablo sıfırlanır, var olan
tabloda yalnız boş işaretçi doldurulur. Dizinin bayt boyu her büyümede tek
blok artar. Sektör sayısına yeni tablo blokları da katılır.

1 KiB blokta 256 işaretçi var. 248 baytlık adın kaydı 256 bayt. Nokta
kayıtları ilk blokta bir yer eksiltir. Bu nedenle n bloku 4n−1 dosyayla
doldurdum. Başlangıç boylarını, son blok konumlarını ve sektör sayılarını
`debugfs` ile ölçtüm.

| Önce → sonra (blok) | Yeni tablo | Ek sektör |
|---|---:|---:|
| 1 → 2 | 0 | 2 |
| 12 → 13 | 1 | 4 |
| 13 → 14 | 0 | 2 |
| 268 → 269 | 2 | 6 |
| 269 → 270 | 0 | 2 |
| 524 → 525 | 1 | 4 |

Dosya içeriği yazılıp boşaltılır. Yeni dizin bloku ve yeni tablolar
hazırlandıktan sonra ayırma bitleri, inode değişiklikleri ve dizinin
büyüyen boyu yayımlanır. Eski blokların bitleri en son bırakılır.
Üçlü dolaylı boy, boş, dolu veya aralık dışı işaretçi
ve dört bayt konumunda NUL, eğik çizgi veya bozuk UTF-8 içeren 16 işlem
beklenen nedenle reddedildi. Ayrıca temiz imajın bir kopyasına
`debugfs` ile dolgu yazıp iki boş blok bıraktım. 268 → 269 geçişinde
üçüncü blok ayrılamadı. Bu 17 işlemde yazma veya boşaltma olmadı,
imajlar bayt bayt aynı kaldı.

## 3. Silme, taşıma ve kesintiler

Çok bloklu dizinde silme önce kaydın inode numarasını sıfırlar.
Kayıt uzunluğu korunduğu için boşluk yeniden kullanılabilir. Aynı blokta
ad değişimi tek yama olarak yazılır. Ayrı bloklarda hedef yayımlanıp
boşaltıldıktan sonra kaynak kaydı kaldırılır. Çakışan hedefte hazırlık
iptal edilir. Çift dolaylı son blokta Türkçe ad, iki dizin arasında gidiş
dönüş, dizin taşıma, üst bağ, sembolik bağ ve yeniden kullanım dahil
19 işlem sınandı. Kaynak dizinin boyu ve sektör sayısı aynı kaldı.

QEMU RAM yazıcısının her adres, veri ve boşaltma kaydı konakta yeniden
oynatıldı. Her işlem dizisinin son imajı QMP üzerinden alınan kopyayla
bayt bayt aynıydı. Büyümede 69, diğer işlemlerde 92 yazma sonrasında
birer kopyaya `e2fsck -fy` uygulandı. Tümünde ardından `e2fsck -fn`
sıfır döndürdü. Bu, tamamlanmış yazmalar arasındaki kesintiler için
onarılabilirlik kanıtıdır. Sektörün yarım yazılması, aygıtın yazmaları
yeniden sıralaması ve eski veya yeni durumun bütünüyle korunması sınanmadı.

## 4. Uzun iz

ARM64 KVM, tek vCPU, 16 MiB ext2, 1 KiB blok, başlangıçta 5.000 boş
dosya. 45 baytlık adlar, 278 dizin bloku ve çift dolaylı erişim.
Python `Random(258)` ile 5.400 addan seçim yapılıyor. Olmayan ad oluşturuluyor.
Var olan ad için silme, boş bir ada taşıma, okuma ve üzerine yazma eşit
olasılıklı. İçerik boyu 0–1.536 bayt. Konuk okunan her içeriği denetliyor.

On kez 5.000 adım koştum. Her dilimin son imajı bir sonrakinin girdisi.
Her dilimde iz eşliği, `e2fsck -fn` ve `debugfs rdump` ile tüm adlar ve
baytlar Python modeliyle karşılaştırıldı. Eksik dosya ve değişik içerik
denemelerinin her biri reddedildi. Son sürümde 9.379 oluşturma, 10.009
silme, 10.136 taşıma, 10.083 okuma, 10.393 üzerine yazma ve sonda 4.370
dosya vardı. İlk ve son sürümde bu sayılar aynıydı.

İlk uzun denemenin ana işlevindeki sonlu döngüde konuk belleği tükendi.
Üretilen LLVM'de bu döngü için tahliye çağrısı yoktu. Deneme sürücüsü
ayrı işlevde `iken doğru` ve sayaçla çıkış kullanıyor. Tahliye çağrılarını
ve bin adımlık provayı doğruladım. Derleyici veya çalışma zamanı değişmedi.

## 5. Komut maliyeti ve ek havuz

[Ham tablo](codex258_olcum.tsv) beş boyda dört işlem için üç turu içerir.
QEMU ARM64 TCG, tek vCPU, 4 KiB blok, `-O2`. Dalga 207 sayacı yalnız
`ayrac251` içindeki sayaç okumasını işaret sayar. 40 işaret 20 pencere
verir. Her dizinde bir baytlık dosya oluşturulur, adı değiştirilir,
okunur ve silinir. Pencereler komutun çözümünü ve RAM yazma izini de
içerir. Linux disk gecikmesini ölçmez. Dizinlerde yeni kayıt için yer
var. Tablo açma maliyeti bu hız deneyine dahil değildir.

| Girdi | İlk çalışan | İkinci tur | Üçüncü tur |
|---:|---:|---:|---:|
| 1 | 322.271 | 321.839 | 321.718 |
| 100 | 460.855 | 385.276 | 375.749 |
| 500 | 1.030.111 | 650.797 | 603.246 |
| 1.500 | 2.446.186 | 1.307.857 | 1.165.302 |
| 5.000 | 7.412.047 | 3.616.772 | 3.141.693 |

Oluşturma için iki uç arasındaki ortalama artış girdi başına 1.418
komuttan 564 komuta düştü. Her boyda 10 yazma ve 5 boşaltma yapıldı.
1 girdide %3 altındaki farkları kazanç saymadım.

İki turda da en pahalı üç pencere D5000 taşıma, oluşturma ve silmeydi.
İkinci turda hedef baytları bir kez hazırlanıyor. Eşleşmeyen ASCII
kayıtlarda metin ayrılmıyor. Boş yer hesabı doğrulanmış kaydın gerçek
inode numarasını kullanıyor. Böylece aramadaki eşleşmeme sonucu boş
yer sanılmıyor. Üçüncü turda dört bayt birlikte denetleniyor. Şüpheli
sözcükte ve sonda bayt denetimi sürüyor. Son turun ek kazancı sırasıyla
%14,24, %13,14 ve %13,23. İlk çalışan sürüme göre taşıma %59,87,
oluşturma %57,61 ve silme %57,82 daha az komut aldı.

## 6. Yeniden üretme ve kalanlar

Depo kökünde QEMU, e2fsprogs, Clang, LLVM ve lld kurulu olmalı.
Kısa kapı git geçmişi istemez. Disk ve iz dosyaları yalnız `build/`
altındaki koşuma özgü geçici dizinlerde tutulur.

```sh
set -e
export KEMGU_208_IS=1 PYTHONDONTWRITEBYTECODE=1
~/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_ext258 calistir_fs251
~/sinirli.sh python3 -B tests/ext258/olc258.py
~/sinirli.sh python3 -B tests/ext258/rastgele.py
~/sinirli.sh python3 -B tests/ext258/boz.py
```

Kısa kapı 60 saniye ile sınırlı. 128 adımlık iz, 17 olumsuz deneme,
161 kesinti ve beş ölçüm bozması içerir. Ayrı deneyde geçici sürücü
kopyalarının 13 bozması beklenen nedenle kırmızı oldu. Ad baytları,
tablo ve silme sırası, boş alan, çakışma, iki ofset, alan tükenmesi ve boy sınırları
bu denetimlere dahil. Derleme hatası ve süre aşımı kanıt sayılmıyor.

Üçlü dolaylı erişim ve indeksli dizin yazma hâlâ kapsam dışında.
Silme dizini küçültmez. Ad arama doğrusal, aynı dizinde taşıma iki arama
yapar. İmajlar `^dir_index` ile kuruldu. Kökün altındaki dosyalarda
çalışan KEMGU yazıcısı sınandı. Bu koşuda doğrulanmış bir derleyici
kusuru bulunmadı.
