# Dalga 243 · H7 kapı süreleri
İlk 30 kapının 25’i iki turda da geçti. Beşinde hata sürdü. [Evre tablosu](codex243_evre.tsv) bütün sonuçları içeriyor.
Başarılı çiftler 4.158,452 saniyeden 3.527,527 saniyeye indi. Gözlenen fark 630,925 saniye (%15,17). İlk otuzda %30 hedefi karşılanmadı.
Süreç matrisinin on senaryosu sekiz açılışta geçti. ASan kapısında 144 geçiş korundu. ARM nesne paylaşımı iki clang çağrısını kaldırdı.
En uzun üç kapıyı üçer kez ölçtüm. Temiz kurulum geçti. İki sürücü şemsiyesi hata verdi. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

## 1 ve 5. Otuz kapının karşılaştırması

Hata verenleri de içeren ham süreler 5.857,027 ve 4.904,317 sn. Hata, sonraki denetimleri durdurabildiği için bu toplamdan kazanç çıkarmadım. Başarılı 25 çiftte %30 için gereken süre en fazla 2.910,916 sn olurdu. Farklar paylaşımlı makinede tekil kapıların gözlemleridir. Aynı alt hedef birden fazla şemsiyede çalışabildiğinden toplamlar bütün takımın duvar süresini vermez.

| Kapı | Önce (sn) | Sonra (sn) | Her iki tur |
|---|---:|---:|---|
| `kurulum_komutlari` | 517,849 | 618,026 | Geçti |
| `calistir_x86_surucu_seri` | 524,089 | 412,697 | Hata |
| `calistir_kem_os_arm_ag` | 291,916 | 138,999 | Geçti |
| `calistir_bm_x86_boru` | 373,363 | 241,470 | Geçti |
| `calistir_surucu_konak` | 619,499 | 534,457 | Hata |
| `calistir_bm_x86_ekran_fare_bolum_ps2` | 259,427 | 226,566 | Geçti |
| `calistir_arm_surucu_ssh` | 329,843 | 259,508 | Hata |
| `calistir_bm_x86_tftp_teshis` | 183,865 | 181,754 | Geçti |
| `calistir_x86_surucu_kabuk` | 74,640 | 81,034 | Geçti |
| `surum143_prova` | 100,452 | 90,067 | Geçti |
| `calistir_bm_x86_kabuk_tahliye` | 170,626 | 133,149 | Geçti |
| `calistir_dizi_sinir_test` | 18,932 | 22,191 | Geçti |
| `calistir_masa139` | 79,858 | 31,203 | Hata |
| `calistir_gunluk_masa127` | 116,826 | 68,286 | Geçti |
| `kesinti93` | 96,154 | 25,333 | Geçti |
| `calistir_kem_os_pc_matris_mbr` | 192,212 | 177,305 | Geçti |
| `calistir_bm_x86_disk` | 145,286 | 138,925 | Hata |
| `calistir_ortak_kur` | 135,765 | 145,065 | Geçti |
| `calistir_bm_x86_kabuk14_1` | 211,766 | 136,088 | Geçti |
| `calistir_bm_x86_tcp_kayip` | 128,868 | 139,277 | Geçti |
| `calistir_kem_os_pc_matris_gpt` | 180,476 | 167,837 | Geçti |
| `calistir_bm_x86_uefi_kabuk` | 184,808 | 184,114 | Geçti |
| `calistir_bm_x86_surec` | 199,065 | 131,391 | Geçti |
| `calistir_bm_arm_es101` | 104,737 | 78,294 | Geçti |
| `calistir_asan_denetim` | 51,933 | 25,415 | Geçti |
| `calistir_bm_x86_kabuk` | 102,687 | 66,275 | Geçti |
| `calistir_bellek_bitti` | 26,524 | 26,865 | Geçti |
| `calistir_bm_x86_apic` | 159,778 | 156,048 | Geçti |
| `calistir_bm_x86_cok_surec_arka` | 149,673 | 137,835 | Geçti |
| `calistir_bm_x86_belge15` | 126,110 | 128,843 | Geçti |

## Ayrı deneylerle doğrulanan değişiklikler

