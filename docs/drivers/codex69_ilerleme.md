# Dalga 69 ilerleme günlüğü

Başlangıç cbebb5da, 20 Aralık 03.23 (İstanbul), aarch64. Bölüm kapısı
`make -f tests/drivers/Makefile.drivers test-dalga69`. Seçici her bölümde
önceki bölümün son commit'i ile `make test_secili TABAN=…` kullanır.

## 1. Çerçeve

İki derleyicide 24 bit kimlik, uyum bayrağı, kırpma, CRC, eksik imza
alanı uzunluğu, bozuk ve yarım akıştan dönüş sınandı. CRC_EXTRA adımı
silinince çalıştırma rc=2. Görev dosyası özgün commit ile envantere eklendi.
Seçici 113 hedef, rc=0 · 04.02

## 2. Ortak mesajlar

11 ortak mesaj için bağımsız CRC vektörleri, yük geri okuma, bozuk
yük, bilinmeyen tür ve boy reddi. BATTERY_STATUS ekini 155 yapınca
çalıştırma rc=6. Sürücü seçimine köprü, T045 ve iki mimari eklendi.
Seçici 7 hedef, rc=0 · 04.09

## 3. MAVLink imzası

SHA-256'nın ilk altı baytı Python hashlib ile eşleşti. İmzasız paket,
altı ayrı imza bozulması, yanlış hat, zaman penceresi, anahtar boyu
ve tekrar sınandı. Eşit damgayı kabul etme mutasyonu rc=10 verdi.
Seçici 6 hedef, rc=0 · 04.17

## 4. Telsiz

COBS, uzunluk, taşma, sıfırlı yük, kayıp, bozulma, geç gönderim ve
kopya testleri. Kısa bildirilen boyu kabul etmek rc=3 verdi. C69-001
ve 57600 bit/sn maliyet hesabı kaydedildi.
Seçici 6 hedef, rc=0 · 04.26

## 5. Köprü

QEMU virt üzerinde uçuş ve telsiz için iki bağımsız UART, konsol PL011.
Her iki derleyicide Python'ın ürettiği KG1 kaydı ile telemetri ve uçuş
hattındaki istek birebir aynı. İki imza ve iki tekrar reddi. İzinli
komut kimliği karşılaştırmasını genişletince çalıştırma rc=13 verdi.
Seçici 13 hedef, rc=0 · 04.37

## 6. Kopuk bağlantı

Üç saniye sonunda KOPUK, geçerli imzalı komutun dahi iletilmemesi,
canlılık sonrası yalnız son telemetri. İki derleyicide 1000 paketlik
birim deneyi ve QEMU. Eşitlik sınırı kaldırılınca rc=2.
Seçici 10 hedef, rc=0 · 04.47

## 7. Yer istasyonu

COM2 üzerinden istek ve COMMAND_ACK, ham izleme ve tutum, konum,
batarya ve kaçış karakterlerinden arındırılmış durum özeti. Denetim
karakteri alt sınırını indirince rc=6. Kullanıcı talimatı gereği ara
tam takım bölüm 10 sonrasında.
Seçici 11 hedef, rc=0 · 04.56

## 8. İki konuk ve benzetici

x86 COM2 ↔ ARM seri kartı ↔ Python. Her derleyicide beş HEARTBEAT,
50 ATTITUDE, ayrı deneyde bir imzalı COMMAND_LONG ve bir COMMAND_ACK.
Benzetici her 11 adımda bir kalp atışı çıkarınca zaman dizisi denetimi
AssertionError ile kırıldı.
Seçici 6 hedef, rc=0 · 05.06

## 9. Kayıp ve tükenme

Her derleyicide 60 telemetri paketinin 3'ü kayıp, 1'inde bit hatası.
Doğrulanmış teslim 56/60 (%93,33), fazladan komut 0. İki yönün kalan
37'şer baytı tüketildiğinde iletim durdu. Konak FAT okuması imleçleri
ve sıfırları doğruladı. Normal OTP istek ve yanıtı iki diskte ölçüldü.
İlk ölçümde FAT okuyucusuna kısa ad GIZLI küçük harfle verildi, düzeltildi.
İmza doğrulaması atlanınca QEMU uçuş hattındaki karşılaştırma, imza
sonucu göz ardı edilince birim deneyi kırıldı.
Seçici 4 hedef, rc=0 · 05.16

## 10. Bağlantı kılavuzu

Mimari, tehdit sınırları, Pi kartlarının UART seçenekleri, defter
yükleme ve SHGM notu. Komutlar kullanıcı kılavuzuyla karşılaştırıldı.
Üst sınırı 341'den 340'a indirince bağımsız COBS hesabı kırıldı.
Seçici 6 hedef, rc=0 · 05.27

## Ara tam takım 10

20 Aralık, 2e1faa95, `make -k -j10 --output-sync=target test_tumu_olcum`
05.27.50–06.03.29, kilit sonrası 05.39.58'de başladı. rc=0, 264 kapı,
23 dk 30 sn duvar, 3 sa 53 dk 16 sn kapı toplamı, yeni geçici dizin 0.
18 ATLANDI satırı (harf duyarsız 46). Büyük harfliler 12 artımlı derleme
sayacı, 5 küçük RAM konuk koşulu ve 1 Lean açıklaması. ARM ağ, x86 boru
ve çekirdek önbelleği süre bütçesini aştı. Eşikler değiştirilmedi.

## Ek 1. Araç ve bileşen yönlendirme

16 çiftlik üst sınır, 1/1 varsayılan hedef ve yerel telemetriden
öğrenilen çiftler. İki QEMU ile 1/1, 2/1 ve 2/42 kalp atışları,
yalnız 2/42 için bir imzalı istek ve yanıt. Bileşen karşılaştırması
çıkarılınca rc=1.
Seçici 10 hedef, rc=0 · 06.15

