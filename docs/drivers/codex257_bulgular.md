# Dalga 257 · Yük altında masaüstü ve seri beklemeleri
Tabanda 1993 sabit bekleme noktası bulundu. RAMFB ve seri soket beklemelerinde artık konuk zamanı ve ilerleme izleniyor.
Dört işlemci, 12 işçi ve %60 kotada yedi kapı geçti. En uzun üç kapı iki ek turda da geçti.
ARM görev yöneticisinde 20 saniyelik adım 31,90 saniye duvar ve 18,28 saniye vCPU süresiyle tamamlandı.
QMP ile durdurulan konuk 15,24 saniyede hata verdi. Yeni kapı 17 sınamayı 15,499 saniyede bitirdi.

## Önce ve sonra

Süreler saniye. Taban h0/k120 üzerinde ek yapay yük olmadan ölçüldü. Diğer üç sütunda dört işlemci, 12 işçi ve CPUQuota=60% aynı anda kullanıldı. Her kapı ayrı make -j1 çağrısı ve önkoşullarıyla ölçüldü. Çizgi, o kapının ek üçlüde yer almadığını gösteriyor.

| Kapı | Taban | 1. tur | 2. tur | 3. tur |
|---|---:|---:|---:|---:|
| calistir_arm_masa102 | 74 hata | 64,25 hata → 67,95 | — | — |
| calistir_arm_masa103 | 244 | 156,05 | 156,63 | 165,02 |
| calistir_masa108 | 116 | 83,72 → 92,73 | — | — |
| calistir_gunluk_masa127 | 143 | 101,19 | 116,72 | 112,04 |
| calistir_masa135 | 38 | 43,38 | — | — |
| calistir_kilavuz137 | 22 | 58,83 | — | — |
| calistir_masa139 | 144 | 143,06 | 206,87 | 252,74 |

102 ilk turda tabandaki çerçeve hatasıyla düştü. Okun sağındaki değer karma girdi hazırlığından sonraki bağımsız doğrulamadır. 108'in iki sonucu da yeşil. İkincisi soket kuyruğu denetimini de içeriyor. İki kipte 352 ekran özeti aynı sırada geldi. İlk yük turunda 352/352, son doğrulamada 351/352 özet tabanla bire bir eşleşti. Tek fark 100. satırdaki liste alanı (112,156, 160×16). Bu alandaki CPU ve C0 yüzdeleri canlıdır. Değişmeyen Masa139.kare denetimi o karede de yüzdelerin geçerli PSF glifleri olduğunu ve tüm özetin hem modelle hem QMP ile eşleştiğini doğruladı. 137'de Başlarken 7/7 ve Bağlam, 135'te 36 sahne geçti. 127 her turda iki mimaride 30'ar iş ve 806'şar olay, 139 her turda 144 kare ve 68 tek piksel bozması doğruladı.

İkinci ve üçüncü turlarda yerel ölçüm sarmalayıcısı ortak beklemenin giriş ve çıkışında monoton konak saatini ve aynı vCPU saatini okudu. ARM görev yöneticisinde seçim işareti ikinci turda 31,898 / 18,280 sn, üçüncü turda 29,188 / 16,870 sn sürdü (duvar / vCPU). Sonlandırma bildirimi 27,843 / 16,080 ve 27,979 / 16,170 sn sürdü. Dört ölçümde de eski 20 sn duvar sınırı aşıldı. Aynı hedef hücreler doğrulandı.

Durdurma deneyinde x86_64 QEMU çalışır durumdayken QMP stop verildi. Süreç ve QMP açık kaldı. UART'a veri gelmedi. 150 sn açılış tavanına ulaşmadan BeklemeAsimi alındı. Dış timeout 60 sn. Hız sınamaları için konak saatini kullanan yol aynı.

## Sayım ve kapsam

`python3 -B tests/bekle257/say.py > build/beklemeler.tsv` her bulgu için yol, satır, çağrı, eşik ve kaynak verir. Taban 808494326 üzerinde, dalganın kendi deneylerini hariç tutarak 2387 nokta bulundu. Sayım çalıştırma sıklığı değildir. İzlenen `tests/` ağacındaki Python çağrıları, saat + eşik ifadeleri, kabuk ve mk dosyaları ile `test/*_harness.sh` içindeki sayısal sleep/timeout komutlarını kapsar. Yorum satırlarındaki Python çağrıları sayılmaz. Başka modülün varsayılanı, dolaylı ifade veya yerel yardımcı statik olarak çözülemediğinde 394 noktayı ayrıca gösterir. Kabuk değişkenleri, üretilmiş kod ve başka adla yazılmış özel döngüler için eksiksizlik iddiası yoktur.

