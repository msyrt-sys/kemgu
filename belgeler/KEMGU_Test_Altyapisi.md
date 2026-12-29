# KEMGU test altyapısı

## Tam takımı çalıştırma

Depo kökünde aşağıdaki komut her kapının çıktısını bir arada gösterir ve ölçüm raporunu üretir.

```sh
make -j10 --output-sync=target test_tumu_olcum
```

`build/zaman.tsv` her tarif satırının hedef adını, başlangıcını, bitişini ve çıkış kodunu tutar. `build/zaman_raporu.txt` duvar saatini, kapı başına toplamı, en uzun 15 kapıyı, başarısız hedefleri ve disk büyümesini gösterir. Paralel kapıların süreleri örtüştüğünden toplamları duvar saatini aşabilir. Başarılı takım sonunda yeni geçici koşum dizini sayısı sıfır olmalıdır. Aynı çalışma ağacında ikinci bir ölçümlü takım, birincinin süre ve disk raporunu yayımlamasını bekler.

```sh
make -j10 --output-sync=target test_tumu
ZAMAN_BUTCE_SIKI=1 make -j10 --output-sync=target test_tumu_olcum
make calistir_kapi_butcesi calistir_disk_denetimi
```

Bütçeler `test/kapi_butce.tsv` içinde saniye cinsindendir. Taban için aynı makinede üç tam koşum alınır. Başlangıç bütçesi ölçülen en büyük sürenin 1,5 katının yukarı yuvarlanmış değeridir ve en az 60 saniyedir. Raporda bütçesiz veya bütçesini aşan kapı işaretlenir. Sıkı kipte raporlayıcı bütçe ihlalinde 3 döndürür. GNU make bir tarif başarısız olduğunda kendi hata kodunu döndürür.

## Değişikliğe göre seçim

```sh
make test_secili TABAN=origin/main
python3 tools/kapi/kapi_secici.py --taban origin/main
python3 tools/kapi/kapi_secici.py --dosya drivers/nvme/komut.kem
```

İlk komut seçilen kapıları varsayılan olarak iki işle çalıştırır. Sıralı çalıştırmak için `make -j1 test_secili TABAN=origin/main` kullanın. Python komutları her dosya için eşleşen kuralı ve seçimi yazdırır. Çalışma ağacındaki ve indeksteki değişiklikler ile izlenmeyen dosyalar dahildir. Yeniden adlandırmanın hem eski hem yeni yolu değerlendirilir. Temiz ağaçta kapı çalışmaz. Bilinmeyen bir yol, derleyici, runtime C kodu, Makefile, boot veya linker değişikliği tam takımı seçer.

Sabit bildirimler `test/kapi_haritasi.d/*.tsv` dosyalarındadır. Dosya adı ve satır sırasına göre ilk eşleşme kazanır. Yinelenen desen iki konumuyla birlikte hata verir. Üretilen sürücü satırları `tools/kapi/surucu_kapilari.tsv` dosyasından okunur ve `python3 tools/kapi/kapi_haritasi.py --yaz` ile yenilenir. Belgeye özgü kurallar genel belge kuralından önce gelir. ABI, gramer ve dil kartı için ilgili tüketici kapıları da seçilir. Sürücü alanları Make tarifleri, harness girdileri ve geçişli KEMGU içe aktarmalarından üretilir. Örneğin tek başına sim sürücüsü köprü kapısını, x86 kabuğuna giren bir ağ modülü ise kabuğu kullanan çok sayıda QEMU kapısını seçer. Sürücü tablosu güncel kaynaklarla uyuşmazsa seçici tam takıma döner.

```sh
python3 tools/kapi/kapi_haritasi.py --yaz
make calistir_kapi_secici
python3 tools/kapi/secici_gecmisi.py --adet 30
```

Son komut belirtilen commit'lerin kendi kaynaklarını ve Make hedeflerini kullanır. Birleştirme commit'lerinde fark ilk ebeveyne göredir. Ortak harness içindeki koşullu kaynaklar fazladan kapı seçebilir.

## Belge değişikliğini sınama

