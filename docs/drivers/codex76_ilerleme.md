# Dalga 76 · H6

Başlangıç 48f045ed. Dalga 75 tabanı korunuyor. Kök Makefile tüm takımı
seçtiğinden include ayrı hazırlık commit’i 9664cbb0. Kayıt (292 kapı)
ve seçici geçti.

## 1 · Taşıma ölçümü

QEMU x86_64 TCG, OVMF, std VGA, 512 MiB. Süre QMP cont ile ilk
KABUK_HAZIR arasında, aynı koşucu üzerinde birer gözlem.

| Derleyici | MASAUSTU.ELF (B) | KEMGU.RD (B) | Boş (s) | Dolu (s) |
|---|---:|---:|---:|---:|
| kemgu | 1356880 | 2408137 | 18,81 | 20,97 |
| codegen | 1333424 | 2384681 | 21,16 | 21,08 |

Altı grafik uygulaması masaustu.kem içindeki menü dallarıdır. Tek ELF
tümü için yeterli. ILK.TXT ile boş paket 1050762 B. En büyük gövde
2408009 B, sınır 16773120 B. KEMRAM1 seçildi. Zaten ayrı imzalanıyor
ve aktarımı sığıyor. Tek ölçümdeki süre farkı performans garantisi vermez.
İki konuğun da ls çıktısında MASAUSTU.ELF, GOP 1280 800 5120 1 ve
RAMDISK ag 67108864 imzali vardı. Önyükleme bölümü yoktu. Elle açma
“masaustu sistem dosyasi veya ekran yok” döndürdü. Boy kapısının
sınırını onda bire indiren mutasyon bir kez eşleşti ve kırmızı verdi.

1024×768 tekrarı iki derleyicide de boş ve dolu imajla geçti.
Seçici 9664cbb0, dört kapı, rc=0. Süre yaklaşık 8 dk.

## 2 · İmzalı başlatma

KEMRAM1 bağlanırken ELF özeti ve yalnız "ac" + LF içeren MASA.CFG
okunur. PXE’de sonradan yazılan ELF başlatılmaz. ELFsiz, değiştirilmiş,
imzası bozuk (USB ve NVMe üzerinde ELF var), elle ve otomatik açılış
iki derleyicide sınandı. Otomatik ayar kontrolünü kaldıran çekirdek
(grep 1) kapalı olma denetiminde reddedildi. Kayıt 293 kapı.
Seçici 8feb20c9, 12 kapı. İlk iki seçimde rc=2 yalnız yeni kapıda.
İlkinde yaz var olan dosyayı değiştirmedi. Büyük ELF silme deneyi
FAT zincir sınırına geldi. Değiştirme için 13200 bayt merhaba.elf
silinip aynı adla başka içerik yazıldı ve cat ile okundu. İkincisinde
komut kabulü ve kapanış için ayrı KABUK_HAZIR olayları gerekti.
Düzeltmeden sonra tekil PXE kapısı rc=0. Son seçim rc=0.

## 3 · İlk kare

İlk tam çizimden sonra grafik sahibinin bildirimiyle tek hazır satırı.
Kâhin ilk satırda VM’yi durdurup gövdeyi ve çubuğun ilk 192 sütununu
karşılaştırır. Çizimden önce bildiren ELF (grep 1) “hazır anında
eksik masaüstü” ile reddedildi.
taban=9bf7783b rc=0

## 4 · Kipler ve satır adımı

OVMF 1024×768, 800×600 ve 640×480 BGR kiplerinde gövde piksel piksel,
çubuk ilk 192 sütunda ölçüldü. QEMU satır sonuna dolgu eklemedi.
Bu yüzden gerçek dikdörtgen döngüsü iki derleyiciyle konakta da koştu.
28 bayt hedef adımı, 20 bayt kaynak adımı ve üç piksellik kopyanın
her satır adresi doğrulandı. Hedef adımını 12 yapan mutasyon (grep 1)
C çalıştırmasında rc=1 verdi.
taban=7457b94d rc=0

## 5 · GOP özeti

GOP’dan satır adımı ve biçimiyle RGB geri okunuyor. Masaüstü istekleri
ve yönetici kabuğundan ekran ozet için duvar, saat dışındaki çubuk,
etkin başlık ve içerik örnekleri QMP ve PSF modeliyle eşit.
Ayrı çekirdeklerde bir piksel sağa kayma çubukta, kullanıcı sürecinin
gerçek çizim tamponunu kullanma duvarda kırmızı verdi. İlkinde bir
eşleşme, ikincisinde adres aktarımı ve okuma için birer eşleşme.
taban=6d386e8d rc=0

## 6 · Seri kayıt

H5 genel denetleyicisi ile ayrı H6 tablosu birlikte kullanılıyor.
Kayıtlı QEMU kesiti ve iki canlı otomatik açılış geçti. H5 yalnız G6
için olan dört satırı QEMU’da atlar. Kesik satır denetimi çıkarılınca
(grep 1) son LF’si eksik kayıt rc=0 verdi. Sağlam denetleyici rc=2
ile reddetti. Bellek tablosuna aynı anda en çok altı 512 MiB konuk
kaydedildi.
taban=808b20e7 rc=0