| Taban sınıfı | Sabit nokta | Neyin ilerlediği |
|---|---:|---|
| Konak | 877 | Süreç, soket, sayaç aralığı veya duvar saati. 13 sleep dahil |
| Kabuk | 56 | Dış timeout |
| Sürece bağlı | 748 | 364 bekle, 369 wait_for, 11 tam_seri, 4 hlt_bekle. Ancak çalışan süreçte kemgu_iz varsa vCPU ve UART |
| Açık iz | 33 | Çağıran saat veya ilerleme işlevi veriyor |
| Konuk tiki | 30 | Donanım sayacının hedefe ulaşması |
| vCPU | 2 | Yalnız çalışan işlemcinin zamanı |
| Nesne veya yerel yardımcı | 247 | 126 yerel veya yöntem çağrısı ve sure= kullanan 121 yardımcı. Gerçek alıcıya bağlı |
| Toplam | 1993 | Sayısal sabit veya bilinen varsayılan |

Son durumda 1994 sabit ve 398 dolaylı aday var. Tek yeni sabit süre, kapının tamamını sınırlayan 60 saniyelik timeout. Piksel beklemelerinden biri artık açıkça bir ilerleme işlevi alıyor. Sıfır saniyelik yoklamalar, iptal edilen alarmlar ve sayısal olmayan join çağrıları dışarıda. Eşik sütunu çağrının kendi biriminde. Örneğin monotonic_ns ile toplanan süre nanosaniye. Süreçle ilişki yalnız o çağrıda iz varsa konuk ilerlemesi demektir. Açılış öncesindeki QMP bağlantısı konak süresini kullanıyor.

## Değişiklikler ve ayırt edici deneyler

* `dalga12_kahin.boot` x86'da zaten işlemci ve UART izliyordu. RAMFB oturumları artık açılış ölçümünü kaydettikten sonra QMP ile aynı izlemeyi kuruyor. İlk PL011 istemi öncesinde de okunan bayt sayısı izleniyor. 12 saniyelik bütçeyle sekizer saniye aralıklı parçalar 24. saniyede tamamlandı. Hız için kullanılan konak saati, tik beklemesi, 89'un TSC ölçümleri, 135 ve 139'un görüntü ve çizim bütçeleri değişmedi.
* 102, 103 ve 137'nin ortak PSF hücresi ile 127'nin SHA-256 alanında yalnız aynı adayın o karede hedefle eşleşen satır sayısındaki yeni en yüksek değer veya UART ilerlemesi bütçeyi yeniliyor. Sonucun tamamı aynı karede eşleşmeli. PSF'de y=0 geçerli. Önce 15 ve 12 saniyede düşen iki sanal çizim 24 ve 27 saniyede tamamlandı. İki eksik kare arasında salınan örnek 12 saniyede kırmızı. Hareketsizlik sınırı en fazla 15 saniye, izlenen kısa olaylarda toplam tavan en fazla 55 saniye. Linux /proc yoksa işlemci saati yerine monoton konak saati kullanılıyor.
* 108'de soket her karakterden sonra ANSI satır temizliği, istem ve o ana kadarki tam metni bekliyor. Yanlış yankıya Enter gitmiyor. İlk pencerenin önceki özetleri, sonraki olaylar ve iki kopma sınaması korundu. PXE açılışında 150 saniyelik dış sınır duruyor. İşlemci ve seri sessizse bu sınır beklenmiyor. 137'de seri çıktı kâhin, girdi ise PS/2. Kılavuz, kısayollar için send-key yoluyla basma ve bırakmayı tek QMP komutunda gönderiyor. Örneğin Alt+F1 için dört ayrı tuş komutu bire indi. E0 öneki dahil basış ve bırakma baytlarının tamamı sayılıyor.

## Yeniden çalıştırma

