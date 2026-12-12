# Dalga 40 ölçüm bulguları

## Başlangıç koşulları

- Kaynak `38d65b7f`, şube `codex/dalga40`. Başlangıçta sınıf envanteri
  122 x86 QEMU, 24 ARM QEMU, 64 derleyici ve 42 diğer kapı içeriyor.
- Spark 20 mantıksal işlemci görüyor. x86 koşucuya kayıtlı ana makine
  anahtarıyla erişim doğrulandı. Koşucu 12 işlemci, 23.047 MiB
  kullanılabilir bellek, LLVM 18.1.3, QEMU 8.2.2 ve okunabilir/yazılabilir
  `/dev/kvm` bildirdi.
- İlk yerel ölçüm sırasında Spark'ta Dalga 39'un tam takımı da çalışıyordu.
  `/proc/stat` makine genelindeki yükü ölçer. I/O beklemesi boşta süresine
  dahildir. Süre, örnekleme aralığındaki ortalama boş CPU payının saniye
  cinsinden karşılığıdır.
- Önkoşul zinciri make grafiğinde gözlenen tarif süreleriyle ağırlıklandırılır.
  Her makinenin ham kayıtları ayrı değerlendirilir. Bölünmüş duvar saati
  koordinatörün monotonik saatiyle ölçülür.

## Ölçüm tablosu

| Kip | Taban medyan | Sonuç medyan | Hedef |
| --- | ---: | ---: | ---: |
| Yalnız Spark | 28 dk 33 sn (üç süre, 2/3 yeşil) | 21 dk 52 sn (2/2 yeşil) | ≤ 15 dk |
| Spark + x86 koşucu | 2 sa 0 dk 9 sn ve 1 sa 26 dk 20 sn (0/2 yeşil) | 15 dk 59 sn (2/2 yeşil) | ≤ 9 dk |

İki koşum kipinin medyanı da süre hedefinin üzerinde kaldı.
Bölünmüş tabanın iki örneği aktarım veya
SSH zaman aşımıyla kapandı. Başarılı bölünmüş taban medyanı oluşmadı.
3. ve 6. bölümün geçen bölünmüş ara takımları 23 dk 17 sn ve
22 dk 23 sn sürdü.

## Bölüm 10 teslim ölçümleri

| Koşum | Duvar süresi | Spark kapıları | WSL2 kapıları | Spark CPU | WSL2 CPU | Spark'ın diğer tarafı beklemesi |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Yerel 1 | 21 dk 53 sn | 282 | — | %56,5 | — | — |
| Yerel 2 | 21 dk 50 sn | 282 | — | %56,1 | — | — |
| Bölünmüş 1 | 16 dk 24 sn | 229 | 53 | %54,2 | %56,1 | 1 dk 34 sn |
| Bölünmüş 2 | 15 dk 33 sn | 230 | 52 | %54,9 | %56,2 | 38 sn |

Dört koşum da `ad34947c` ile art arda geçti. Her koşumda bir önbellek
kaydı ve 18 şemsiye dahil 282 kapı kapsandı. Bölünmüş koşumlarda
iki gerçek konak sonuç verdi ve yerel yedek devreye girmedi. Dört
koşumun geçici dizin denetimleri temizdi. Ham kayıtlar
`build/codex40-teslim/`, `build/kosucu/run-_a2_qxbs/` ve
`build/kosucu/run-yjty6n_d/` altında.

- Yerel koşumlarda RAM disk tarifi ilk dört dakikada tamamlandı.
  `calistir_bm_x86_disk` 18 dk 47 sn ve 18 dk 43 sn'de başladı.
  185 ve 186 saniyelik iki tarif de kendi koşumunun son kapısıydı.
  Ölçülen disk önkoşul zinciri her iki koşumda 4 dk 44 sn sürdü.
  x86 QEMU tariflerinin süre toplamı iki koşumda da yaklaşık 2 sa 56 dk.