```sh
make -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154
python3 -B tools/belge/iddia154.py
```

İlk komut yerel bağ denetimini de çağırır. [Okur dizininde](README.md)
her güncel belge bir kez yer alır. Tarihî belgelerin ilk satırı güncel
başvuruya bağlanır. Denetçi yol, hedef ve seçenekleri tarar, örnekleri
`--check` ile sınar. Beklenen ret için kod bloğunun hemen üstüne
`<!-- ret T020 satir=1 -->` gibi bir kayıt koy. Satır numarası isteğe bağlıdır.
Kütüphane sayfalarında `kemgu-govde` bir işlev içinde sınanır, `imza`
doğrudan modül kaynağıyla karşılaştırılır.

İkinci komut arşivi de tarar ve oluşturduğu TSV dosyasının yolunu basar.
Bu dosyada her adayın belge ve satır bilgisi bulunur. Kabuk komutları
çalıştırılmaz. Bağlama bağlı sayılar için ilgili deneyin kaydına bak.

## Üretilen dosyaları yenileme

`tools/kapi/uretilenler.tsv` her çıktının üreticisini ve girdilerini listeler. Kaynak değişikliğinden sonra depo kökünde çalıştırın.

```sh
make uretilenler_yenile
make calistir_uretilenler calistir_tarif_tasinabilir
```

İlk komut değişen türevleri yazar. İkinci komut güncelliği ve tariflerdeki sabit POSIX yollarını denetler. Yeni tarifler `tests/drivers/mk/` altından yüklenir. [Birleşme adımları](../docs/drivers/dalga71_birlesim.md) Git sürücüsü önerisini ve çift desenlerin nasıl çözüleceğini açıklar.

## Yük altında süre karşılaştırması

```sh
python3 tools/kapi/yuk_raporu.py build/zaman.tsv
python3 tools/kapi/yuk_raporu.py --taban build/onceki.tsv build/zaman.tsv
```

İlk komut yerel medyanları kullanır. İkincisi önceden saklanmış bir ölçümü taban alır. Araç `test/olcum/zaman.tsv` biçimini ve beş sütunlu sınıflı kayıtları okur. Başarısız ölçümler medyana katılmaz. Kilit günlüğü varsa koşumun başlangıcını aynı dizindeki son beş dakikada alınan kilitle eşleştirir. Kuyrukta geçen süreyi ayrı verir. Bir dalın kuyrukta olması o sırada QEMU çalıştırdığını göstermez.

## Çekirdek önbelleği

UEFI ve sekiz x86 harness'ı `test/cekirdek_onbellek.sh` kullanır. Anahtar derleyici ikilisini, bütün yamalar uygulandıktan sonraki birleşik kaynağı, içe aktarılan modülleri, IR süzgecini, bağlayıcı betiğini, başlangıç nesnelerini, derleme komutunu ve araç sürümlerini kapsar. `ham.ll`, `k.ll`, `k.o` ve `k.elf` birlikte yayımlanır. Kopyalama sırasında bir kayıt budanmışsa harness yeniden derler. Önbellek en son kullanılan 64 kaydı tutar.

```sh
make calistir_cekirdek_onbellek
KEMGU_CEKIRDEK_ONBELLEK=0 make calistir_bm_x86_ekran
KEMGU_CEKIRDEK_ONBELLEK_KOK=build/deney_onbellek make calistir_bm_x86_ekran
```

Bayt eşitliği kapısı isabeti, önbelleksiz ürünü ve anahtarı değiştirmesi gereken girdileri dener. Sabotajdan sonraki temiz koşum için özel kök kullanmak deneyleri ayırır.

## Yeni harness için kontrol listesi