| İş | Paylaşımsız en kısa | Sıcak en kısa | Doğrulanan fark |
|---|---:|---:|---|
| ESP dosyasını kurma, kopya ve fsck | 0,09767 sn | 0,05781 sn | Aynı diskin ikinci üretimi kalktı |
| Matrisin ilk üç salt okuma senaryosu | 19,948 sn | 11,744 sn | Üç açılış bir açılışa indi, beş kullanıcı programı çalıştı |
| ARM LLVM deneyinde ELF üretme | 86,4439 sn | 0,9291 sn | 12 yerine 10 dış komut, beş ELF bayt bayt aynı |
| ASan denetiminin tamamı | 51,933 sn | 19,156 sn | İki çalışma zamanı nesnesi koşu başına birer kez derlendi |

Süreler aynı işlemci kümesinde yinelenen ölçümlerin en küçüğü. %3 altı farkı kazanç saymadım. İlk üç satır birer alt iş. Bu süreleri kapı toplamlarına ayrıca eklemedim. Tam kapı çiftlerinde aynı anda sistem yükü, eski önbelleklerin doluluğu ve tekil komutların sırası değişebiliyor. Örneğin boruda Dalga 54 alt işi 131,783 saniyeden 21,516 saniyeye indi. ESP isabeti başına yaklaşık 40 ms tasarruf bu farkı açıklamıyor.

### 2. İmajlar

`tests/qemu/imaj243.py` anahtarda rol adlarını, her ikili girdinin SHA-256 özetini, iç içe dizilerin sınırlarını, sayıları, bayrakları ve yazıcı kaynaklarını kullanır. EFI, çekirdek, isteğe bağlı RAM diski ve tüm seçenekler yazıcıya giden aynı girdilerden gelir. Ortak depodaki seyrek dosyanın damgası anahtara ve içeriğe bağlıdır. Kilit altında yayımlanır. Her konuk ayrı yazılabilir dosya alır. Python okuyucusu ve fsck isabette de çalışır.

İlk soğuk kurulum 0,11184 sn. CPU 18 üzerinde ikinci bağımsız yedi ölçümde en kısa süreler 0,10660 ve 0,06016 sn. İki dizide de aynı disk özeti alındı. MBR ve GPT kapılarının her birinde 18 ESP için bir üretim ve 17 isabet görüldü. Matrislerin bütün aygıt, klavye, bellek ve SMP açılışları korundu.

### 3. Ortak açılış

`tests/qemu/surec_kahin.py` yalnız `matris` içinde bitişik `baslat`, `dosya` ve `buyuk` senaryolarını birleştirir. `merhaba` her senaryoda yine çalışır. Kedi ve say programlarının çıktısı, PID dizisi ve çıkış kodları denetlenir. Ara sınırda etkin süreç kalmaması, son PID, boş çerçeve sayısı, başlangıç dizini, boş RAM dizini, ekran, ESP, kullanıcı dosyaları ve diğer diskler sınanır. Yazma ve farklı donanım isteyen işler kendi açılışında kalır.

CPU 18,19 üzerinde ayrı açılışlar 19,948 ve 25,620 sn, ortak açılış 11,744 ve 11,758 sn. Tam süreç kapısında on senaryonun tamamı geçti. Matris açılışı 10'dan 8'e, ek önkoşulla birlikte konuk sayısı 11'den 9'a indi. Sekiz ESP kopyasında bir üretim, yedi isabet.

### 4. Konak derlemeleri

Linux ARM ağ deneylerinde geçici dizinler arasında clang nesnesi paylaşılır. Anahtara süzülmüş IR, derleyici ve araç içerikleri, modüller, bayraklar ve üretici girer. Bilinmeyen derleyici içi dosya başvurularında doğrudan derleme korunur. Sonraki adımlar kendi kopyalarını alır. CPU 18 üzerinde soğuk ortak üretim 88,8464 sn. Her ELF 1.812.104 bayt ve SHA-256 özeti `979b1410b99eb84ee3a022ef0c721599becf7573a122009aecd3cbf6c85222f9`. ARM ağ kapısının ilk, soğuk ve sıcak süreleri 291,916 / 236,489 / 138,999 sn. Her koşuda 415 QEMU süreci, Dalga 56'da 123 örnek.

Linux ASan tarifinde `BASH_ENV` kullanıcı tarafından ayarlanmamışsa yalnız denetim betiğine bir kabuk işlevi yüklenir. İşlevin tanıdığı iki C kaynağı aynı address,undefined bayrağıyla geçici dizinde bir kere derlenir. Her IR yeniden işaretlenir, bağlanır ve çalıştırılır. Diğer clang çağrıları değişmeden geçer. CPU 16,17 üzerinde üçer koşuda 144 geçiş, sıfır hata, 52 atlama, dört bilinen izin ve iki sızıntı muafiyeti değişmedi. Birikimli sayaçların ve muafiyetlerin ayrımı korundu.