- WSL2'de `calistir_bm_x86_duzenle` 11 dk 12 sn ve 11 dk 14 sn
  sürdü. Ölçülen uzak önkoşul zinciri 11 dk 16 sn ve 11 dk 18 sn
  ile her iki seferde 9 dk hedefini geçti. İlk koşumun son WSL2
  kapısı `calistir_bm_x86_usb_hub` 14 dk 34 sn'de başladı ve
  yaklaşık 99 sn sürdü. İkinci koşumda `calistir_bm_x86_tftp_teshis`
  8 dk 25 sn'de başlayıp 14 dk 45 sn'de bitti.
- 6. bölümün yeşil bölünmüş koşumunda iki işçinin duvar süreleri
  12 dk 14 sn ve 21 dk 55 sn idi. Teslimde koordinasyon saatiyle
  bitiş farkı 94 ve 38 saniyeye indi. Boşta CPU eşdeğerleri Spark'ta
  6 dk 46 sn ve 6 dk 42 sn, WSL2'de 7 dk 07 sn ve 6 dk 45 sn idi.

## İlk taban koşumu

Spark `-j10` koşumunun CPU doluluğu %88,9 ve boş CPU eşdeğeri 3 dk 31 sn
oldu. 252 kapının 240'ı geçti, 10'u şemsiye, 2'si kırmızı. Ölçümü eksik
tarifli kapı görülmedi. Kapı süreleri toplamı 4 sa 56 dk 55 sn.

İkinci yerel taban 28 dk 33 sn'de rc=0 verdi. CPU doluluğu %84,4,
en uzun kapı `calistir_arm_smp` 23 dk 51 sn. Üçüncü yerel taban
19 dk 41 sn'de rc=0 verdi. CPU doluluğu %61,9, en uzun kapı
`calistir_bm_x86_ekran_fare` 6 dk 8 sn. Üç örnekten biri kırmızıydı.
İlk iki örnekte güçlü konak çekişmesi gözlendi. Üçüncü örnek aynı
kaynak ağacında sıcak derlemeyle koştu.

- `calistir_arm_smp` 30 dk 11 sn sürdü. Yeniden ölçümde dört konuk değeri
  64,4–72,2 Hz aralığında kaldı. Kâhin bandı 75–125 Hz.
- `calistir_bm_x86_acilis_suresi` 21 dk 50 sn sürdü. Aynı kapının ilk
  aşımı host 794,8 ms, konuk 582,3 ms ve 31 başka QEMU ölçümüyle geldi.
  1.203 sn sonra beş başka QEMU varken yapılan tekrarda host 756,4 ms,
  konuk 546,3 ms ölçüldü. Host eşiği 650 ms.
- Geçen en uzun kapı `calistir_arm_smp_paralel` 10 dk 45 sn sürdü.
  KVM hızlanması ilk ölçümde 0,959, tekrarda 3,196. Eşik 1,50.
- `calistir_bm_x86_ekran_fare` 7 dk 45 sn,
  `calistir_bm_x86_cok_surec_cocuk` 7 dk 16 sn,
  `calistir_bm_x86_dosyalar` 6 dk 52 sn,
  `calistir_bm_x86_duzenle` ve `calistir_codegen_bootstrap` 6 dk 34 sn.
- İlk bölünmüş koşumun işçi kaydı 12 CPU, 23.037 MiB kullanılabilir bellek,
  en büyük kapı için 12.288 MiB ve `-j1` gösterdi.
- İlk bölünmüş koşumda Spark tarafı 5 dk 47 sn'de rc=0 ile bitti.
  Bu aralıktaki CPU doluluğu %58,3. x86 koşucu ilk 36 dk 12 sn'de
  10 kapıyı tamamladı. Bu kısmi aralıktaki CPU doluluğu %10,5.
- İlk bölünmüş koşum 7.208,78 saniyede aktarımın 7.200 saniyelik
  sınırında durdu. Son uzak örnek 77 tarifli kapı, 13 kırmızı ve
  %10,4 CPU doluluğu gösterdi. Bu örnek tamamlanmamış bir takımdır.
- İkinci bölünmüş koşum 5.179,87 saniyede SSH bağlantısı kopunca
  rc=2 verdi. Spark 131 planlı kapıyı 278,95 sn'de işledi, CPU
  doluluğu %28,4. x86 son örnekte 33 yeşil ve 7 kırmızı kapı
  kaydetti. 5.153,99 sn'lik uzak CPU örnekleme penceresinde
  doluluk %10,6, boşta CPU eşdeğeri 4.608,81 sn. Uzak kaynak
  kaydı 12 CPU, 23.027 MiB ve `-j1` gösterdi. Bu örnek de
  tamamlanmamış bir takımdır.
