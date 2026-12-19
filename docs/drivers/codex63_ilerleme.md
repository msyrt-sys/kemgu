# Dalga 63 · G6 ve Okuyucu T5

Spark, 19.12.2026. Bölüm seçicileri git'in geçici dalsız kopyalarında,
önceki bölümün commit'ine göre çalışır. İlk taban d1160843.

## 1 · 16.10

QMP ve ESP ile iki x86 derleyicisi geçti. ARM64 iki derleyicide yüksek ve düşük BAR üzerinden 1024 bayt, sıfır yazma ve aygıtsız durum geçti. Üst 32 biti sıfırlayınca BAR geri okuma hatası ve kapı rc 1.

## 2 · 16.11

16 KiB, 8 GiB, G6 adresi, bozuk üst yarı, hizasız adres ve delikli maske iki derleyicide sınandı. Üst yarı sınırını kaldıran mutasyon çıkış 5 verdi. Q35 geçti.

## 3 · 16.13

Kılavuz ve yardım dizini yenilendi. İki çekirdeğin ESP raporu QMP ile karşılaştırıldı. Yüksek yerine düşük yazınca 0xc040004000 için rc 1.

## 4 · 16.14

Linux eşlemesi uygulamadan önce yazıldı. Yerel Linux başlıkları kullanıldı, tam kaynak yok. CRST, STATESTS ve durdurulmuş halka işaretçileri iki QEMU turunda doğrulandı. CORB kapalı mutasyonu rc 1.

## 5 · 16.15

RUN onayı yapay olarak geciktirildi. İki derleyicide ikişer ses denemesi geçti. Kurtarmayı kapatınca HDA akis SRST zaman asimi ile rc 1. İlk kâhin kapanışta denenen komutları beklenen günlüğe eklemiyordu, tam satır denetimi eklendi.

## 6 · 16.17

ses rapor komutu ve yardım eklendi. Gerçek hda-duplex 0, kimlik 1af40022, yol 3 2. STATESTS deneyinde 2 yanıt vermedi ve iki derleyicide ses dene geçti. Eksik yanıt satırı rc 1.

## 7 · 16.19

G6 seri hattı ve diğer HDA aygıtları için çekirdek günlüğü ayrıldı. QEMU seri tanı deneyinde 7 adım ve 1001,95 Hz, genlik 7000 iki derleyicide geçti. Yanlış adım numarası rc 1.

### 6 ve 7 için yardım düzeltmesi

Kılavuz dizini güncellendiğinde ayrı kabuk yardım verisi eski kaldı. Bölüm 6 seçicisi belge15 ile rc 2 verdi. dalga27_yardim.py --yaz ile ürettim. 5. bölüm tabanından iki bölümü yeniden ölçüyorum.

## 8 · 16.21

DET 0/4 boş, DET 1 en çok 100 yoklama, DET 3 bağlı. Ortak blok kaynağı değiştirilmedi. QMP ile tüm boş portlar ve çalışan kabuk iki derleyicide doğrulandı. DET 0 çıkarılınca rc 1.

## 9 · 16.23

Seyrek 1 GiB ESP ve 237 GiB ext4 ile iki çekirdek açıldı. PANIK satırı normal tahsis. QMP sıfır yazma, imaj bölgeleri aynı. tanınmadı etiketi silinince rc 1.

## 10 · 16.24

BPB bit 0 ile FAT[1] bit 27 ayrı denetlendi. Temiz ve yalnız FAT kirli imajlar C ve self üzerinde geçti. Temiz kapanış bitini ters yorumlayınca temiz imaj rc 1.

### Bölüm seçicileri

Bölüm | Taban | Kapı | rc
---|---|---|---
1 | d1160843e0 | 8 | 0
2 | 0cf0021d12 | 6 | 0
3 | d87107dcca | 4 | 0
4 | 941ec401f3 | 4 | 0
5 | 93ed102899 | 6 | 0
6 | 46a671c033 | 6 | 2
7 | 4553c5f2f0 | 6 | 2
8 | 69d3cd702f | 7 | 0
9 | 9b1eea9248 | 6 | 0
10 | af883c2d12 | 6 | 0
6 ve 7 düzeltme | 46a671c0 | 6 | 0

6 ve 7 için eski yardım dizini belge15 kapısını kırdı. Dizin yenilendi ve ortak seçici geçti. dalga55-cavs kapısı artık yedi yeni seri satırı QMP adresleriyle denetliyor. C ve self geçti.

## Ara tam takım 10

