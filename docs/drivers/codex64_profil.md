# Dalga 64 konak profili

Dalga 63 Spark `build/zaman.tsv` kaydında aynı hedefin bütün tariflerini toplayarak ilk 25’i seçtim. Bu seçim rapordaki süreye göre sıralanmış satırlardan bağımsızdır. Bu 25 hedefi tek bir `make -k -j10 --output-sync=target` çağrısıyla ve önkoşullarıyla koştum. Tam takım çalışmadı. İlk koşuda kullanıcı ELF önbelleği kapalıydı.

Süreler saniye. İlk sütunlardan sonra her çift toplam süreç duvarı / CPU süresidir. Aynı anda çalışan veya birbirini bekleyen süreçlerin duvar süreleri örtüşür. Python sütunu imaj üreticilerini ve kâhinleri, LLVM sütunu clang, lld ve llvm araçlarını, diğer sütunu kabukları kapsar. Linux /proc örnek aralığı 50 ms. Çok kısa alt süreçler kaçabilir. 0,0 ölçüm çözünürlüğü altında da olabilir. Python içindeki uyku ayrı süreç değildir. Son sütun tarif dönüş kodudur.

| calistir_ sonrası | Tarif | KEMGU | LLVM | Python | QEMU | İmaj aracı | sleep | Diğer | rc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| kem_os_arm_ag | 413.6 | 12.6/11.7 | 149.7/132.5 | 819.6/6.1 | 123.4/117.8 | 0.0/0.0 | 0.0/0.0 | 513.0/0.7 | 0 |
| bm_x86_boru | 570.2 | 31.9/23.7 | 472.1/440.6 | 1112.6/42.2 | 601.8/477.5 | 0.0/0.0 | 0.0/0.0 | 3441.0/0.6 | 0 |
| bm_x86_ekran_fare_bolum_c_ps2 | 333.8 | 3.9/1.5 | 92.0/86.6 | 333.9/20.9 | 220.1/111.2 | 0.0/0.0 | 0.0/0.0 | 1003.4/0.2 | 0 |
| bm_x86_dosyalar_bolum_c_gezgin | 284.6 | 3.8/1.5 | 90.9/85.6 | 284.2/21.9 | 175.0/66.7 | 0.0/0.0 | 0.0/0.0 | 856.1/0.3 | 0 |
| bm_x86_ekran_fare_bolum_c_usb | 263.2 | 4.1/1.5 | 92.7/87.2 | 262.6/14.8 | 150.4/54.3 | 0.0/0.0 | 0.0/0.0 | 791.6/0.2 | 0 |
| bm_x86_ekran_fare_bolum_self_ps2 | 359.5 | 17.1/13.7 | 103.8/98.3 | 334.9/20.9 | 219.9/112.1 | 0.0/0.0 | 0.0/0.0 | 1105.1/0.3 | 0 |
| bm_x86_cok_surec_cocuk_bolum_c_6 | 215.3 | 3.8/1.5 | 90.3/84.9 | 214.8/9.5 | 110.5/71.0 | 0.0/0.0 | 0.0/0.0 | 647.8/0.2 | 0 |
| bm_x86_cok_surec_cocuk_bolum_c_1 | 217.0 | 4.1/1.5 | 91.6/86.6 | 216.6/9.7 | 110.3/71.0 | 0.0/0.0 | 0.0/0.0 | 652.9/0.1 | 0 |
| bm_x86_duzenle | 343.6 | 23.6/17.3 | 205.4/193.5 | 641.7/63.2 | 406.8/154.2 | 0.0/0.0 | 0.0/0.0 | 2050.8/0.6 | 0 |
| bm_x86_v1_tam_bolum_c_6 | 214.5 | 3.7/1.6 | 93.1/87.6 | 214.0/14.6 | 105.2/43.6 | 0.0/0.0 | 0.0/0.0 | 645.5/0.2 | 0 |
| bm_x86_v1_tam_bolum_c_1 | 212.0 | 4.1/1.4 | 90.5/85.2 | 211.8/14.9 | 105.4/43.6 | 0.0/0.0 | 0.0/0.0 | 637.7/0.1 | 0 |
| bm_x86_kaynak_cocuk_bolum_c_1 | 206.3 | 3.6/1.5 | 91.6/86.3 | 206.1/12.8 | 99.1/72.2 | 0.0/0.0 | 0.0/0.0 | 620.7/0.2 | 0 |
| bm_x86_uefi_kabuk | 224.6 | 1.4/1.4 | 19.6/19.4 | 203.7/33.3 | 196.9/107.4 | 0.0/0.0 | 0.0/0.0 | 450.2/0.1 | 0 |
| bm_x86_kabuk_tahliye | 303.1 | 18.0/12.1 | 187.5/176.0 | 602.7/35.7 | 379.8/206.7 | 0.0/0.0 | 0.0/0.0 | 1816.8/0.5 | 0 |
| bm_x86_v1_kesinti | 301.0 | 18.3/12.2 | 187.7/176.5 | 598.4/48.6 | 355.9/142.2 | 0.0/0.0 | 0.0/0.0 | 1804.2/0.4 | 0 |
| bm_x86_klavye16 | 297.6 | 17.8/12.2 | 185.1/173.2 | 591.4/20.5 | 372.6/302.0 | 0.0/0.0 | 0.0/0.0 | 1783.4/0.4 | 0 |
| bm_x86_kaynak_editor_bolum_c_1 | 206.6 | 4.1/2.1 | 101.0/95.4 | 206.3/18.2 | 90.4/52.2 | 0.0/0.0 | 0.0/0.0 | 621.6/0.2 | 0 |
| bm_x86_kaynak_cocuk_bolum_c_6 | 213.2 | 4.6/1.9 | 98.3/92.8 | 212.8/13.3 | 98.8/79.8 | 0.0/0.0 | 0.0/0.0 | 641.9/0.3 | 0 |
| bm_x86_kaynak_editor_bolum_c_6 | 210.1 | 5.1/2.0 | 99.4/93.4 | 209.8/19.8 | 95.0/57.0 | 0.0/0.0 | 0.0/0.0 | 632.1/0.2 | 0 |
| bm_x86_dosyalar_bolum_self_gezgin | 283.3 | 12.5/9.0 | 80.4/74.5 | 283.3/22.1 | 176.0/68.5 | 0.0/0.0 | 0.0/0.0 | 851.5/0.2 | 0 |
| bm_x86_dosyalar_bolum_c_gezgin_salt | 202.3 | 4.3/1.9 | 98.7/92.8 | 202.2/20.1 | 82.6/61.0 | 0.0/0.0 | 0.0/0.0 | 608.8/0.1 | 0 |
| bm_x86_tftp_teshis | 184.9 | 0.3/0.1 | 1.9/1.4 | 372.1/8.9 | 364.2/40.8 | 0.0/0.0 | 0.0/0.0 | 1295.6/0.0 | 0 |
| bm_x86_disk | 175.1 | 0.1/0.0 | 1.8/1.3 | 348.5/37.1 | 583.2/493.8 | 0.0/0.0 | 0.0/0.0 | 1223.7/0.1 | 0 |
| kem_os_pc_matris_gpt | 263.0 | 16.0/10.2 | 173.6/162.8 | 522.1/44.7 | 289.7/206.6 | 0.0/0.0 | 0.0/0.0 | 1574.0/0.3 | 0 |
| kem_os_pc_matris_mbr | 258.3 | 15.4/9.7 | 166.1/156.0 | 512.9/43.7 | 288.7/203.8 | 0.0/0.0 | 0.0/0.0 | 1546.3/0.3 | 0 |