- Aynı koşumda `calistir_bm_x86_tcp_kayip`, KVM'de C ve self-host
  turlarında 65 saniyelik ilerleme sınırına takıldı. Konuktan alınan
  veri ve konuğa gelen onay sayaçları sıfırdı. İki PCAP da bir SYN,
  bir SYN-ACK ve 16 PSH+ACK kaydı içeriyor. İlk Spark tabanında kapı
  202,86 sn'de geçti. KVM ve TCG için ayrı tek kapı ölçümleri gerekiyor.
- Uzak tabanda `ag_saglamlik` şemsiyesinin C ve self-host
  aktarım/çerçeve yaprakları da kırmızıya düştü.
  `calistir_bm_x86_smp_surec_hesap` farklı bir tanı verdi.
  Çocuk süreç, kâhinin 64 canlı zaman dilimi örneğini toplamasından önce
  tamamlandı. İlk başarısız denetim örnekleme sırasıydı.
- `calistir_bm_x86_msi` KVM'de QMP kesme istatistiklerinde
  `kvm-ioapic` başlığını aldı. Kâhin `ioapic` başlığını bekliyordu.
- `calistir_bm_x86_tcp_kayip` ilk tek kapı tekrarında WSL2 üzerinde
  KVM ile 65,001 sn, TCG ile 65,028 sn ilerleme görmedi. Hızlandırıcı
  seçimi iki koşumun QEMU kayıtlarında doğrulandı. Tabanında kırmızı
  görülen kapı grupları WSL2'den Spark'a yönlendirilir.
- Altı tek kapı tekrarının tamamı kırmızı. KVM koşumlarının medyan
  duvar süresi 102,68 sn, TCG koşumlarının medyanı 103,94 sn.
- `calistir_bm_x86_tcp_temel` ikinci bölünmüş ara koşumda WSL2/KVM
  üzerinde sıra numarası ve bayrak denetiminde kırmızıya düştü. Üç
  tek kapı tekrarında da rc=2 alındı. Aynı kapı 3. bölüm yerel
  kontrolünde Spark'ta 33,36 sn'de geçti.
- `calistir_bm_x86_cok_surec_arka` üçüncü bölünmüş ara koşumda
  WSL2/KVM üzerinde kapanış sırasında konuktan USB yazma zaman
  aşımı aldı. S5 sürecinin beş saniyelik kapanış denetimi kırmızıya
  düştü. Bu kapı ilk iki bölünmüş ara koşumda WSL2 üzerinde geçmişti.

## Bölüm 3 yerel kontrolü

Tam takım 21 dk 25 sn'de 242 tarifli yeşil kapı ve 10 şemsiye ile bitti.
Ölçülen önkoşul zinciri 7 dk 9 sn, en uzun kapı 7 dk 7 sn.
Spark CPU doluluğu %74,8 ve boş CPU eşdeğeri 5 dk 23 sn.

| Kapı | Süre (sn) | Takım başlangıcından sonra ilk tarif (sn) |
| --- | ---: | ---: |
| `calistir_bm_x86_ekran_fare` | 427,4 | 129,4 |
| `calistir_bm_x86_dosyalar` | 353,0 | 126,5 |
| `calistir_codegen_bootstrap` | 289,4 | 9,4 |
| `calistir_bm_x86_apic` | 278,9 | 495,9 |
| `calistir_bm_x86_kaynak_cocuk` | 275,6 | 131,3 |
| `calistir_bm_x86_kaynak_editor` | 274,8 | 137,6 |
| `calistir_bm_x86_cok_surec_cocuk` | 265,1 | 566,7 |
| `calistir_bm_x86_v1_tam` | 248,3 | 187,8 |

## Bölüm 3 bölünmüş kontrolü

