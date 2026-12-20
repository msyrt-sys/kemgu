# Dalga 73 ilerleme notu

## 1. Ölçüm

Taban efc6c6b6, görev 89c9ba54. KEMUPD2 başlığı 128 bayt. Gövde sınırı
16 MiB − 4096, tablo 4 + 52 × dosya sayısı. Çekirdeğe ek en çok 15
8.3 adlı, aynı mimariden ELF64 dosyası var. EFI ag_dogrula tek kayıt
bekliyor. ag.h IPv4 TFTP READ_FILE (1400), 32 MiB yığın, Ed25519 ve
SHA-256 denetimi sonrası ELF 184. baytta. Hatalı çekirdek açılışı durdurur.

Acilis v1 ilk 192 bayt, bilgi sayfası 4096, PXE1 +1704. UEFI haritası
alan 9–12. Çerçeve ayırıcı yalnız tür 3/4/7 kullanıyor. LoaderData (2)
4 GiB altında korunur. ESP ramdisk.img yolu 1 KiB–128 MiB, sektör
hizalı, MBR/GPT içindeki FAT32 bölümlerini arıyor. /ram bağımsız
düğüm tablosu (8 sayfa, kurulu sistemde 4096). Ağ diski için ham FAT32
ve ayrı imzalı dosya seçildi. Böylece çekirdek paket biçimi değişmez
ve disk reddi çekirdeğin açılmasını engellemez.

Dalga 58 kapısı iki derleyicide toplam 20 QEMU koşumu, rc=0.
Sağlam indirme 1170/1027 ms, ELF 3211624/3457376 bayt.
İmza ve gövde bozma beklenen reddi verdi. İlk doğrudan çağrıda x86
nesneleri eksikti, Make önkoşullarıyla giderildi.

Seçici 1 · 89c9ba54 · 2 kapı · rc=0.

## 2. İmzalı disk

KEMRAM1 ayrı TFTP dosyası. 64 bayt başlık, Ed25519 imzası ve SHA-256
ile bağlı gövde. Sürüm hem EFI hem doğrulanmış KGU ile aynı olmalı.
Gövde 8 bayt açılmış uzunluk ve ham FAT32'nin son sıfırları atılmış
halidir. Aktarım sınırı 16 MiB − 4096, açık sınır 128 MiB. Dizin
üreticisi 64 MiB, 8.3 adları. EFI bilgi sayfasında +1712 ve +1720
adres ve boy. /mnt/agram ayrı tutulur, geçici /ram davranışı korunur.
Disk önbelleği bu seçenekle kullanılamaz.

fsck.fat -n ve dalga73_imaj.py geçti. SHA-256 alanını sıfırlayan
üretici mutasyonu AssertionError verdi. Her iki QEMU çekirdeğinde
test.txt okundu, yaz ile yeni son.txt oluşturulup yeniden okundu.

Seçici 2 · e0652ed6 · 11 kapı · rc=0.

## 3. Açılış ve durum

RAMDISK ag 67108864 imzali, yazılabilir bağlama satırı ve donanım
raporunda BOLUM /mnt/agram 0 131072 görüldü. sistem durum aynı boyu
bildiriyor. Yalnız build altında sektör sayısını bayt diye döndüren
çekirdek derlendi. QEMU kâhini 131072 değerini reddetti, aslı geçti.

Seçici 3 · 59346147 · 6 kapı · rc=0.

## 4. PXE kâhini

Dalga 58 OVMF girişinden her derleyicide sağlam, imzasız, yanlış
anahtar, bozuk gövde, eski sürüm ve kısa dosya olmak üzere toplam 12
koşum geçti. Tümünde kabuk hazır ve yazılabilir model USB/NVMe GPT
imajlarının açılış öncesi/sonrası SHA-256 değerleri eşit. Yalnız
sağlamda dosya okuma, oluşturma ve geri okuma başarılı. Geçici
ag.kem kopyasında Ed25519 denetimini atlamak imzasız olguda RED
beklentisini kırdı. Ana dalga kuralına göre ara takım 10'dan sonra.

Seçici 4 · 8533577c · 6 kapı · rc=0.

## 5. Kök seçimi