## 2. Tekrarlanan işler

- `bm_x86_surec_harness.sh` tam dizin isteyen her turda 74 kaynağı işler. İlk 21 tamamlanmış çalışma dizininin dosya adı → SHA-256 tablolarında iki farklı küme vardı. `merhaba.elf` ile derleyiciyi ayırdım. 11 C ve 10 self-host turunda 1.554 ELF, derleyici başına birer küme ayrılınca 1.406 tekrar var. Bir özet değiştiğinde eşitlik bozuldu. Derleyicilerin ürettiği ELF'ler birbirinden farklı, her birinin kendi önbelleği gerekiyor.
- İlk 25 içindeki 12 tek C derleyicili `_bolum_c_` kapısının LLVM süresi 1.130,1 süreç-saniye, CPU 1.064,4 saniye. Bu sınıf bağlamayı ve sembol denetimini de içerir. Salt tekrar maliyeti veya duvar kazancı olarak okunamaz. İki program × iki derleyiciyle doğrudan `surec_elf.py` ölçümü aşağıda.
- İlk ölçümün 18.42’deki kesitinde aynı iki çekirdek anahtarı için 3 derleme, 26 isabet görüldü. Çekirdek zaten önbellekli. Ortak imaj üretimini tek merhaba.elf ile ayrı ölçtüm. Dört `imajlar` çağrısı 0,386 + 0,374 + 0,386 + 0,376 = 1,522 sn. Her seferinde dört imajın SHA-256 değerleri aynıydı. Konuk yazabildiği için imajlar paylaşılmıyor.
- GNU Make 4.3’te `test_tumu: export KEMGU_TAM_TAKIM := 1` yalnız bu hedeften erişilen işe geçiyor. `make a test_tumu` örneğinde doğrudan hedef a boş, test_tumu üzerinden b 1 gördü. Sıralayıcı hedefleri öne aldığı için ELF önbelleği kendiliğinden açılmayabilir. Profil koşusunda kullanıcı ELF isabeti sıfırdı.

