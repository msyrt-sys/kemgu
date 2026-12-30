# Dalga 251 · ext2 ve FAT32 küçük dosya maliyeti

- 22 başarılı işlemde ARM64 konuk komutları tabana göre %33,73–94,52 azaldı.
- ext2 D5000 açma 34.192.398 → 4.023.106, FAT32 D5000 açma 32.577.708 → 17.720.650 komuta indi.
- Linux ortancasına göre en büyük fark FAT32 D1 silmede kaldı (4,28 kat).
- ext2 D5000 oluşturma ve silme iki sürümde de 12 doğrudan blok sınırına takıldı.
- 50.000 işlemde üç imaj ve yazma izi tabanla aynı kaldı. 300 çıkış fsck denetimi temizdi.

## Karşılaştırmanın kapsamı

Taban `dc1336e62`. D1, D100 ve D5000, aynı imajda sırasıyla 1, 100 ve
5.000 boş dosya içeren ayrı dizinlerdir. Nokta kayıtları bu sayılara
dahil değildir. Sıralamadaki son dosyayı açtım, dizini listeledim, `Yeni-Belge.txt`
dosyasına tek bayt (42) yazdım ve dosyayı sildim. Açma penceresi
ext2'de son inode'u da okuyan `ext2_yol`, FAT32'de sıfır baytlık
`dosya_oku`, Linux'ta `open` ve `close` çağrılarını kapsıyor.
Oluşturma ve silme aynı dizinde ardışık. D100'de yeni adın üç yuvası
boş iki yuvaya sığmadığından FAT dizini bir küme büyüyor.

Her ölçüm ARM64 QEMU 8.2.2 TCG, bir vCPU, Clang 18.1.3 ve `-O2`
kullanıyor. Dalga 207 sayacına Dalga 238 aracı üzerinden yalnız
`ayrac251` adres aralığını verdim. 48 sınır işareti 24 pencereyi
oluşturuyor. Sayılar çevrilen bloklardaki konuk komutlarından geliyor.
Duvar süresi ve konak yükü puana katılmıyor. %3 altı değişimi kazanç
saymadım. [Ham tablo](codex251_olcum.tsv) her turu ve Linux'un beş
açılışındaki en küçük, ortanca ve en büyük değerleri içeriyor.

KEMGU'da dosya sistemi kodu, QEMU RAM'ine yüklenmiş imajlara erişiyor.
ext2 16 MiB, blok boyu 4.096 bayt. FAT32 70.000 sektörlük dosyada,
BPB'deki geçerli bölümle ve iki FAT kopyasıyla kuruldu. Sektör okurunun
128 parçalık dizin sınırı nedeniyle üç boyda da aynı FAT32 imaj arayüzü
ölçüldü. İlk 2 MiB, iki tablo ile kullanılan kümeleri içeriyor.
Kalan sıfır kuyruk korunuyor. Ölçümden sonra bütün imajları QMP ile
aldım. `e2fsck -fn` ve `fsck.fat -n` girişte ve çıkışta temizdi.

Linux 7.0.0-1028-nvidia konuğunda aynı üreticilerin kurduğu imajlar
virtio-blk üzerinden ext2 ve vfat olarak bağlandı. Dizin sayfalarını
önceden listeledim. Sayaç kullanıcı ve çekirdek komutlarını kapsıyor.
Linux'un dentry önbelleği, sistem çağrıları ve gecikmeli yazması var.
Pencere içinde fsync yok, ayırma işlemi ölçümün dışında. KEMGU'nun
RAM geri çağrılarında donanım beklemesi yok. Oranlar iki farklı erişim
yolunun komut maliyetini gösterir. Disk gecikmesine veya kalıcı yazma
hızına genellenemez.

## Önce ve sonra

Son iki sütun, KEMGU komut sayısının Linux ortancasına bölümüdür.
Birden küçük değer ilgili pencere için daha az komut demektir.