Ağ diski varken /ram aynı FAT32'ye gider. Gizli Hat yalnız açık
seçimle RAM kullanır. Kök değişince kip sıfırlanır. PSK, defter
üretim hedefi, sektör yazıcısı ve alıcı aynı bölümde kalır. Hibrit
güven kaydı kalıcı kökle sınırlıdır. İki derleyicide PXE altında
varsayılan USB yokluğu, hatalı kök, RAM PSK, dizin çakışması ve USB'ye
dönüş sınandı. RAM koşulunu tersleyen geçici derleme varsayılan kök
denetimini kırdı. QEMU işlemcisi rastgele kaynak için max seçildi.

Seçici 5 · 40295b6e · 11 kapı · rc=0.

## 6. OTP tanığı

İmajın içindeki seçim biti tek başına geri yüklemeyi göremez.
KEMRAM1 doğrulaması sonrası UEFI'de 64 kimlikli sınırlı, kalıcı
liste ve KGDEFTER1 başlığında oturum mührü birlikte kullanılıyor.
İmleç kaydı hâlâ malzeme okumasından önce. İki derleyicide uyarı,
ilk seçim, aynı oturum ve aynı OVMF değişkenleriyle yeniden açılışta
ret geçti. EFI kopyasında listedeki eşleşmeyi etkisizleştirmek ikinci
açılışı yanlış kabul ettirdi. Kayıt geri alınırsa koruma kaybolur.

Seçici 6 · 2169a649 · 14 kapı · rc=0.

## 7. Deney çifti

gizli_ramdisk.py yalnız yeni dizinde iki rolü ayırır, 48 baytlık
geçici PSK üretir ve başlık CRC'lerini yeniler. Test A/B ayrımını,
FAT okumasını, imleçleri, izinleri ve üzerine yazma reddini ölçtü.
İşaret yerine sıfırlar üreten mutasyon kırmızı. Ham imaj ve RD
çıktısı 0600. İmza anahtarını içeren dizinin paketlenmesi yasak.

Seçici 7 · 4704a1c5 · 6 kapı · rc=0.

## 8. Gerçek iki konuk

test-dalga73 iki derleyicide geçti. PXE için yalıtılmış kullanıcı
ağı, veri için ikinci kart ve socketpair kullanıldı. x86 RAM A ile
ARM FAT B arasında Merhaba, Selam ve her kipte farklı 1 MiB dosya.
B FAT içerikleri, iki tarafta sayaçlar, telde 2054 çerçeve, PSK
durum sorgusu ve B'de harcanmış 1081457 bayt kontrol edildi.
Taze QEMU ile aynı EFI değişkenleri ve aynı imaj yeniden açıldı.
Bölüm 6'daki liste eşleşmesi mutasyonu bu ikinci seçimde kırmızı.

Seçici 8 · f46c8d2d · 8 kapı · rc=0.

## 9. Donanım planı

g6_dalga73_sinama.md hazır. Betik blokları bash -n, Dalga 66 belge
kâhini ve beklenen satır denetimi geçti. Boş dinleme adresli örnek
reddedildi. G6, canlı PXE, fiziksel disk ve SOL üzerinde işlem yok.

Seçici 9 · e87e3722 · 2 kapı · rc=0.

## 10. Birleşim ve kapsam

origin/main 3195dd3f ile birleşim ff3f35e4. Bölüm 9 sonu 544833ca
ile seçici önizlemesi, ana daldan gelen test/cg_korpus, test/moduller
ve test/olcum girdileri için test_tumu seçti. Bu yollar kapsam dışı.
Araya takım sokmamak için bölüm 10 seçicisinin tabanı birleşim
commit'i. Ana dal değişiklikleri hemen sonraki ara takıma dahil.

Dalga 43 envanteri görev metnini ilk commit 89c9ba54 ile denetliyor.
Önceki commit'e göre denetleyen mutasyon görev dosyasını reddetti.
Lint ve yüzey haritası geçti. 2133 KEMGU kaynağı kapsandı.

Birleşimden sonra test-dalga73 kapısı iki derleyicide geçti.
Disk koruması, yeniden açılış ve iki konuklu aktarım yeniden sınandı.

Seçici 10 · ff3f35e4 · 3 kapı · rc=0.

## Ara tam takım 10

6fbfb1bc üzerinde `make -j10 --output-sync=target test_tumu_olcum`
yerel koşumu 269 kapı, 24 dk 20 sn, rc=0. Kilit beklemesi dahil
12.37–13.04. Geçici dizin önce 0, sonra 0. Rapor ARM ağ ve x86 boru
dahil bazı süre bütçelerinde uyarı verdi. Bir alt test skipped=1
bildirdi. Tavan ve bütçelerde değişiklik yok.

## Ek 1. Yenileme