- Kabukta `test/calisma_dizini.sh`, Python'da `tests/qemu/calisma_dizini.py` ile `build/` altında koşuma özel dizin aç. Başarıda temizle. Hatada tanı yolunu bildir ve çıktıları koru.
- Seri günlük, QMP soketi, yazılabilir disk ve QEMU çıktıları aynı koşuma ait olsun. Ortak disk tabanını salt okunur veya snapshot kipinde aç. TCP dinleyicisinin sahip olduğu portu kullan.
- Ortak ürünün tek Make üreticisi olsun. Uzun süre paylaşılan sabit ürünler için aynı dosya kilidini bütün kullanıcılar alsın. `test/olcum/paylasim_izinleri.tsv` içindeki her kaydın korumasını açıklayan gerekçesi bulunur.
- QEMU'nun hazır olduğunu seri işaretinden, gerçek QMP bağlantısından veya bellek sayacından ölç. `tests/qemu/bekle.py` beklenen koşulu, zaman sınırını ve son gözlemi birlikte bildirir. Protokolün gerektirdiği süreyi ayrıca belirt.
- Yeni hedefi `test_tumu` ve bütçe tablosuna ekle. Bölünen bir hedefin eski adı parçaları önkoşul olarak tutar. `calistir_kapi_kapsam` sekiz şemsiyenin çağrı kapsamını denetler. `calistir_paylasim_denetimi` sabit kaynak ve dinleyici çakışmalarını arar.
- Çıkış kodunu kaydet. Bash'te bir komutu `tee` ile günlüğe alırken `PIPESTATUS` dizisini boru hattından hemen sonra kopyala. Yerel Windows Python'una çağrılan aracı `shutil.which` ile çöz ve Türkçe metni UTF-8 olarak aç.

## CI ve ölçümlerin kapsamı

Linux işi paralellik için `nproc`, MSYS2 işi `NUMBER_OF_PROCESSORS` kullanır. Her iki işte GNU make hedef çıktısı birlikte yazılır. Linux'ta ölçümlü takımın raporu Actions günlüğündedir. Windows'ta tam takımın derleme ve host denetimleri koşar. Bir QEMU kapısı gerekli araçlar bulunmadığı için atlandığında günlükteki atlama bildirimi, o mimarinin çalışma zamanı için kanıt sayılmaz. Gerçek QEMU denetimleri ayrıca geliştirme makinesinde koşulur.

| DGX Spark, ARM ana makine | Tam takım duvar saati | En uzun kapı |
|---|---:|---:|
| Bölüm 1, üç taban koşumu, 10 işçi | 37:31 / 35:00 / 34:18 | Kapı başına üç ölçüm bulgular belgesinde |
| Bölüm 4, uzun kapılar bölündükten sonra, 10 işçi | 25:08 | 8:30 |
| Bölüm 5, olay beklemeleri, 10 işçi | 23:03 / 23:13 / 23:01 | Son koşum 8:37 |
| Bölüm 6, seri | 4 sa 48 dk 11 sn | |
| Bölüm 6, 10 işçi | 23:24 | 8:41 |
| Bölüm 6, 20 işçi | 14:59 / 15:10 | |

İkinci taban koşumunda semafor gözlemcisi aralıklı hata verdi. Bölüm 6'da gözlemci düzeltildikten sonra tablodaki son dört koşum geçti. Bu makinede x86 konuklar TCG ile çalışır. Host yükü, kullanılabilen araçlar, önbellek ve koşulacak kapılar değiştiğinde süreler de değişir. Ham ölçümlerin, geçici dizinlerin ve hataların ayrıntıları [Dalga 18 bulgularında](../otomasyon/chatgpt/codex18_bulgular.md) yer alır.

## Altyapı kapılarının ölçülen kapsamı