## Tekrarlama

Taban f88e6c9c5, görev commit'i 43ef798ec. Sıra `test/olcum/agirlik182.tsv` dördüncü sütununa göre azalan, eşitlikte dosya sırasıdır. Ağırlıkları değiştirmedim. Her kapı için bir önce ve bir sonra kaydı var. Çıktı ve hata akışını aynı günlükte tutmak gerekir. Örnek komutları depo kökünde çalıştırın.

```bash
export KEMGU_208_IS=1 SUREC_TUR_ISCISI=1
ad=calistir_bm_x86_surec
mkdir -p build/once build/sonra
SUREC_ORTAK_ACILIS=0 KEMGU_IMAJ_ONBELLEK=0 /home/msyrt/sinirli.sh taskset -c 10-13 python3 -B tools/kosucu/evre243.py "$ad" make -j1 -k "$ad" >"build/once/$ad.log" 2>&1
/home/msyrt/sinirli.sh taskset -c 10-13 python3 -B tools/kosucu/evre243.py "$ad" make -j1 -k "$ad" >"build/sonra/$ad.log" 2>&1
```

`calistir_masa139` ve `surum143_prova` için `make -j1 -k -f Makefile -f tests/drivers/Makefile.drivers` kullanılır. Tam 30 çift hazır olunca `python3 -B tools/kosucu/rapor243.py build/once build/sonra` TSV üretir. Uzun ARM deneyi için `/home/msyrt/sinirli.sh taskset -c 18 python3 -B tests/takim243/kiyas.py` yeterli. ESP için aynı komuta `--esp` ve içinde `esp/EFI/BOOT/BOOTX64.EFI` ile `k.elf` bulunan çalışma dizini eklenir. ARM nesne paylaşımı `KEMGU_ARM_NESNE_PAYLAS=0` ile kapatılır. ASan denetiminin kontrol koşusunda `BASH_ENV=/dev/null` kullanılır.

### Evre sınırları

Linux süreç ağacı yaklaşık 40 ms arayla örneklenir. Bir aralık bir kez sayılır. İmaj sütunu ilk konuğa kadar hazırlığı ve ayrıca görülen imaj araçlarını kapsar. Derlemeler de bu ilk hazırlığa girebilir. Açılış, gözlenebilen seri dosyanın ilk baytına kadardır. Konuk sayısı görülen QEMU süreçlerini, seri sayısı ilk baytı görülenleri belirtir. Kapanış son konuktan sonra kalan süredir. Ara kapanışlar, sonraki Python imaj işleri, görünmeyen seri uçlarının açılışı ve kâhin beklemeleri iş sütununa karışabilir. Bu nedenle evreler tahmindir. Konuksuz kapılarda ana yük iş sütunundadır. Süre toplamında her alan için yarım milisaniye yuvarlama payı var.


İlk ve ikinci taramalar aynı çalışma ağacında kademeli yapıldı. İlgili kapıların yeni ayarları ilk ölçümlerinin ardından açıldı. Temiz klonlar o anda kayıtlı yerel commit’i kullandı. İki istisnanın ilk ölçümü görev arşivinden alındı. İşlemciler x86 konuklarının ana sırası için 10–13, ARM ve diğer konuklar için 6–9, temiz kurulum için 14–15, konak işleri için 16–19 arasından seçildi. Ölçüm sırasında hedef başına tek make işçisi ve iki QEMU yuvası kullanıldı. Konuk yolu ve seri dosyası aynı olan kısa ömürlü yardımcılar ilk örnekleyicide sayılabiliyordu. Kabuk şemsiyesinde iki sorunlu ölçüm de tekrarlanınca dokuz konuk, aynı anda en çok bir konuk görüldü. ARM sürücü şemsiyesinde ilk sayım eski örnekleyiciden geldi. 95 ve 90 değerlerinin farkı bir açılış kazancı sayılmadı.

## 6. Kısa kapı

