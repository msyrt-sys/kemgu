# Dalga 226 · 30 Aralık 2026, ARM64

Taban 4d7084565, üst dalın o andaki ucu a208d3a1d. Başlangıç 09.58.
Sınırlı kapsamda make -j2, deneylerde sinirli.sh ve taskset. Seçim ön sorgusu
`python3 -B tools/kapi/kapi_secici.py --taban 4d7084565`. Tam takıma
genişlerse paralel koşum eki uyarınca yalnız bölüm kapıları çalıştı.

## 1. Sekiz gerileme · 10.04

- 0470e4f03 ile aynı derleyicide rastgele sıralama 1,19 / 1,31 / 1,54×.
  Dört öğelik ilk geçişten sonra küçükte başları saklama, büyükte iki adayı
  okuma. Tek yöntemle orta boy 0,90× kalmıştı. İstatistik küçükte 1,43×.
- Ayrı dallarda ekleme ile i genişletmesi 0,39× kaldı, kaldırıldı.
  Ortak ekleme ve vektörle ASCII denetimi 1,29×. Karma 1,33×.
  Kısa tekrarda eski ikiye katlama gövdesine döndüm (0,971×).
  Üç haneli sayıda önce yerleşik dönüşümü seçen kol 0,996×.
  Son ikisinde kazanç iddiası yok. 512 baytta toplu tekrar 0,70×, kaldırıldı.
- Üç grupta 10000'er eşlik, son kısa tekrar gövdesinde 2048 ek eşlik.
  lig215 iki kez yeşil (90 ölçüm, 29 bozma), lig206 yeşil (28 tavan).
  Dörtlüde üçüncüyü, büyük birleştirmede sağ adayı, İ'nin ikinci baytını,
  ASCII kuyruğunu ve ilk tekrar bloğunu bozmak ayrı ayrı FARK verdi.
  Seçici test_tumu döndürdü.

## 2. En büyük on fark · 10.08

- 215 tablosunda C/son oranına göre iki genel küme, altı tablo, 19 haneli
  okuma ve kısa birleştirme. 32 ve 64 karşılaştırmaya açma büyük kümede
  0,42× ve 0,27×, kuyruk örtüşmesi 0,39×, koşulsuz tam tarama 0,40×.
  Genel gövde korunuyor. Ayrı tam32 işlevi 3246 → 1188 ns ve 44376 → 11760 ns.
- İşaretsiz aralık sınaması büyük tablo kurulumunda 1,21×, büyütmede 1,32×.
  Küçük boylarda kazanç yok. Çakışmayı ayıran yardımcı 0,65–0,81×, kaldırıldı.
  İkinin kuvvetinde maske 1,07–1,45×, hiz180'in bir kalan sözleşmesiyle
  uyumsuz olduğundan tutulmadı. JSON 59,16 → 25,66 ns, liste 93,39 → 73,48 ns.
- lig215 (33 bozma), hiz180, paralel216 ve 9 geçici bozma yeşil.
  İlk tablo bozması sınır paniğine düştü. Yanlış yuva yazdıran ikinci
  bozma tablo_son tur 7'de FARK verdi. Diğer yeni bozmalar yoğun küme,
  ayraç, tam64 son rakamı ve üst sınır. Seçici test_tumu döndürdü.

## 3. Paralel satırlar ve kıyas · 10.10

- Eski imzalara dokunmadan satir_esle eklendi. Ayrı dizilere kopyalanan
  metinler ve işçi çıktısı çağıranın bölgesinde. İki işte 4095, 4096,
  8193 satır, ret, kısmi ret, girişin korunması, boş, hatalı JSON ve
  UTF-8 sınandı. İlk ölçüsüz teste saat kancası eklemek bas185 hatası
  verdi. Saat yalnız kıyas yolunda. paralel216, 11 bozma ve ikinci
  kıyas yeşil. İşçide sabit sıfır ve yanlış satır indisi ayrı ayrı kod 11.
- C / OpenMP 4 / tek / pay 4 hücreleri yedi sürecin en küçüğü (ms).
  Eşleme 22,14 / 10,11 / 23,55 / 8,88. Sıralama 161,93 / 101,50 /
  146,59 / 116,49. Sözcük 4,59 / 1,41 / 9,28 / 3,64. JSON 1,28 /
  0,79 / 12,82 / 8,36. Sıralama iki koşucuda. Seçici test_tumu döndürdü.

## 4. C216 kayıtları · 10.13

- C216-004 kapandı. İki kâhinde 2004 × 2, modül kümesi 44/44.
  Yanlış değer ve iki yerine üçle çarpma, 1. ve 6. satırlarda kırmızı.
  İlk kahin90 önkoşulunda blake3 eksikti. Yerel pip önbelleğinden
  ARM64 1.0.12 paketini yalnız build/226/paket içine açtım.
  PYTHONPATH ile kahin90 geçti (33 grup). kanal_omru 5/5.
- C216-001 SIGABRT, 002 DRF008, 003 sızıntı ölçümü rc=1. Sırayla
  tara, indirge, sirala, esle, satir_esle, matris 168/168/56/1064/168/56
  bayt. İşçiden dizi döndürme iki biçimde 196848 bayt, tutulmadı.
  C226-001…003 örnekleri derlendi ve 0 verdi. Seçici test_tumu döndürdü.

## 5. Kullanım sayfası · 10.15