Dördüncü deneme 23 dk 17 sn'de geçti. 193 kapılı Spark tarafı 10 dk 36 sn,
59 kapılı WSL2 tarafı 23 dk 4 sn sürdü. CPU dolulukları sırasıyla %57,5
ve %38,9. Koşucudaki en uzun kapı `calistir_bm_x86_ekran_fare`
11 dk 38 sn sürdü. İlk denemede 8.192 MiB isteyen NIC matrisi,
koşucu başlangıcından 22 dk 59 sn sonra çalışmaya başladı ve son
107 saniyeyi kapladı.

## Bölüm 4 kapsam karşılaştırması

| Şemsiye | Bölüm | Envanter kaydı |
| --- | ---: | ---: |
| `calistir_bm_x86_ekran_fare` | 4 | 44 |
| `calistir_bm_x86_dosyalar` | 4 | 40 |
| `calistir_codegen_bootstrap` | 4 | 4 |
| `calistir_bm_x86_apic` | 2 | 28 |
| `calistir_bm_x86_kaynak_cocuk` | 4 | 20 |
| `calistir_bm_x86_kaynak_editor` | 4 | 20 |
| `calistir_bm_x86_cok_surec_cocuk` | 4 | 20 |
| `calistir_bm_x86_v1_tam` | 4 | 20 |

Envanter süreç turlarını derleyici, senaryo ve açılış numarasıyla sayar.
PS/2 pencere ve terminal ölçümleri ayrıca kaydedilir. Bootstrap kayıtları
lexer, parser ve checker için aynı korpusun C ile self-host stdout
eşitliğini, son aşamada ise iki neslin IR eşitliğini denetler. İlk
hedefli koşumda 160 süreç konuğu, 20 normal APIC açılışı, 8 olumsuz
APIC açılışı ve dört bootstrap aşaması geçti.

Üç hedefli tekrar da aynı çağrı ve sonuç sayılarını verdi. Aşağıdaki
eski medyanlar üç tam yerel tabandaki tarifleri, yeni medyanlar sekiz
şemsiyenin `-j10` hedefli koşumlarındaki en uzun alt tarifi gösterir.
Taban örneklerinde eşzamanlı işler vardı ve ölçümlerin kapsamı farklıydı.

| Kapı | Eski tarif medyanı (sn) | En uzun alt tarif medyanı (sn) |
| --- | ---: | ---: |
| `calistir_bm_x86_ekran_fare` | 465,0 | 196,5 |
| `calistir_bm_x86_dosyalar` | 411,6 | 193,9 |
| `calistir_codegen_bootstrap` | 328,9 | 97,5 |
| `calistir_bm_x86_apic` | 288,6 | 130,6 |
| `calistir_bm_x86_kaynak_cocuk` | 348,2 | 115,5 |
| `calistir_bm_x86_kaynak_editor` | 334,9 | 114,8 |
| `calistir_bm_x86_cok_surec_cocuk` | 354,9 | 124,1 |
| `calistir_bm_x86_v1_tam` | 296,7 | 123,0 |

Ham kayıtlar `build/codex40-bolum4/` altında. İlk tekrarın komutunda
doğrudan `-j10` kullanıldığı için ölçüm sarmalayıcısı iş sayısını
`kaynaklar.json`'a 1 yazdı. Sonraki iki tekrarda make iş sayısı
`MAKEFLAGS` üzerinden de kayda girdi.

## Bölüm 5 bekleme karşılaştırması

| Spark'ta tek kapı | Duvar süresi (sn) | Medyan (sn) |
| --- | --- | ---: |
| 500 ms aralıkla seri dosyası yoklama | 3,604 / 3,666 / 4,190 | 3,666 |
| Seri borusundan belirteç bekleme | 3,354 / 3,330 / 3,345 | 3,345 |

Kayıtlar `build/codex40-bolum5/` altında. Kazanç bu kapıda
321 ms. Ekran/fare turlarında 8 saniyelik boşta gözlem iki xHCI
yoklama zaman aşımı aralığını kapsar. TCP ACK ve NTP gecikmeleri
konuk ve eş zamanlama deneylerinin girdileridir.

## Bölüm 6 bootstrap kurulumu

| Spark, ilk ikili | Tekrarlar (sn) | Medyan (sn) |
| --- | --- | ---: |
| IR üretimi ve bağlantı | 0,951 / 0,976 / 0,943 | 0,951 |
| IR anahtarı ve ürün denetimi, isabet | 0,087 / 0,097 / 0,082 | 0,087 |