`make -j1 calistir_takim243` süre ölçümlerini yeniden koşturmadan evreleri, raporu, imaj bütünlüğünü, süreç sırasını, temizlik denetimlerini, ASan komutlarını ve ARM nesne anahtarını sınar. Kapanışa bir aralık ekleme, yardımcıları konuk sayma, başarısız tabanı eşleme, alan adını atma, tur atlama, çerçeve denetimini kaldırma, IR özetini çıkarma, sanitizer bayrağını ve yeniden kullanımı kaldırma bozmaları beklenen sınamayı düşürdü. Bozma kopyaları kaynak ağacına yazılmadı. Kapanışta 20 test 1,926 saniyede geçti. Uzun deneyler bu kapıya bağlı değil.

## Ek havuz

İlk ölçümde en uzun üç kapı için ikinci tur karşılaştırma tablosundaki koşudur. [Üçüncü tur dahil evreler](codex243_ek.tsv) ayrıca kaydedildi. Süreler saniye cinsindendir. Bu deneyler kısa kapıya bağlı değildir.

| Kapı | İlk | İkinci | Üçüncü |
|---|---:|---:|---:|
| `calistir_surucu_konak` | 619,499 hata | 534,457 hata | 485,314 hata |
| `calistir_x86_surucu_seri` | 524,089 hata | 412,697 hata | 420,530 hata |
| `kurulum_komutlari` | 517,849 geçti | 618,026 geçti | 510,047 geçti |

Üçüncü turda konak sürücüde aynı dört, seri sürücüde aynı beş alt hedef hata verdi. Temiz kurulumda ilk ve üçüncü süre arasında %1,51 fark var. %3 sınırının altında kaldığı için kazanç yazmadım. Her tam kurulumda ilk program, LSP, README’nin 79 komutu, kılavuzun 178 komutu ve S5 kapanışı doğrulandı. İki yönetici adımı ve gerçek USB adımı çalıştırılmadı.

Temiz kurulumda boş yerel klon şartını korudum. Ana çalışma dizininden önceden derlenmiş nesne aktarmadım. İlk QMP bekleme aşımını ayrı tuttum ve iki yuva için çakışan hazırlığı ayırarak tam ölçümü yeniden aldım. İlk Belge15 denemesi güncel olmayan harita önkoşulunda durdu. Önceki sürüm için 43ef798ec arşivini ayrı bir build dizininde, kendi 65 güncel türeviyle kullandım. Aynı arşivi x86 sürücü kabuğunun önceki ölçümünde de kullandım.

## Kalanlar ve ölçüm kusuru

Başarısız olan beş kapı konak sürücü, x86 seri sürücü, ARM sürücü, Masa139 ve x86 disk. Şemsiyeler `-k` ile bağımsız alt hedeflere devam etti. Masa139 doğrudan ve şemsiye içinde aynı sorunu gösterdi. ARM taşıma deneyi ilk turda komut tavanını aştı ve ikinci turda geçti. Aynı şemsiyede derleme hataları sürdü. C243-013 ölçüm aracında giderildi. Diğer kayıtlardaki öneriler uygulanmadı. Derleyici, çalışma zamanı ve başka dalgaların korunan dosyaları değişmedi.

- [C243-001 · Hız175 kova yolu](codex243_yamalar/C243-001.md)
- [C243-002 · Hız180 dizin sayaçları](codex243_yamalar/C243-002.md)
- [C243-003 · Tanı136 üç cümle](codex243_yamalar/C243-003.md)
- [C243-004 · Hız187 JSON blok sayısı](codex243_yamalar/C243-004.md)
- [C243-005 · Masa139 terminal olayının glif izi](codex243_yamalar/C243-005.md)
- [C243-006 · Güç kesme ön ölçümünün seri beklentisi](codex243_yamalar/C243-006.md)
- [C243-007 · Hız176 halka işlemi sayacının kaçırdığı dördüncü işlem](codex243_yamalar/C243-007.md)
- [C243-008 · Hız179 kare kâhininin eksik bağımlılıkları](codex243_yamalar/C243-008.md)
- [C243-009 · ARM tuş kuyruğunun doruk değeri](codex243_yamalar/C243-009.md)
- [C243-010 · Belge154 atölye dizini ve seçenek kapsamı](codex243_yamalar/C243-010.md)
- [C243-011 · Üç kâhinde aynı eksik glif yardımcısı](codex243_yamalar/C243-011.md)
- [C243-012 · Yazma229 taşıma komutu bütçesi](codex243_yamalar/C243-012.md)
- [C243-013 · HTTP yönlendirmesini ayrı konuk sayan ölçüm](codex243_yamalar/C243-013.md)