| Sistem | Girdi | İşlem | Taban | Son | Azalma | Linux | Taban/Linux | Son/Linux |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| ext2 | 1 | aç | 37.804 | 23.973 | %36,59 | 28.011 | 1,35 | 0,86 |
| ext2 | 1 | listele | 34.481 | 22.851 | %33,73 | 20.851 | 1,65 | 1,10 |
| ext2 | 1 | oluştur | 1.260.198 | 290.281 | %76,97 | 570.530 | 2,21 | 0,51 |
| ext2 | 1 | sil | 719.303 | 80.891 | %88,75 | 125.148 | 5,75 | 0,65 |
| FAT32 | 1 | aç | 57.549 | 25.803 | %55,16 | 28.662 | 2,01 | 0,90 |
| FAT32 | 1 | listele | 53.882 | 21.994 | %59,18 | 23.588 | 2,28 | 0,93 |
| FAT32 | 1 | oluştur | 3.606.651 | 281.486 | %92,20 | 296.701 | 12,16 | 0,95 |
| FAT32 | 1 | sil | 3.528.410 | 193.464 | %94,52 | 45.222 | 78,02 | 4,28 |
| ext2 | 100 | aç | 713.818 | 103.516 | %85,50 | 38.857 | 18,37 | 2,66 |
| ext2 | 100 | listele | 701.927 | 147.435 | %79,00 | 76.873 | 9,13 | 1,92 |
| ext2 | 100 | oluştur | 1.938.038 | 429.942 | %77,82 | 101.437 | 19,11 | 4,24 |
| ext2 | 100 | sil | 1.397.203 | 220.484 | %84,22 | 72.141 | 19,37 | 3,06 |
| FAT32 | 100 | aç | 698.751 | 377.072 | %46,04 | 322.173 | 2,17 | 1,17 |
| FAT32 | 100 | listele | 634.229 | 312.594 | %50,71 | 238.301 | 2,66 | 1,31 |
| FAT32 | 100 | oluştur | 4.651.902 | 685.201 | %85,27 | 461.121 | 10,09 | 1,49 |
| FAT32 | 100 | sil | 4.477.804 | 539.598 | %87,95 | 323.751 | 13,83 | 1,67 |
| ext2 | 5.000 | aç | 34.192.398 | 4.023.106 | %88,23 | 976.213 | 35,03 | 4,12 |
| ext2 | 5.000 | listele | 33.739.105 | 6.386.351 | %81,07 | 2.952.948 | 11,43 | 2,16 |
| ext2 | 5.000 | oluştur | 214.880 | 28.235 | RET | 2.318.130 | — | — |
| ext2 | 5.000 | sil | 215.009 | 28.301 | RET | 66.045 | — | — |
| FAT32 | 5.000 | aç | 32.577.708 | 17.720.650 | %45,60 | 15.084.229 | 2,16 | 1,17 |
| FAT32 | 5.000 | listele | 29.544.331 | 14.687.254 | %50,29 | 10.689.859 | 2,76 | 1,37 |
| FAT32 | 5.000 | oluştur | 56.235.724 | 20.292.269 | %63,92 | 18.926.389 | 2,97 | 1,07 |
| FAT32 | 5.000 | sil | 50.309.548 | 17.628.395 | %64,96 | 14.478.510 | 3,47 | 1,22 |

D5000'de ext2 dizini 30 blok tutuyor. `ext2_yer` daha ad aramadan
12 blok üstünü reddediyor. Oluşturma başarısız olduğundan ikinci çağrı
da aynı boy denetiminde geri dönüyor. İki RET satırında yalnız reddin
maliyeti var. Yeni bir yazma yolu açmak diske giden işlemleri değiştirirdi.

## Üç turun kararları