| Değişiklik | Ölçüm ve kâhin |
|---|---|
| Kapı bütçesi | Üç taban koşumu kapı başına ayrı kaydedildi. 120 sn ek bekleme, 60 sn bütçede sıkı rapora rc=3 verdi. |
| Disk sahipliği | Temizliği kaldırılan MSI koşumu geçti. Disk denetimi koşumdan kalan dört dizini adıyla buldu. Hata dizinleri tanı için korunur. |
| Çekirdek önbelleği | Sekiz PVH girişinde dokuz derleme yolunun toplamı 23,220 sn'den 0,746 sn'ye indi. Önbelleğin kendi deneyi çıkarıldığında tam takımda isabet 122'den 133'e, derleme 11'den sıfıra gitti. |
| Bölünmüş hedefler | Sekiz şemsiye ve 21 parçada 288 kâhin işlemi, gerçek QEMU günlüklerinde önce ve sonra aynı 302 sonuç. |
| Olay beklemeleri | 68 eski bekleme sınıflandırıldı. RTC 20/20 açılışta ilerledi. Durmuş RTC ve hiç gelmeyen hazır işareti süre sınırında saptandı. |
| Paralel kaynaklar | 428 kaynak ailesi ve 1.283 sahiplik kaydı denetlendi. Aynı dizini paylaşan iki tarif statik denetimde ve gerçek paralel koşumda yakalandı. |
| Kapı seçimi | 30 geçmiş commit'te 26 tam takım, dört belge seçimi. Kaçırılan QEMU kapısı sıfır. Bu örneklemde yalnız sürücü değiştiren commit yoktu. Beş sürücü alanı ayrıca sabit örneklerle sınandı. |
| CI | D-772'de iş süreleri Linux 35:17, Windows 1:03:43. İki işte altışar Make komutu, CI'ın verdiği işlemci sayısıyla paralel çalışır. |

`KEMGU_QEMU_SMP=4` ile genel UEFI kabuk kâhini dört vCPU kullanır. Süreç senaryosu için açıkça verilen `SUREC_SMP` önceliklidir. Kâhin işlemci numaralarını ve host iş parçacıklarını QMP üzerinden okur. PC matrisi her disk, klavye ve bölüm birleşiminin üç açılışını 1, 2 ve 4 vCPU'ya dağıtır. [Matrisin](../tests/qemu/pc_matris.py) 12 birleşimi üçer turda toplam 36 açılış yapar. [SMP kapıları ve ölçümleri](KEMGU_OS_SMP.md)

GNU make bağımsız kapıları dağıtır. [Süreç betiği](../test/bm_x86_surec_harness.sh) `build/codegen` ile tek tur başlatır. Eski ölçümlerde C ve KEMGU sütunları ayrıydı. Bugünkü [derleme yolunda](MIMARI.md) `build/kemgu` aynı ikilinin kopyasıdır.

## Dalga 18 ölçümü (x86 SMP dahil)

