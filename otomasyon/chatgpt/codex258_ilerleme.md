# Dalga 258 ilerleme

## 1. Sınır

Taban h0/k120 (808494326), görev a44c18027. ARM64 QEMU'da
`calistir_fs251` 7,00 sn, 24 pencere, 100 işlem, 21 bozma.
D5000 oluşturma ve silmede seri çıkışta iki kez
`ext2 dizin yazma siniri`. Okuma ve listeleme geçti.
`ext2_yer` 12 blok üstünde aramayı, `ext2_ekle` 13. bloku kesiyor.
Dosya yazma ve değiştirme, dosya ve dizin silme, dizin ve sembolik bağ
oluşturma, taşımanın iki ucu ve taşınan dizinin üst kaydı etkileniyor.
Her taranan bloğun yama olması ayrıca gereksiz yazma getiriyor.

İlk `make -j1 test_secili TABAN=h0/k120` iki kapı seçti ve geçti
(belge, BELGE15 8 kaynak ve 178 komut). Sürücü dosyalarında seçici
215 hedefe, G6 provasına ve geniş bağımlılıklara açılıyor. Paralel
koşum eki uyarınca bundan sonra yalnız yerel görev kapıları kullanıldı.

## 2. Büyüme

ARM64 QEMU, 1 KiB blok, 12 → 13, 268 → 269, 524 → 525.
Üç ekleme, üç okuma, üç bozuk imaj reddi, 35 yazma kesiti
onarılabilir (4,85 sn). Yanlış tek ve çift tablo ofsetleri ve 12 blok
sınırının dönüşü ayrı ayrı kırmızı. D5000 oluşturma 7.409.425, silme
7.199.934 TCG komutu. FS251 7,62 sn, 24 pencere ve eski 100 işlemin
sırası aynı. Tarihî 251 sürümleri için eski ret beklentisi ayrı tutuldu.

## 3. Silme, taşıma ve yerin yeniden kullanımı

Çift dolaylı son kayıtta silme ve Türkçe adla yeniden kullanım, aynı
blokta ad değişikliği, dolu hedef reddi, iki yönde taşıma, dizin ve bağ
işlemleri geçti. 19 adımda 92 yazma öneki onarıldı. Kısa koşu 7,75 sn,
FS251 6,67 sn. Erken bırakma, kaynak kaydını erken silme, boş yuvayı
atlama ve çakışmayı kabul etme ayrı ayrı kırmızı (toplam 7/7).
İlk sıra bozması dışa kapalı sabitten T002 verdi, kanıt sayılmadı.
Dışa açık dizin aşaması ile yeniden derlenip beklenen hata alındı.

## 4. 50.000 rastgele işlem

İlk denemede ana işlevin sonlu döngüsü geçici belleği biriktirdi
(PANİK). Ayrı işlevde `iken doğru` ve sayaçla çıkış kullanınca LLVM
çıktısında döngü tahliyesi görüldü. 1.000 işlem provası geçti. Ardından
aynı imajın on dilimi (tohum 258) 47,36 sn sürdü. 9.379 oluşturma,
10.009 silme, 10.136 taşıma, 10.083 okuma, 10.393 üzerine yazma.
Her 5.000 adımda e2fsck, izden kurulan tam imaj ve debugfs rdump
eşliği geçti. Eksik ad ve farklı içerik her dilimde reddedildi.

## 5. Ölçüm

ARM64 TCG, 4 KiB, 40 sınır ve 20 pencere. 1, 100, 500, 1.500 ve
5.000 girdide ilk çalışan sürümün oluşturması sırasıyla 322.271,
460.855, 1.030.111, 2.446.186 ve 7.412.047 komut. Her boyda on
yazma, beş boşaltma. Mutlak maliyette en gerideki üç işlem D5000
taşıma, oluşturma ve silme. Açma yerine tam içerik okumayı ölçtüm.

## 6. Kısa kapı

`calistir_ext258` ilk koşu 11,30 sn. 35 + 92 kesinti, bozuk imajda üç
ret, 128 rastgele işlem, 20 komut penceresi, beş ölçüm bozması geçti.
60 sn sınırını aşabilecek uzun zincir ve sürücü kopyası deneyleri ayrıdır.

## Ek havuz, ikinci tur