- paralel216 iki eski ve dört yeni örneğin çıktısını doğruladı. Bitiş
  indisi, kare, sözcük artışı ve hata kodu ayrı ayrı bozuldu, dördünde
  de beklenen örnek kırmızı. Envanter satırı eklenince bağ denetimi geçti.
- belge154 rc=2, C226-004. Tabanın dil_uret.py aracı eski tabloyu
  arıyor. Sayfanın bağımsız denetimi 4 örnekte ve 138 diğer iddiada
  hata vermedi. Programcı dizinine eklenecek satır yama notunda.
  Seçici test_tumu döndürdü.

## Ek havuz · 10.19

İlk tur sonrasında en düşük C/son yüzdeleri genel kümede 32768 ve 2048
baytta 5,87 ve 12,84, tablo kurmada 2048 baytta 15,44 idi. Aynı 215
ölçücüsünde dc898f26b ile her aday iki kez karşılaştırıldı.

| Tur | Aday | Küme 32768 | Küme 2048 | Tablo 2048 |
|---|---|---:|---:|---:|
| 2 | İkişer üyelik ve kurulumda üçer sıfır | 1,103 / 1,115 | 1,032 / 1,024 | 0,997 / 0,993 |
| 3 | 16 yer ayır ve doğrudan tara, tabloda eşleşmeyi önce sına | 1,068 / 1,054 | 1,046 / 1,037 | 1,008 / 1,001 |

- İkili yol ardışık tekrar atlamasını koruyunca büyükte 1,065 / 1,012 /
  1,018 kaldı. Tek başına 16 yer ayırma 0,957×. Üçüncü aday aynı döngüyü
  iki işlevde tutmayı gerektiriyordu. Kopyayı ve kararsız sonuçları bıraktım.
  Tabloda ilk eşleşme önceliği 32768 baytta 1,077 / 1,059 / 1,056 verdiği
  için kaldı. Yanlış ilk işaret tur 0'da yakalandı. Dizi eşliği 20000 tur.
- JSON'da uzun yolu ayırarak kısa sayılarda görülen 0,95–0,97 oranlarını
  son ölçümde 0,99 çevresine getirdim. Ön sıfır bozmaları eklendi.
  Seçici test_tumu döndürdü. lig206, hiz180, hiz176, altin_sonuc
  (4086 satır, 12 bozma), stdlib_check, stdlib_ithal 32/32 ve kanal_omru
  5/5 geçti. Altın çıktıda yenileme öncesi 50 fark incelendi.

## Kapanış · 10.25

Komutlar depo kökünde `/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/Makefile.drivers HEDEF`
ile ayrı ayrı çalıştı. Seçici son durumda da `test_tumu` seçtiği için
`test_secili` üzerinden tam takım başlatılmadı. Tam, geniş ve dayanıklılık
takımları paralel koşum kuralı gereği çalıştırılmadı.

- `python3 -B tests/lig215/esle.py metin json sayi dizi --adet 1000000`
  dört grupta dört milyon eşlik verdi. `calistir_lig206` 28 tavanı,
  `calistir_lig215` 90 canlı ölçümü ve 35 bozmayı geçti. 215 ile 226
  tablolarında eksik, yinelenmiş ve oranı bozuk satırlar reddedildi.
  `calistir_hiz180`, `calistir_hiz176` (x86 QEMU, Ctrl+C ve yeniden
  istem), `calistir_kanal_omru`, `calistir_paralel216` geçti.
- `calistir_altin_sonuc` 4086 satır ve 12 bozma geçti. Altın çıktı
  aracının yenilediği 50 satırdan 26'sı bu dalgadaki altı kitaplık ve
  iki testten, 24'ü tabandaki beş kitaplık ve iki korpus dosyasından.
  Önceki genel imzalarda değişiklik yok. Yeni genel işlev `satir_esle`.
  Yenileme sonrası `calistir_altin_cikti` 4599 satır, sıfır fark.
- Harita kaynakları commit edildikten sonra `calistir_kapi_kayit`
  1098 canlı satır ve 1030 kapı, `calistir_kapi178` 10 test,
  `calistir_kapi_kapsam` 631/631 geçti. `calistir_sabotaj158`
  23 test ve 1008 kayıtta sıfır hata verdi. 281 kayıt statik olarak
  çözülemedi. Geniş koşum kaydı olmadığı için yerleşim doğrulanmadı.
- `calistir_uretilenler` 65 güncel dosya, `calistir_belge_baglari`
  151 belge, `calistir_tarif_tasinabilir` 192 dosya ve
  `calistir_chatgpt_kopru` kart ile 323 test geçti. Kılavuz bağlantısı
  kitaplık sözleşmesine eklendi. Üretilen dört tablo ayrı son commit'te.
- `calistir_belge154` ve `lint` çıkış kodu 2 verdi. İlkinde tabanın
  dil üreticisi, ikincisinde Kılavuz 137'nin iki tuşlu eski metni engel.
  `make -k` başka lint önkoşulu hatası göstermedi. Lint tarifinin kendi
  komutları ayrı ayrı geçti. Bellekte altı tuşlu izle 12 bozma yakalandı.
  [C226-004 ve C226-005](../../docs/drivers/codex226_yamalar/README.md)
  kapsam dışında kaldı. Ayrıca C216-003 sızıntı ölçümü hâlâ kırmızı.