1. **Yol, ayırma ve adlar.** ext2'de bir sonraki bileşen için okunmuş
   inode'u kullandım. Üst dizin ve mutlak bağ geçişinde doğru inode'a
   dönülüyor. FAT silmede ilk dizin görüntüsünün yuvaları geçerli.
   ext2 ayırıcı dolu bitmap baytlarını atlıyor. FAT FSInfo, eski sayaca
   güvenmeden boş grupları sayıyor, karma grupta üst dört biti maskeliyor.
   ext2 sıfırsız ASCII adları UTF-8 olarak alıyor. FAT kısa ad çakışmasında
   her aday için yeni büyük harfli metin kurulmuyor. Türkçe I ve İ için
   mevcut uzun ad kuralı korunuyor.
2. **İlk turda Linux'a en uzak üç işlem.** FAT D1 silme 13,48, ext2
   D100 silme 11,62 ve oluşturma 10,93 kat. ext2 yama kopyası ve FAT
   dizin öneki artık sınır denetimli `bayt_ekle` kullanıyor. Eksik FAT
   kuyruğu sıfırla tamamlanıyor. 512 yerine 2.048 baytlık tam gruplar
   D1 silmeyi kopyalama değişikliğinden sonra 577.691 → 510.621 komuta
   indirdi. D100 silme 838.247 → 216.536, oluşturma 1.108.694 → 487.032.
3. **İkinci turda en uzak üç işlem.** FAT D1 silme 11,29, ext2 D5000
   açma 7,00 ve D100 oluşturma 4,80 kat. Hizalı FAT gruplarında mevcut
   sözcük okuruyla sıfırları yerinde denetledim. ext2 arama hedefini
   bir kez baytlara çevirdim. Doğrusal arama eşleşmeyen ASCII dışı
   adları da doğruluyor. Bitmap geçişi yeni kopyaya eski dolu bitleri
   ekliyor. Yazma ve boşaltma noktaları korunuyor. Mutlak maliyeti en
   yüksek üç FAT D5000 işlemi için uzun adın düşük baytlarını aynı
   taramada biriktirmek tek başına %4,34–4,96 kazandırdı.

Deneylerde D5000 açma için ext2 hedefini her girdide metin olarak
karşılaştıran sürüm 5.427.471 komutta kaldı. Ara sürümü çıkardım.
İlk FAT D1 oluşturma denemesinde tek tek bayt sınamak 3.374.248 komut
tuttu. Sıfır gruplarını kopyalayan ara yol da son turda kaldırıldı.
Son turda ext2 D1 açma ve D100 silme ikinci tura göre sırasıyla
%1,47 ve %1,82 daha pahalı. İkisi de %3 eşiğinin altında.

## Sınamalar ve kapsam sınırları

`calistir_fs251` geçmiş commit veya Linux çekirdeği istemiyor.
Ölçüm ve iz konukları sırayla açılıyor. Beklenen son ad, sayılar, ilk
boş inode ve blok, FSInfo kopyaları, eski ipucu, karma grup, seyrek
küme, Türkçe harf, bozuk UTF-8, bağ çevrimi ve değiştirme sırasında
eski blokun korunması ayrı ayrı denetleniyor. 60 saniye içinde
21 denetim bozması reddedildi. Son ölçümde 100 işlem ve 24 pencere
5,98 saniye sürdü. Boşaltmayı önceki yazmanın önüne
taşıyan bozma son imajı ve toplam olay sayılarını koruyor. Sıra
denetimi bu değişimi yakalıyor. Ayrı `boz251.py` deneyi sürücülerin
geçici kopyasında 17 değişikliğin her biri için beklenen hata satırını
gördü. Derleme veya zaman aşımı hata kanıtı sayılmıyor.

Uzun izde her dilim temiz bir çiftten başlıyor. Tohum 251 + 5.000 × i,
0 ≤ i < 50. Modül 2.147.483.647, çarpan 48.271. Her dilimde D1 altında
24 Türkçe uzun ad arasından 1.000 kez seçim yapılıyor. Olmayan dosya
oluşturuluyor. Mevcut dosya okunuyor veya siliniyor. Boy 0–1.024 bayt.
Bir adım üç arayüzde de uygulanıyor. Her sürüm aynı başlangıç
imajlarını alıyor. Ham ext2 ve FAT sektör izi her yazmanın adresini,
uzunluğunu, tüm verisini ve her boşaltmayı saklıyor. FAT sektör yolu
çalışma zamanının `av_esitle` gövdesini RAM'e bağlı yazıcıyla çalıştırıyor.
FAT imaj yolunun ayrıca boşaltma çağrısı yok.