Depo kökünde `build/` var olmalı. Ortak sürücü alt yapımını okuyarak kapıyı doğrudan çağırmak için aşağıdaki komut yeterli. Kapı kökten `calistir_x86_surucu_seri` ve `calistir_seri_qmp` üzerinden de erişilebilir.

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_bekle257
```

Yük deneyi yalnız elle, yerel bir systemd kullanıcı oturumunda çalışır. Koşucu dört CPU'yu zorunlu tutar, aynı dördünde 12 adet nice +10 işçi başlatır. Her make ve çocuklarını kendi %60 kotasına alır. İşçiler bu kotanın dışındadır. Her kapı başında cpu.max, sonunda 12 işçinin hâlâ çalıştığı denetlenir. Kendi işçilerini kapatır. Günlükler build/yuk257-* dizinine çıkar. İkinci komut ikinci ve üçüncü turlarda birer kez çalışır.

```sh
taskset -c 16-19 python3 -B tests/bekle257/yuk_kos.py arm_masa102 kilavuz137 masa108 arm_masa103 gunluk_masa127 masa135 masa139
taskset -c 16-19 python3 -B tests/bekle257/yuk_kos.py arm_masa103 masa139 gunluk_masa127
```

## Negatif denetimler

Bozmalar geçici kopyalarda birer birer yapıldı. İçe aktarma ve sözdizimi hataları başarı sayılmadı. Tablodaki değişikliklerin her biri beklenen sınamayı kırmızıya çevirdi.

| Alan | Bozma | Sınama |
|---|---|---|
| Sayım | 60 → 70, metin birleştirmelerini ekle, sure= yardımcılarını çıkar, HLT süre konumunu değiştir, sıfır süreleri say | test_kaynak, test_sarmalayici |
| Zaman | vCPU yerine duvar saati, uzun açılışa 55 sn, ilk istemde bayt izlemesini kaldır | test_yavas, test_uzun_acilis, test_ilk_istem |
| Ekran | En iyi satır sayısını sıfırla, y=0'ı reddet, SHA alanı veya UART izlemesini kapat | test_ekran, test_piksel, test_uart_ekran |
| Yankı | Son harfi yeterli say, çok satıra izin ver, eski yankıyı kabul et, ilk özeti at | test_kayip, test_satir, test_eski_yanki, test_parcali |
| Soket | Hazır kuyruğu atla veya yalnız kuyruğa bak | test_soket, test_bolunen |
| Tuş | E0'ı sayma | test_birakma |
| QEMU | Hareketsizlik sınırını 15 yerine 1 sn yap | test_durmus_qemu |
| Koşucu | Üç CPU ver veya cpu.max değerini 65000 100000 yap | İki durumda da iş başlamadı |
| ARM | Yalnız ek karma girdi turunu atla | masa102 pencere, 10. turda bir çerçeve farkı |

## Bulgu ve sınırlar

* [C257-001](codex257_yamalar/C257-001.md) ARM'da ilk kullanımdaki tek sayfalık heap artışını ve ek girdi hazırlığının maliyetini kaydeder. Ölçüm sırasında her on turda eşitlik ve çıkışta 3584 çerçeve denetimi korunur.
* [C257-002](codex257_yamalar/C257-002.md) önceki yankının Unix soketinde kalabildiğini gösterir. Gönderim öncesindeki kuyruk artık tüketilmeden denetlenir. Protokolde sıra numarası yoktur.
* Hızlandırma iddiası yok. Önbellek, sanal makine kipi ve paylaşılan makinedeki yük farklı. Çalışma, hedefe ulaşan konuk ile duran konuğu ayırmayı ölçüyor. Süreler yalnız bu koşuma aittir.
* Sabotaj158, 1159 kayıtta 0 hata bildirdi. 430 kayıt statik olarak çözülemedi. Geniş koşum kaydı bulunmadığından yerleşim ve yaş denetiminin o kısmı açık kaldı. ARM önkoşulunun RAM ≤ 1 GiB koşulunda üst belleği atladığı görüldü. Hedef masaüstü senaryoları ve durdurma deneyi atlanmadı.
* [İlerleme kaydı](../../otomasyon/chatgpt/codex257_ilerleme.md) bölüm sürelerini, seçicinin kararını ve ortak kapıların sonuçlarını içerir. Paylaşımlı koşum talimatıyla tam, geniş ve dayanıklılık takımları çalıştırılmadı.