## Ek 2. OTP uçuş günlüğü

55 çerçeve ve MLOG başlığı iki KG1 kaydına dönüştü. Her iki derleyicide
1581 bayt tüketim, FAT'tan okunan şifreli dosyanın birebir karşılaştırması
ve silme denetimi geçti. Aynı kimlikli defterde tüketim sıfır, çıktı yok.
Günlük sihirli dizisini değiştirince disk karşılaştırması kırıldı.
Seçici 8 hedef, rc=0 · 06.28

## 11. Teslim

`git merge origin/main` ile 2307d043 alındı. 44b8aa2d birleşiminde
sürücü alt Makefile'ındaki Dalga 66, 67 ve 69 hedefleri korundu.
Seçicide yinelenen sürücü haritası satırı düzeltildi. 47e16038'den
seçim önizlemesi main'den gelen kök Makefile nedeniyle tam takım
istedi. Ayrı bir tam takım çalıştırılmadı. Birleşimden sonraki
değişiklikler için seçici tabanı 44b8aa2d. Tüm birleşim son tam
takımla denetlenir.

### Seçici tabanları

| Bölüm | TABAN | Kod commit'i |
|---|---|---|
| 1 | cbebb5da | 802917f6 |
| 2 | 7043efbf | 94165319 |
| 3 | 41976fd4 | 812c15ef |
| 4 | 56809d48 | c4101ba0 |
| 5 | 17315461 | b9e88c02 |
| 6 | 5ae42b1b | bfe7225b |
| 7 | 1b116222 | 6c44ae2d |
| 8 | 7dc10e0f | 5d1ff3a7 |
| 9 | ca6eeb28 | a76a942f |
| 10 | 6ed64075 | 8d1a208c |
| Ek 1 | b36e1db7 | 86bfafa5 |
| Ek 2 | aba6b609 | d9423d62 |
| 11 | 44b8aa2d | 15901ff9 |

Bölüm 11 için `make test_secili TABAN=44b8aa2d` 3 hedef seçti,
rc=0 · 06.33. Birleşim sonrası `make -f tests/drivers/Makefile.drivers test-dalga69`
ve aynı dosyadaki `lint` geçti. İki derleyicide de hatasız hatta 55/55,
kayıplı hatta 56/60 doğrulandı. `git diff --check origin/main` temiz.

## Son tam takım

20 Aralık, 480bb1a7, `make -k -j10 --output-sync=target test_tumu_olcum`
06.35.11–07.18.28, kilit sonrası 06.56.02'de başladı. rc=0, 265 kapı,
22 dk 25 sn duvar, 3 sa 39 dk 48 sn kapı toplamı, yeni geçici dizin 0.
18 ATLANDI satırı (harf duyarsız 46). Büyük harfliler 12 artımlı derleme
sayacı, 5 küçük RAM konuk koşulu ve 1 Lean açıklaması. Sekiz MAVLink
testinin tamamı bu koşumda da iki derleyiciyle geçti.

| Süre bütçesi aşan kapı | Ölçüm (sn) | Bütçe (sn) |
|---|---:|---:|
| calistir_kem_os_arm_ag | 430,365 | 60 |
| calistir_bm_x86_boru | 402,481 | 179 |
| calistir_arm_smp | 212,026 | 60 |
| calistir_cekirdek_onbellek | 179,833 | 138 |

Rapor geçmiş medyana göre ARM SMP için 11,78 kat, x86 ağ sağlamlığı
C zaman ölçümü için 2,55 kat süre uyarısı verdi. Eşikler değiştirilmedi.

### Son koşum sırasında gelen Dalga 68

06.58'de ana dala 7da72351 girdi. 480bb1a7 üzerindeki tam takımın
ardından yedi ortak dosyadaki çakışma 7674e710 birleşiminde çözüldü.
Her iki dalın kapıları korundu. Yardım ve kılavuz ikilileri, konu dizini,
sürücü kapıları ve yüzey haritası birleşik kaynaklardan yeniden üretildi.
`calistir_kapi_secici` ve `calistir_kapi_yuzey` geçti (2107 dosya).

Birleşimden sonra `make -f tests/drivers/Makefile.drivers test-dalga69`
ve `lint` tekrar geçti. İki derleyicide de sağlam hatta 55/55, kayıp ve
bozulmada 56/60, iletilen doğrulanmamış komut 0. `make test_secili TABAN=7da72351`
07.24.18–08.09.18, 141 hedef, rc=0. İki tam takım sınırı korundu.
Teslim birleşiminde ek mutasyon yapılmadı. Son tam takımın sınadığı
commit 480bb1a7, güncel ana dalla seçici kontrolünün sınadığı 7674e710.

## Teslim özeti

11 bölüm ve 2 ek tamamlandı. Atlanan bölüm yok. 8 yeni KEMGU test
dosyası, iki derleyici, x86_64 ve ARM64 QEMU, 13 hata mutasyonu.
Tüm mutasyonlar beklenen denetimi kırdı. C69-001 açık türle aşıldı.
İşlem süresi kilit bekleyişleriyle yaklaşık 4 saat 46 dakika.
Dalga 66 tabanından devralınanlarla birlikte 69 yol görev kapsamı içinde.
Görev dosyası cbebb5da ile aynı. Fiziksel kart ve uçuş sınaması yapılmadı.

VARSAYIM — Bağlantı kesilme eşiği 3 saniye, telemetri tamponu son bir
çerçeve, oturumdaki hedef sınırı 16 çift, izleme penceresi 10 saniye.
Her yer komutu yeni bir köprü oturumu açılmasını gerektirir. OTP
imleçleri ayrışırsa yeni defter çifti kullanılır.