Aynı DGX Spark üzerinde `make -j10 --output-sync=target test_tumu_olcum` 22:53 sürdü. 187 kapı içinde en uzun hedef `c-kahin-son:calistir_bm_x86_ag_saglamlik_self_aktarim` (6:51) oldu. `make -j20 --output-sync=target test_tumu` 18:43 sürdü. İki takım da geçti. Ölçümlü koşum sonunda geçici dizin sayısı sıfırdı. [Kapı başına son süre ve bütçe tablosu](../otomasyon/chatgpt/codex18_bulgular.md#son-kapı-bütçeleri)

## ARM QEMU ve hızlandırıcı seçimi

`KEMGU_ARM_HIZ=auto` varsayılandır. Linux ARM64 üzerinde süreç /dev/kvm aygıtını okuyup yazabiliyorsa ortak yürütücü KVM, diğer konaklarda TCG seçer. Zorunlu `kvm` isteği karşılanamazsa başlatma hata verir. TCG için varsayılan CPU cortex-a72 ve GICv2, Spark KVM için host CPU ve GICv3’tür. CI ortamı `KEMGU_ARM_HIZ=tcg` ayarlar. GIC/SMP matrisleri TCG’nin iki GIC sürümünü koşar, KVM seçilebilen ölçüme GICv3/KVM hücresini ekler. [Yürütücü](../tools/qemu_arm.py) · [CI yapılandırması](../.github/workflows/ci.yml)

```sh
KEMGU_ARM_HIZ=tcg make calistir_kem_os_arm
KEMGU_ARM_HIZ=kvm make calistir_arm_smp
KEMGU_ARM_HIZ=tcg make -j10 --output-sync=target test_tumu_olcum
KEMGU_ARM_HIZ=kvm make -j10 --output-sync=target test_tumu_olcum
KEMGU_ARM_HIZ=kvm make -j20 --output-sync=target test_tumu_olcum
```

Seri kapısı beklenen **tam satırı** görünce QEMU’yu kapatır. Süre üst sınırı, konuk donduğunda hatayı belirler. Günlükte hızlandırıcı, GIC sürümü, QEMU çıkış durumu ve süre bulunur. QMP kapıları çalışan VM’nin CPU listesini ve konuk RAM’ini okur. Ölçümlü tam takım duvar süresini ve kapı başına süreyi ayrı yazar. Paralel kapı sürelerinin toplamı duvar süresini aşabilir. Eski TCG tarifinde kalan altı ağ örneği ile aralıklı KVM MCS bulgusu, hedef bazında envanterde kayıtlıdır. [Ölçümler ve kapsam](../otomasyon/chatgpt/codex19_bulgular.md) · [ARM SMP mimarisi](KEMGU_OS_ARM_SMP.md)

| Spark, 201 kapı | Tam takım | ARM QEMU sınıfındaki kapı sürelerinin toplamı | Bütçeyi aşan kapı |
|---|---:|---:|---:|
| KVM, -j10 | 24 dk 43 sn | 125,3 sn | 3 |
| TCG, -j10 | 24 dk 34 sn | 104,1 sn | 3 |
| KVM, -j20 | 19 dk 02 sn | 123,4 sn | 34 |

Üç koşum da rc=0 verdi. Süre bütçeleri varsayılan raporda uyarıdır. Stres koşusunda daha çok kapı eşzamanlı çalıştığı için tam takım süresi düşerken tekil süre aşımlarının sayısı arttı. Üç tekil koşumda da geçen 67 ARM hedefinin toplamı eski TCG tariflerinde 1134,15 sn, yeni TCG tariflerinde 99,69 sn ve KVM’de 135,16 sn idi. KVM ile çalıştırılan OS hedefi ayrıca iki TCG denetimi içerir. Tam takım tablosunun ARM sütunu bütçe sınıflandırmasını kullanır. [Başlangıç ve bölüm 19 kapı tabloları](../otomasyon/chatgpt/codex19_bulgular.md)

## Dalga 20 tam takım ölçümü

Aynı kısa worktree'de `KEMGU_ARM_HIZ=kvm` ve `KEMGU_ARM_HIZ=tcg` ile ayrı `make -j10 --output-sync=target test_tumu` ölçümleri alındı. Stres koşumu KVM ile `-j20` kullandı. Her koşum kendi ZAMAN_KAYDI dosyasına yazdı. Kısa çalışma yolu önemlidir, QMP soket adı Linux'ta 108 baytlık sun_path alanına sığmalıdır.

| Koşum | Taban süre | Son süre | Son kapı sayısı | ARM kapı sayısı | ARM kapı süre toplamı |
|---|---:|---:|---:|---:|---:|
| kvm-10 | 26:10 | 27:59 | 215 | 23 | 8:35 |
| tcg-10 | 24:30 | 25:20 | 215 | 23 | 6:25 |
| kvm-20 | — | 20:13 | 215 | 23 | 7:37 |

[ARM kapılarının tek tek süreleri ve taban karşılaştırması](../otomasyon/chatgpt/codex20_bulgular.md)

## Dalga 21 x86 QEMU kapıları

Kapılar kısa worktree yolunda QMP, fiziksel bellek, GOP, FAT32 ve yerel Ethernet gözlemleriyle çalışır. USB matrisinde klavyeden gerçek komut gönderilir. Tam takım ve ölçüm komutları sırasıyla `make -j10 --output-sync=target test_tumu` ve `make -j10 --output-sync=target test_tumu_olcum`.

=== ZAMAN RAPORU: duvar saati 27 dk 21 sn · 225 kapı · kapı toplamı 4 sa 05 dk 27 sn · derleme/diğer 00 dk 36 sn ===

| Yeni kapı | -j10 #1 | -j10 #2 | -j10 #3 | -j20 |
|---|---:|---:|---:|---:|
| calistir_x86_acilis_kaydi | 52.13 sn | 63.74 sn | 83.79 sn | 124.01 sn |
| calistir_x86_ag_dayaniklilik | 62.34 sn | 76.09 sn | 88.53 sn | 82.40 sn |
| calistir_x86_dsdt | 31.37 sn | 36.91 sn | 54.56 sn | 74.80 sn |
| calistir_x86_erken_gop | 43.67 sn | 53.10 sn | 71.09 sn | 111.03 sn |
| calistir_x86_kabuk_gecmisi | 39.72 sn | 48.54 sn | 55.66 sn | 90.27 sn |
| calistir_x86_kalici_ev | 36.42 sn | 49.53 sn | 57.48 sn | 94.08 sn |
| calistir_x86_kok_guvenligi | 32.30 sn | 41.27 sn | 52.41 sn | 80.95 sn |
| calistir_x86_pc_genis | 122.71 sn | 128.56 sn | 110.47 sn | 251.16 sn |
| calistir_x86_rtc_fat | 22.50 sn | 29.88 sn | 38.25 sn | 57.29 sn |
| calistir_x86_tani_imaji | 16.10 sn | 17.89 sn | 20.69 sn | 24.05 sn |
| calistir_x86_usb_cikar_tak | 37.10 sn | 43.81 sn | 54.52 sn | 90.10 sn |
| calistir_x86_usb_cok_uc | 42.25 sn | 33.14 sn | 41.75 sn | 71.75 sn |
| calistir_x86_usb_matris | 78.33 sn | 69.07 sn | 88.81 sn | 141.14 sn |

## Dalga 64 ölçümü ve önbelleği

`python3 -B tools/kosucu/profil.py calistir_bm_x86_smp_bellek` Linux'ta o kapının make ağacını ölçer. Süreç duvarı ve CPU sayaçlarını ayrı yorumlayın. Bir kapı grubunda en uzun bağımlılık zinciri önceliği belirler. Paralel kardeş süreleri yalnız eşitlikte toplam iş olarak kullanılır. Yerel ölçümlü takımın geçici `tarama.mk` dosyası bir grup hazır işten sonra GNU Make'in önceki önkoşullara dönmesine fırsat verir. Kapıların birbirine başarı bağımlılığı eklenmez.

Kullanıcı ELF anahtarı birleşik kaynak, içe aktarılan modüller, kullanılan derleyiciler, bağlayıcı betiği, AWK süzgeci, derleme komutlarını ve bayraklarını taşıyan Python kaynağı, araç yolları ve araç içeriklerini kapsar. Kip, program adı, varsa gömülen veri, IR ve derleyici yardımcı girdileri de anahtardadır. Yazım anahtar kilidi altında geçici dosyadan atomik değiştirmeyle yapılır. İsabette ELF, yükleme ve sembol denetimleri yeniden çalışır. Konuğun yazabildiği disk imajları her koşuya özeldir.

`KEMGU_ELF_ONBELLEK=1` seçili koşuda da açar, `0` kapatır. `KEMGU_ELF_ONBELLEK_KOK` ayrı depo seçer. Temizlik için işlerin bitmesini bekleyip varsayılan `build/surec_elf_onbellek` dizinini silin. Çekirdek deposu ayrıdır. `make -f tests/drivers/Makefile.drivers test-dalga64` aynı boyda kaynak değişimini ve değişiklik geri alındığında isabeti sınar.

| Ölçüm | Önce | Sonra |
|---|---:|---:|
| 640×480, tek farklı piksel, 15 tur medyan | 42,88 ms | 4,45 ms |
| 640×480, tüm pikseller farklı | 45,34 ms | 4,89 ms |
| 640×480, eşit kare | 4,45 ms | 3,51 ms |
| 63 / 64 ara takım kapı toplamı | 3 sa 40 dk 39 sn | 3 sa 29 dk 46 sn |

Açılışta 650 ms sınırı korunur. Çekişme altında aşım varsa derleyici başına en çok bir kez yeniden ölçülür. Yerel rapor `build/kosucu/olcum/acilis.json` kaydından sayıları gösterir. [TCG ve KVM bellek kontrolü](../docs/drivers/codex64_kvm.md) bağımsız sayfa hesabını anlatır.