Spark 58180709, 16.30–16.57. `make -k -j10 --output-sync=target test_tumu_olcum`
143 ile kesildi. Son rapor üretilmedi. build/zaman.tsv içinde 264 ayrı
çalıştırma kapısının 263'ü başarılı. Kayıtsız kalan calistir_kem_os_arm_ag
ayrı koşuldu ve geçti. Bu sonuç tam yeşil takım sayılmadı.

calistir_bm_x86_log iki derleyicide de kırmızıydı. Aygıt olmayan
konukta fazladan bir günlük satırı seri ile halka arasındaki düşen satır
sayısını değiştiriyordu. 7. bölümdeki günlük yolu kaldırıldı. İz yalnız
G6 seri hattına gidiyor. Bu kapı tek başına düzeltmeden sonra üç turda
C ve self ile geçti. Seçiciye günlük kapısı eklendi.

Doğrudan PCI okuyan sabit disk tarayıcısından önce NVMe adresi ölçülen
pencereyle karşılaştırıldı. Uygulanan AHCI portlarının her biri ABAR
boyuna karşı denetlendi. dalga63-red ile dar pencere, DET 4 ve sürekli
DET 1 iki derleyicide doğrulandı. dalga63-pci, dalga63-ahci ve dalga63-wav
yeniden geçti. Korunan ortak blok kaynağı değişmedi.

## 11 · 17.05

C ve self ile kutu konak ve QMP piksel kâhinleri, dalga59-css ve dalga61-stil geçti. Kesik uzunluğu 3 yerine 4 kat olunca fark (4, 20, 132, 68), rc 1.

## 12 · 17.05

İki derleyici, iki sayfa, kaydırma, geri ve ağ isteği yapmadan geçiş. Sekiz yuva doluyken dokuzuncu reddedildi. Kaydırmayı sıfırlayan mutasyonda Konu 1 görünmedi, rc 1. Kılavuz ve yardım yenilendi.

## 13 · 17.10

C ve self, 10 gezinme, 8 istek, tek koşullu 304. En eski B tahliye edildi. no-store kaldırılınca E isteği eksildi, rc 1. Konak testi Age, Vary, taşma ve doğrulayıcı biçimini denetledi.

## 14 · 17.10

İlk denemede ilerleme sayacı yalnız işlem çıkışında çiziliyordu. Etkin aktarımda çizim yenilendi. İki derleyiciyle 512 bayt sonrası iptal, kayıt reddi, 65536 bayt tam eşleşme, 65537 ret, ad ve mevcut dosya koruması geçti. Gizli ad yasağı kalkınca konak testi çıkış 4.

## 15 · 17.14

Yerel NXDOMAIN, bağlanılamayan port, güvenilmeyen TLS ve HTTP 503 için hata sayfalarının hücreleri C ve self ile doğrulandı. F5 yeniden GET gönderdi. F6 mutasyonunda Yeniden açıldı görünmedi, rc 1.

## 16 · 17.14

dalga63-konak iki derleyicide 27 tarayıcı kaynağı ve 3 T5 testinde sıfır güvensiz blok gösterdi. Genel envanter 110 kaynak ve 133 blok. Belgedeki sekme boyu 100457 olunca denetim rc 1. SOL gözlem adımları ve ayrıcalıklı erişimler belgelendi.

## 17 · 17.19

İki TCG konuğu, CPU 0 ve 1. Tüm satırlarda doluluk 1,00, yük canlı, rc 0 ve tam sonuç. Ek dalga63-red turu günlük düzeltmesini içeren kopyada koşuldu. İki günlük grubu birlikte denetlendi. Sekme başarı satırını silince denetim rc 1.

Kapı | Süre (sn)
---|---:
dalga63-pci | 31.94
dalga63-akis | 138.45
dalga63-kodek | 155.62
dalga63-wav | 160.62
dalga63-ahci | 28.9
dalga63-buyuk | 30.31
dalga63-durum | 54.74
calistir_dalga27_arm_nvme | 157.99
dalga55-cavs | 194.31
dalga63-konak | 11.87
dalga63-okuyucu | 620.52
dalga59-css | 11.73
dalga63-red | 27.38

### Bölüm seçicileri

Bölüm | Taban | Kapı | rc
---|---|---|---
10 düzeltme | b6080d2c | 7 | 0
11 | bbde425839 | 5 | 0
12 | add289a509 | 5 | 0
13 | 5f5578770a | 5 | 0
14 | d4e1cefa7a | 5 | 0
15 | 58bc56803f | 5 | 0
16 | 1a54e5c159 | 4 | 0