İlk tur ve son sürüm (`f9872d63d`) ayrı ayrı tabanla karşılaştırıldı.
Her ikisinde de 50.000 işlem sonunda, her bin adımda üç tam imaj ve
ham iz `cmp` ile bayt bayt aynı çıktı. Son koşunun 300 çıkış imajı da
fsck denetimini geçti. Python modeli 13.094 oluşturma, 24.714 okuma
ve 12.192 silme hesapladı. Her dilimin sonunda hem iki FAT imajından
hem de ext2'den (`debugfs rdump`) okunan tüm D1 ad ve içerikleri
modelle eşleşti. Konakta iz yeniden oynatılınca aynı imajlar oluştu.

| Yol | Yazma | Boşaltma |
|---|---:|---:|
| ext2 | 212.330 | 77.662 |
| FAT32 sektör | 137.887 | 84.092 |
| Toplam | 350.217 | 161.754 |

Her sürümün 50 dilimine ait izlerin toplamı 945.652.504 bayt.
Burada tek bir kesintisiz 50.000 adımlık durum birikimi sınanmadı.
Uzun koşu kısa kapıya bağlı değil.

## Yeniden üretme

Depo kökünde `build/kemgu`, ARM başlangıç ve MMU nesneleri,
QEMU 8.2, e2fsprogs, dosfstools, Clang, LLVM, lld ve C derleyicisi
gerekiyor. Uzun izde ARM64 KVM kullandım. TCG'ye düşerse süre uzar.
Kısa kapı git geçmişinden bağımsız. Dört sürümü ölçen komutlar bu dalın
yerel geçmişindeki taban, `df313e7a5`, `48090a208` ve çalışma ağacını
kullanıyor. İmajlar yalnız `build/` içinde geçici olarak açılıyor.

```sh
set -e
export KEMGU_208_IS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p build/fs251
~/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_fs251
for a in taban bir iki uc; do
    ~/sinirli.sh python3 -B tests/fs251/olc251.py --surum "$a" >"build/fs251/$a"
done
~/sinirli.sh python3 -B tests/fs251/boz251.py
~/sinirli.sh python3 -B tests/fs251/iz251.py --uzun
```

Linux ölçümü burada kurulu ARM64 Linux Image ile aynı sürümün NLS
modülünü, zstd, cpio ve statik C kütüphanesini kullanıyor. Bu makinenin
sıkıştırılmış çekirdeğinin yerel kopyasını `build/fs251/vmlinuz` olarak
aldım. Konuk yalnız kendi iki virtio aygıtını bağlıyor.

```sh
set -e
gzip -dc build/fs251/vmlinuz >build/fs251/Image
modul="/lib/modules/$(uname -r)/kernel/fs/nls/nls_iso8859-1.ko.zst"
for i in 1 2 3 4 5; do
    ~/sinirli.sh python3 -B tests/fs251/linux251.py build/fs251/Image "$modul" >"build/fs251/linux$i"
done
~/sinirli.sh python3 -B tests/fs251/rapor.py build/fs251/{taban,bir,iki,uc,linux{1..5}}
```

## Kalanlar

FAT32 D1 silmede FSInfo'nun ilk tabloyu sayması, ext2 D100 oluşturmada
geçiş bitmap'i ve ext2 D5000 açmada doğrusal arama hâlâ pahalı.
D5000 ext2 oluşturma ve silme için dolaylı dizin bloklarını değiştiren
ayrı bir yazma tasarımı gerekir. Bu çalışmada kaydedilecek bir
C251 derleyici kusuru çıkmadı.