| Derleyici | Program | Kapalı (sn) | Boş depo | İsabet |
|---|---|---:|---:|---:|
| C | merhaba | 0,430 | 0,369 | 0,107 |
| C | duzenle | 0,861 | 0,955 | 0,096 |
| self-host | merhaba | 0,384 | 0,421 | 0,104 |
| self-host | duzenle | 1,446 | 0,964 | 0,102 |

## 3. Bekleme envanteri

Dalga başlangıcında `tests/qemu/*.py` içindeki doğrudan `sleep` çağrıları, Python AST ile 12 yer. Kapsam ayrı işleyen yerel sunucular ve konuk kâhinleridir. Süre üst sınırı, her koşuda o kadar beklendiği anlamına gelmez.

| Dosya | Sayı | Süre ve karar |
|---|---:|---|
| arm_ag_yalitim | 2 | 20 ms aralıklı dosya görünürlüğü ve stream durumu, ortak 10 sn sınır. Dosya görünürlüğü yerine gerçek QMP bağlantısı beklenebilir. |
| arm_mcs_kahin | 1 | 12 ms sayaç/seri yoklaması, ilerleme şartlı üç dönem sınırı korunur. |
| bekle | 1 | Genel koşul yoklaması, kalan süreye kırpılıyor. |
| dalga42_saglam_kahin | 2 | 50 ms arena bekleme (10 sn), 250 ms yük temposu. İlki koşullu, ikincisi deney girdisi. |
| ag_dayaniklilik | 1 | 500 ms hat kesintisi, deney girdisi. |
| ag_ntp_kahin, ag_saglamlik_tel | 2 | NTP ve TCP gecikmeleri protokol girdisi. |
| dalga31_parola_kahin | 1 | 31 saniyelik kilit gözlemi korunur. |
| dalga43_yuk, dalga47_dayanik | 2 | Yük ve dayanıklılık zaman çizelgesi. |

Kabukta `test/calisma_dizini.sh` 100 ve 50 ms temizlik yoklamaları, koşucuda `kabul.py` 50 ms bellek payı yoklaması. Açılışın sessizlik döngüsü `acilis_karar.py` içindeki uyku parametresini kullanır ve doğrudan çağrı sayısına girmez. Zaman aşımı veya erken QEMU ölümü hata kalır.

## 4. Geç başlama

Dalga 61 `zaman.tsv` dosyasında başlangıca göre saniyeler. `selfhost/konak.kem` FORCE denetimi 0,02'de bitti. `cgboot-stage0` 402,85–403,42, `codegen_diff` 402,85–434,55 ve `ramdisk` 402,89–501,56 aralığındaydı. Bootstrap checker 1267,64 ve disk 1267,61'de başladı. 1266. saniyede 31 tarif bitti. İlk ikisinin hazır olmasından sonra sırasıyla 864 ve 766 saniye boşluk var. Dalga 62’de checker/disk başlangıcı 1272,67/1272,68, Dalga 63’te 1274,29/1274,31. Takım kilidi bütün ölçümün dışında. Bu iki tarifte .NOTPARALLEL veya ortak ürün kilidi yok.

GNU Make 4.3, -j4 ile 10 ms önkoşul → 20 ms ara ürün → 50 ms erken iş, ilk önkoşula bağlı 50 ms disk ve bağımsız 30 × 25 ms iş. Komut satırına erken ve disk önce yazılsa da Make ilk taramada hazır işleri dağıtırken yuva bekliyor. Önkoşuldan dönüş sonraki taramaya kaldı. Disk ve erken son iki sırada bitti. Aynı deneyde ilk 3 ve 7 bağımsız işten sonra sadece sıralama amaçlı iki boş tarifle Make’e yeniden tarama fırsatı verince ilk denemede ikisi de ilk 12 sonuç arasına girdi. Tekrarda sonuncusu 13. sıradaydı. Kilit, QEMU ve FORCE olmadan aynı gecikme üretildi.

## 9. Alt ağaç süresi

Dalga 63 kaydında 219 kökün 21'inde bağımlılık zinciri tek kapı süresinden bir saniyeden fazla uzun. RAM disk ve disk sıralı olduğundan 174,67 yerine 274,12 sn, ARM işletim sistemi ve ağ için 414,52 yerine 436,59 sn. Kaynak grubunun toplamı 1.205,24 sn, paralel zinciri 208,88 sn. Öne alınan üç kök korunuyor. Sonra rapordaki en uzun bağımlılık zinciri ve alt make kapsamındaki en uzun kapının büyüğü, eşitlikte yinelenmeyen toplam iş kullanılır.