## 18 · 17.22

C ve self QMP karşılaştırması NVMe, AHCI, HDA ve boş I219 dizisini doğruladı. Araç sıralamayı yok saydı, HDA durum değişimini ve eklenen örnek I219 kaydını buldu, yinelenen BDF için rc 2. Yüksek adres bayrağını ters çevirince QMP rc 1.

### Bölüm seçicileri

Bölüm | Taban | Kapı | rc
---|---|---|---
17 | 8e7e935e80 | 5 | 0
18 | 69bde6edae | 6 | 0

## 19 · 17.28

C ve self, doğrudan ve göreli kaynak, geçersiz adres ve yedek metin geçti. Bağlantı kimliğini kaldıran mutasyon çıkış 1. Piksel beklentisinde boşluk altı düzeltildi. Otomatik istek yok, Tab ve Enter sonrası tek GET, onay sonrası 512 bayt FAT üzerinde bire bir aynı. Lint görev dosyasını d1160843 ile karşılaştırıyor. Ek havuzun ARM64 sınaması 1. bölümde tamamlandı.

### Ek havuz ve birleştirme

19. bölümün seçicisi 727417f92a tabanından 5 kapı seçti, rc 0.
Köprü 295 test geçti. 17–19 arasında tam takım koşulmadı.
`git merge origin/main` ile 131bf2ad ana dalı 085d585a içinde
birleşti. Son koşu öncesi tekrar denetlendi.

Ek yük taramasında CPU 0 ve 1 üzerinde iki TCG konuğu çalıştı.
PCI ve JSON 31,87 sn, dört T5 konak testi dahil konak kapısı
15,14 sn ve ses indirme 62,83 sn sürdü. Üçünde de doluluk 1,00,
yük canlı ve rc 0. Yenilenen iki kapı ve ek ses kipi önceki
kayıtlarla birlikte 13 kapının tüm başarı satırlarını sağladı.

`make -j4 -k --output-sync=target -f tests/drivers/Makefile.drivers test-dalga63`
geçti. İki derleyicide sekiz G6 kipi, BAR birim testi, üç ARM NVMe şekli,
altı T5 QEMU kipi ve dört T5 konak testi doğrulandı. 27 tarayıcı
kaynağı ve dört T5 testinde güvensiz blok yok. Önceki dalgalardan
çerez, gönderim, stil, geçmiş, kayıt, hedef ve ölçek için 14 QEMU
koşusu ve dalga62-konak geçti. Genel test-drivers kapsam dışındaki
eski SSH hedeflerini içerdiğinden dalga kapıları kullanıldı.

## Son tam takım

Spark 085d585a, 19.12.2026 17.33.31–18.00.25.
`make -k -j10 --output-sync=target test_tumu_olcum` rc 0.
26 dk 54 sn, zaman raporunda 264 kapı. Başarısız kapı yok.
kapilar.tsv içinde calistir_lexer_test iki satırda yer alıyor.
Önbellek olarak kaydedilen calistir_uart_merhaba_bare_metal
ayrıca tek başına çalıştırıldı, rc 0. Ara takımda sorun görülen
x86 günlük ve ARM ağ kapıları son takımda geçti.

Geçici dizin sayısı 0 → 0, build boyutu 85254144 bayt azaldı.
Günlükteki 18 büyük harfli ATLANDI ifadesi beş düşük bellekli
konuk, on iki artımlı derleme sayacı ve bir Lean açıklamasıdır.
Süre uyarıları aşağıda. Derleme belleği ve süre tavanları değişmedi.

| Kapı veya grup | Ölçülen sn | Bütçe sn |
|---|---:|---:|
| calistir_kem_os_arm_ag | 410,865 | 60 |
| calistir_bm_x86_boru | 348,493 | 179 |
| calistir_cekirdek_onbellek | 164,670 | 138 |
| calistir_bm_x86_apic | 976,641 | 412 |
| calistir_bm_x86_cok_surec_cocuk | 875,603 | 408 |
| calistir_bm_x86_kaynak_cocuk | 836,383 | 533 |
| calistir_bm_x86_kaynak_editor | 771,015 | 600 |

Lint ve origin/main karşısında 54 yolun kapsam denetimi geçti.
Görev dosyası d1160843 ile aynı. Fiziksel G6 ve SOL ölçümü yapılmadı.
Son takımdan sonra yalnız bu kayıt güncellendi. İkinci onay takımını
entegrasyon betiği çalıştıracak.