Yalnız tasarım ve Python kâhini. Hatalı imza, bozuk gövde, kısa veri,
eski/eş sürüm, meşguliyet ve gizli dizininde önceki nesne korundu.
Eş sürüme izin veren mutasyon reddedildi. Canlı komut eklenmedi.

Seçici ek 1 · 6fbfb1bc · 6 kapı · rc=0.

## Ek 2. ARM64

İşaretli ek FAT32 bölümünü salt okunur VirtIO kaynağından okuyan ve
2 MiB değişikliği RAM'de tutan kök. İşaretli A defterinin reddi,
PSK, yeni dosya, tekrar okuma,
ikinci açılışta kaybolma ve ham kaynak SHA-256 eşitliği iki derleyicide
geçti. Yuva kaydını silen mutasyon geri okumayı bozdu. QEMU virt ölçüldü.
Pi ölçülmedi. Kalıcı tanık sağlanmadığında RAM OTP seçimi reddedilir.

Seçici ek 2 · f4537baa · 10 kapı · rc=0.

## Son tam takım

Dalga 71 ana dala girdikten sonra origin/main 54eb01d5 ile birleşim
8bf6d524. Kılavuz ve türevleri yeniden üretildi, aynı içerik çıktı.
Kapsam 30 yol, lint ve git diff --check geçti. Dalga 73 sürücü kapısı
iki derleyicide eklerle birlikte geçti.

`make -j10 --output-sync=target test_tumu_olcum` yerel, 268 kapı,
1 sa 21 dk 43 sn, rc=2. Başlangıçta 0 geçici dizin, sonda başarısız
kapılardan 5 tanı dizini. İki takımda da koşucu testlerinden shellcheck
gerektiren bir test atlandı. Derleme ölçümü iki takımda da geçti.
İkinci takımda dört kırmızı kapı görüldü. Yeni takım kuralındaki
iki koşum sınırına uyuldu. Ayrı tekrarlar bu sonucu değiştirmez.

| Kapı | Ara takım | Son takım |
|---|---|---|
| calistir_bm_x86_paket | geçti | Son hata satırı geldiğinde kapanış beklenen çıktısı erken kaydedildi |
| calistir_bm_x86_acilis_suresi | 470,6 ve 506,3 ms | İkinci derleyici 654,4 ms, sınır 650 ms |
| calistir_arm_smp_paralel | 2,613 kat | 1,437 kat, alt sınır 1,50 kat |
| calistir_arm_smp | TCG GICv2 dört CPU 100,4 Hz | Tekrar ölçümünde bir CPU 71,7 Hz, bant 75–125 Hz |

### Kapanış düzeltmesi

Kısmi seri akışta eski koşul 21. baytta erken kabul etti. Hazır
satırıyla birlikte sonu arayan koşul bütün yarım önekleri reddetti.
`make calistir_bm_x86_paket` üç bağımsız koşumda rc=0 verdi.

### Zamanlama kapılarının bağımsız tekrarları

Her kapı tek hedefli make komutuyla üç kez çalıştırıldı. Diğer
oturumların yükü kontrol edilmedi. Eşikler ve derleme tavanları aynı.

| Kapı | rc 1 / 2 / 3 | Son ölçümler |
|---|---|---|
| calistir_bm_x86_acilis_suresi | 2 / 2 / 2 | C ve self için ms cinsinden 884,1 ve 1184,4 · 833,6 ve 849,2 · 628,8 ve 693,4 |
| calistir_arm_smp_paralel | 2 / 0 / 0 | 0,964 · 1,603 · 1,871 kat |
| calistir_arm_smp | 2 / 2 / 2 | TCG GICv2 bant dışı en düşük konuk hızları 62,9 · 68,8 · 49,9 Hz |

### Dalga 72 ve son seçici

İkinci takım sırasında Dalga 72 ana dala girdi. c99c72fc ile
ae3ae82d üzerinde birleşildi. Dalga 72'nin editör kodu aynen
korundu, ortak envanterde iki görev de kayıtlı. 19 editör testi,
yüzey haritası, lint, UART merhaba ve kapsam denetimi geçti.
Görev metni 89c9ba54 ile aynı. PR farkında 31 dosya bulunuyor.

`make test_secili TABAN=c99c72fc` bütün PR farkı için 18 kapı seçti,
rc=0. Bu seçim düzeltilen paket kapısını da kapsıyor. Son takımda
eşik dışı kalan üç zamanlama kapısı bu 18 kapı içinde yer almıyor.