## Ek havuz, seçici geriye dönük denetimi

`origin/main` ilk ebeveyn zincirinden 54–63 numaralı birleşmeleri seçtim. Her biri için `git diff --diff-filter=A --name-only -z <birleşme>^1 <birleşme>` yollarını tek tek `kapi_secici.sec` ile sınadım. Bu ölçü, tek bir yeni dosya değişse eşleşme yokluğu nedeniyle kaç kez tam takım seçileceğini gösterir. Gerçekte yapılan tam koşum sayısı değildir.

| Dalga | Yeni | Birleştiği gün eşlenmeyen | Dalga 64 başında | Son |
|---|---:|---:|---:|---:|
| 54 | 20 | 14 | 14 | 0 |
| 55 | 16 | 10 | 9 | 0 |
| 56 | 29 | 22 | 17 | 0 |
| 57 | 15 | 8 | 6 | 0 |
| 58 | 28 | 21 | 20 | 0 |
| 59 | 36 | 32 | 16 | 0 |
| 60 | 44 | 40 | 15 | 0 |
| 61 | 37 | 33 | 14 | 0 |
| 62 | 46 | 0 | 0 | 0 |
| 63 | 24 | 0 | 0 | 0 |
| Toplam | 295 | 180 (%61,0) | 111 (%37,6) | 0 |

Dalga 58’de açıkça tam takım isteyen iki yol korunur. Harita yalnız kök takımın hedeflerini seçebilir. Ayrı donanım ve yük senaryoları için ilgili dalganın alt Makefile hedefleri ayrıca gereklidir. Yeni ve tanınmayan dosyalar yine tam takım seçer.

## Ek havuz, son takımın konak ve disk ölçümü

63d86fed üzerinde 264 kapı, 556 tarif satırı. Örneklenen CPU saniyeleri QEMU 8.877,49, Python 1.603,17, LLVM 669,28, KEMGU 119,48 ve diğer 397,68. Bunlar önbelleği dolu Spark koşusuna ait. Başlangıçtaki 25 kapı ölçümünde ELF önbelleği kapalıydı.

`build/` altındaki imaj ve derleme işlerini karşılaştırmak için Linux süreç ağacının blok yazımını kullandım. Toplam 116,59 GiB. `ru_oublock × 512` tüm yolları kapsar, günlükler ve başka dizinler de sayılabilir. `build/` dizininin koşu sonundaki boyutu ise 11.452.416 bayt azaldı. Dört imajlık kontrollü deneyde FAT ara kopyalarının kaldırılması tur başına yazımı 26.320.896 bayttan 11.640.832 bayta düşürdü. Dört imajın içerik özetleri korundu.

| Sıra | Kapı | Yazım (MiB) |
|---:|---|---:|
| 1 | `calistir_bm_x86_v1_kesinti` | 6880,91 |
| 2 | `calistir_bm_x86_disk` | 6183,38 |
| 3 | `calistir_kem_os_pc_matris_mbr` | 5540,82 |
| 4 | `calistir_kem_os_pc_matris_gpt` | 5539,82 |
| 5 | `calistir_bm_x86_duzenle` | 3876,80 |
| 6 | `calistir_bm_x86_ekran_fare_bolum_self_ps2` | 3806,60 |
| 7 | `calistir_bm_x86_ekran_fare_bolum_c_ps2` | 3422,21 |
| 8 | `calistir_bm_x86_kabuk14_1` | 3100,72 |
| 9 | `calistir_bm_x86_kabuk14_6` | 3100,06 |
| 10 | `calistir_bm_x86_boru` | 2957,01 |
| 11 | `calistir_bm_x86_ps2_irq_self` | 2376,41 |
| 12 | `calistir_bm_x86_ps2_irq_c` | 2257,62 |
| 13 | `calistir_bm_x86_v1_tam_bolum_self_1` | 2131,53 |
| 14 | `calistir_bm_x86_v1_tam_bolum_self_6` | 2128,63 |
| 15 | `calistir_bm_x86_ps2_karma_self` | 2128,54 |
| 16 | `calistir_bm_x86_v1_tam_bolum_c_6` | 2120,02 |
| 17 | `calistir_bm_x86_v1_tam_bolum_c_1` | 2117,02 |
| 18 | `calistir_bm_x86_ps2_karma_c` | 2100,77 |
| 19 | `calistir_bm_x86_surec` | 1827,04 |
| 20 | `calistir_bm_x86_ag_pc` | 1800,18 |