Üç soğuk denemede ilk IR ve bağlantı ürünü yeniden kuruldu.
Üç sıcak denemede aynı ürün doğrulandı ve linker çalışmadı.
Ölçümler `build/codex40-bolum6/` altında. On üç C bölümünün
GNU make önkoşul grafiğinde self-host derleyicisi çıkarıldı. Bu
bölümler C derleyicisi ve konuk nesneleri hazır olunca çalışabilir.

İlk soğuk tam ölçümde bootstrap IR üretimi 215,4 sn'de başladı.
Kök sıralaması değişince IR 18,6 sn'de hazırdı ve bağlantı
295,5 sn'de başladı. Bu iki işlem tek make işinde birleştirildi.
Birleşik tarif için soğuk tekrarlar 1,103 / 1,447 / 1,050 sn,
sıcak tekrarlar 0,127 / 0,125 / 0,109 sn. Bu tekrarlar sürerken
Spark'ta ayrı bir tam takım da çalışıyordu.

### Bölüm 6 yerel kontrolü

| Soğuk Spark koşumu | Duvar süresi | Bootstrap ürünü hazır (sn) |
| --- | ---: | ---: |
| İlk ortak IR ve bağlantı | 23 dk 17 sn | 250,3 |
| Kök sıralaması | 23 dk 27 sn | 296,0 |
| IR ve bağlantı aynı tarifte | 23 dk 20 sn | 19,0 |

Üç yerel koşum yeşil. Son koşumda ortak self-host derleyicisinin
bağlantısı 297,8 sn'de, disk tarifi 1.214,0 sn'de başladı.
Diskin RAM disk önkoşulu 456,1 sn'de tamamlandı. Son ölçümün
duvar saatinde disk tarifinin iş sırası belirleyici oldu.
Ham kayıtlar `build/codex40-ara6/` altında.

İlk bölünmüş kontrolde Spark yeşil, WSL2/KVM HTTP kapısı kırmızıydı.
`ag_http_kahin.py`, `bagla --yazilabilir usb0p2` komutunu girerken
USB klavye tüketim kâhini `b` tuşunda 8 sn sınırına ulaştı.
Kapı WSL2'li takımda Spark'a yerleştiriliyor. Bu koşumun duvar
süresi 21 dk 46 sn. Tanı `build/codex40-ara6/1-birlesik-bolunmus/`
altında.

| HTTP tek kapı | Tekrarlar (sn) | Medyan (sn) |
| --- | --- | ---: |
| Spark | 156,52 / 156,50 / 151,05 | 156,50 |
| WSL2/KVM | 342,38 / 343,59 / 335,69 | 342,38 |

Altı geçerli tekrar da geçti. WSL2'de USB girdi hatası bölünmüş
takım yükü altında görüldü. Bir Spark denemesi sırasında tanı
betiğinin taşıdığı geçici dizin ölçümü bozdu. Tabloda düzeltilmiş
betikle alınan tekrar yer alıyor.

İkinci bölünmüş kontrol 22 dk 23 sn'de geçti. Spark 204 kapı,
WSL2 78 kapı işledi. CPU doluluğu sırasıyla %56,3 ve %43,0.
HTTP Spark'ta 156,61 sn'de geçti. WSL2'de en uzun tarif
`calistir_bm_x86_duzenle` 7 dk 53 sn sürdü. 264 yeşil tarif ve
18 şemsiye kaydı `build/codex40-ara6/2-birlesik-bolunmus/`
altında.

## Bellek kabulü

Konak için 2.048 MiB ve her make işi için 1.024 MiB derleme payı ayrılır.
İlk x86 ölçümünde 12 işten sonra konuklar için 8.701 MiB kalır.
12.288 MiB isteyen geniş PC matrisi bu havuza sığmaz. Tariflerin yürütme
süresi pay alındıktan sonra ölçülür.

## WSL2 hızlandırıcı karşılaştırması

`build/codex40-konak/` altındaki hedefli koşumlarda tarif süreleri
toplandı. Tabloda süre medyanı saniye, parantez içinde geçerli örnek
sayısı var. Yarım kalan ölçümlerde kapanış kaydı olmayan kapılar
medyana girmedi. Kısa kapılarda WSL2/KVM ile TCG arasındaki fark
tekrarlar arası değişimden küçük kaldı.