Hedef ad bir kez baytlara çevriliyor. Doğrulanmış kaydın diskteki
inode'u boş yuvayı ayırıyor. D5000 taşıma 6.675.310, oluşturma
3.616.772, silme 3.590.863 komuta indi. EXT258 11,18 sn, FS251 geçti.

## Ek havuz, üçüncü tur

Dört baytlık ad denetimi ile D5000 taşıma 5.725.050, oluşturma
3.141.693, silme 3.115.683 komuta indi. Önceki tura göre sırasıyla
%14,24, %13,14 ve %13,23 azalma. EXT258 14,90 sn, 69 + 92 kesinti,
altı büyüme sınırı, 15 bozuk girdi reddi. Sürücü kopyalarında
11/11 bozma kırmızı (50 sn). FS251 6,67 sn, 21 bozma. Köprüde kart
ve 323 test geçti.

## Kapanış ölçümleri

- Son sürümde 50.000 işlem 34,71 sn, on çıkış imajı temiz. Önceki
  koşuyla bütün işlem sayıları ve 4.370 son dosya sayısı aynı.
- `calistir_aygit247` 23,02 sn, 103 bozma, 101.000 istek geçti.
- `calistir_bm_x86_disk` 476 sn, 21 güç kesintisi, büyük SATA, NVMe ve
  USB dosyaları geçti. mdir kurulu olmadığından uzun FAT adlarında
  mevcut kâhin `fsck.fat -nl` kullandı.
- `calistir_bm_x86_kabuk_tahliye` 160 sn, 150 tur, dört tahliye.
  Süreçte artış yok. Kabuk 2.197.696 baytta kaldı.
- `calistir_kem_os_arm` 27 sn, beş açılışta disk ve dosya sistemi geçti.
  Standart konukların RAM'i en çok 1 GiB olduğu için beşinde de
  [24] üst bellek deneyi açıkça atlandı.
- `calistir_kapi_kayit` 1.318 canlı satır, 1.064 farklı kapı.
  `calistir_kapi178`, `calistir_kapi_kapsam` (631/631), `calistir_tarif_tasinabilir`
  (227 dosya), `calistir_sabotaj158` (1.159 kayıt, 430 çözülemeyen,
  sıfır hata) ve `calistir_belge_baglari` (163 belge) geçti. Geniş
  takımın yaşı için yerel ölçüm yok. 158 envanteri günceldi.
- `calistir_uretilenler` ön denetiminde yalnız üretilen yüzey haritası
  bayat çıktı. Yenileme en son tek ayrı commit için bırakıldı.
- Son ek sınamada üçlü dolaylı boy ve alan tükenmesi de kapsandı.
  İki boş blok kalınca üç blokluk büyüme reddedildi. İmaj temiz ve
  değişmeden kaldı. `calistir_ext258` 13,21 sn, toplam 17 olumsuz
  deneme. `tests/ext258/boz.py` 78 sn, 13/13 kırmızı. Bu deney
  kısa kapının dışında. `calistir_fs251` 9,82 sn, 24 pencere, 21 bozma.
- Dalga 251 ölçümünde `--surum uc` tarihî f9872d63d sürümünü,
  varsayılan `guncel` çalışma ağacını kullanıyor. İki kez 24 pencere
  ölçtüm. D5000 eski oluşturma ve silme retleri 28.235 ve 28.301,
  güncel başarılı işlemler 3.109.243 ve 3.090.544 komut. Bu ölçümde
  258'in iz yazıcısı yok. `iz251.py` 100 işlemde üç imaj ve ham izin
  tarihî tabanla bayt bayt aynı olduğunu doğruladı.
- `uretilenler_yenile` yalnız `belgeler/KAPI_YUZEY_HARITASI.md`
  içindeki kapı sayısını 485'ten 486'ya çıkardı. Son denetimde 65/65
  güncel. `lint` uyarısız geçti. Kayıt, 178, kapsam, belge, tarif ve
  sabotaj kapıları da yeniden geçti. Sabotaj kapısının yerleşim önkoşulu
  geniş koşum kaydı bulunmadığı uyarısını verdi. Yerleşim bu koşuda
  doğrulanamadı. Paralel koşum kuralıyla tam, geniş ve dayanıklılık
  takımları çalıştırılmadı. Görev kaydı aynı, dal değişmedi.