| Kapı sınıfı ve örnek | Spark | WSL2/KVM | WSL2/TCG | Dalga 40 seçimi |
| --- | ---: | ---: | ---: | --- |
| Seri PVH açılışı (`calistir_kem_os_x86`) | 23,38 (3) | 24,98 (5) | 25,06 (4) | Uzaksa TCG |
| NVMe | 19,55 (3) | 20,86 (5) | 20,60 (3) | Uzaksa TCG |
| UEFI kabuğu | 224,13 (2) | 227,81 (3) | 251,95 (2) | Spark |
| UDP | 95,48 (2) | 146,53 (3) | 151,38 (3) | Spark |
| Ağ aracı | 66,36 (3) | 113,53 (3) | 119,79 (3) | Spark, tam takımda WSL2 canlılık hatası |
| Çoklu süreç arka plan | 160,29 (3) | 425,64 (3) | 469,25 (1) | Spark, WSL2 USB kapanış hatası |
| HTTP | 156,50 (3) | 342,38 (3) | 383,05 (1) | Spark, WSL2 USB klavye tüketim hatası |
| ARM imajı, UART mock ve SMP iş kuyruğu | 0,502 (3, KVM) | — | 0,648 (3) | Spark; ölçümlü opt-in mevcut |

UEFI, USB ve süreç kapılarında duvar süresinin önemli bölümünü
çıktı, zaman ve girdi kâhinleri oluşturuyor. Ağ aracı üç izole
KVM ve üç izole TCG tekrarında geçti. Tam takımda aynı WSL2
kapısının `nc` bitiş kâhini zaman sınırına ulaştı. Sonuçlar
yerleşim kararında izole hız ile takım altındaki canlılığın ayrı
göstergeler olduğunu ortaya koydu.

## Mutasyon envanteri

| Bölüm | Bilinçli değişiklik | Denetimin yakaladığı fark |
| --- | --- | --- |
| 1 | I/O beklemesini boş CPU hesabından çıkar | %50 beklenen CPU doluluğu %75 oldu. |
| 2 | Bellek kabulünde canlı payları yok say | 12 MiB havuza 8 ve 6 MiB rezervasyon aynı anda girdi. |
| 3 | Uzak havuz veya WSL2 kapı süzgecini kaldır | Sığmayan 12.288 MiB kapı veya WSL2'de kırmızı kapı koşucuya gitti. |
| 4 | APIC self-host bölümünü çıkar; süreç turlarında 6–10 yerine 1–5'i yinele | İlkinde 14 eksik APIC kaydı, ikincisinde 40 eksik ve 40 fazla süreç kaydı. |
| 5 | OOM başlatma argümanını sil | İki gerçek konuk beklenen seri panik belirtecini üretmedi. |
| 6 | İçe aktarılan modülleri IR anahtarından çıkar | Aynı boyut ve mtime ile değişen kaynakta yeniden üretim atlandı. |
| 7 | Yerel koşucu ayarını yok say | Ayar dosyasıyla hızlı takım ve varsayılan ev yolu testleri kırmızıya döndü. |
| 8 | Ortak süre kullan; SSH yeniden bağlantısını veya yerel yedeği durdur; ilk 10'u 11'e çıkar; 1,5× eşitliğini aşım say; PVH önkoşulunu veya kapı bazlı TCG'yi sil | Yerleşim, SSH, rapor ve önkoşul denetimleri ayrı ayrı kırmızıya döndü. |
| 9 | ARM TCG grubunu ölçümsüz zorla; havuz payını veya ağ, ekran ve USB yönlendirmelerini kaldır | ARM maliyeti, yoğun konuk havuzu ve WSL2 canlılık yönlendirmeleri kendi yerleşim denetimlerinde yakalandı. |
| Ek havuz | Gereken KVM ve karşı konak LLVM denetimlerini çıkar; başka takım varken iş sayısını düşürme | Sağlık denetimleri uyumsuz konağı kabul etti; iş sınırı testi 5 yerine 10 gördü. |
