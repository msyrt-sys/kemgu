# Dalga 23 · bulgular

## Bölüm 1

- İlk taramanın ikinci açılış süresi turunda dış `timeout` 154 sn'de
  rc=124 verdi. İç kâhinin günlüğü self-host medyanını
  host 955,9 ms, konuk 771,0 ms ve 6 başka QEMU olarak kaydetti.
  Mevcut 900 ms eşiğini aşan bu çekişmeli ölçüm, 1.200 sn'ye kadar
  sakin ortam beklemesine girdi. Dış zaman sınırı karar verilmeden
  koşumu kesti. Bu tur kapının kendi kırmızı kararı olarak sayılmaz.
- Üçüncü turda aynı sarmalayıcı yine 154 sn'de rc=124 verdi.
  Self-host örneği host 954,3 ms, konuk 778,7 ms ve 7 başka QEMU.
- Tekrarlanabilir tarama aracı `tests/drivers/dalga23_yuk.py`,
  her açılış örneğini 18 işçiyle başlatır. Mevcut kâhinin sakin
  ortam bekleme olayı gelirse işçileri durdurur. Kâhinin karar
  eşiği kaynakta 900 ms ve aynen uygulanır.
- Sarmalayıcı fikstürü üç başarılı çıkış ile üç olaylı rc=7 çıkışını
  doğru kaydetti. Toplam rc=1, olaylı koşumların tamamında
  `sakin_tekrar=1`. Bu yalnız sarmalayıcının çıkış kodu ve olay
  kaydını doğrular. Dört saniyelik bu deneme IPv4 parça taramasıyla
  çakıştığı için o kapının ölçümleri ayrık koşumda tekrar alınacak.
- Olayı yoksayma sabotajı geçici kaynak kopyasına uygulandı
  (`grep -Fc` sonucu 1). Sağlam sürümün fikstürü rc=0, sabotaj rc=1.
  İlk self-host satırında beklenen `sakin_tekrar=1` yerine
  `sakin_tekrar=0` geldi. İki fikstür koşumunda CPU yükü sıfırlandı
  ve üretilen derleme nesnesi bulunmuyor.

### İlk yük taraması

Yük altında 72 tur yapıldı. 70 kapı kararı başarılı, iki dış zaman
sınırı sonucu ayrı gösteriliyor. ARM günlüklerindeki 30 atlama satırı
üst bellek alt senaryosuna ait. KVM zaman ve SMP kapıları çalıştı.

| Kapı | Tur | Kırmızı | Dış sınır | Atlama satırı | Sn |
|---| ---: | ---: | ---: | ---: | ---: |
| `calistir_x86_usb_cikar_tak` | 3 | 0 | 0 | 0 | 50.0–65.3 |
| `calistir_bm_x86_smp_saglamlik` | 3 | 0 | 0 | 0 | 40.2–73.9 |
| `calistir_bm_x86_acilis_suresi` | 3 | 0 | 2 | 0 | 97.2–154.0 |
| `calistir_bm_x86_ag_l3` | 3 | 0 | 0 | 0 | 111.0–123.8 |
| `calistir_bm_x86_smp_tik` | 3 | 0 | 0 | 0 | 52.7–58.7 |
| `calistir_x86_usb_matris` | 3 | 0 | 0 | 0 | 74.7–75.9 |
| `calistir_bm_x86_smp_surec_boru` | 3 | 0 | 0 | 0 | 73.5–78.7 |
| `calistir_bm_x86_tcp_verim_self_olcekli` | 3 | 0 | 0 | 0 | 109.9–116.2 |
| `calistir_bm_x86_program15` | 3 | 0 | 0 | 0 | 62.1–69.5 |
| `calistir_bm_x86_usb_hub` | 3 | 0 | 0 | 0 | 76.2–80.0 |
| `calistir_x86_rtc_fat` | 3 | 0 | 0 | 0 | 30.8–34.2 |
| `calistir_x86_usb_cok_uc` | 3 | 0 | 0 | 0 | 32.4–39.3 |
| `calistir_bm_x86_smp_tlb` | 3 | 0 | 0 | 0 | 101.7–112.1 |
| `calistir_bm_x86_ntp` | 3 | 0 | 0 | 0 | 19.3–22.8 |
| `calistir_bm_x86_usb` | 3 | 0 | 0 | 0 | 12.1–13.9 |
| `calistir_arm_zaman_orani` | 3 | 0 | 0 | 15 | 23.6–29.1 |
| `calistir_bm_x86_guc` | 3 | 0 | 0 | 0 | 58.3–64.5 |
| `calistir_bm_x86_smp_ap` | 3 | 0 | 0 | 0 | 58.0–59.1 |
| `calistir_bm_x86_usb_ag` | 3 | 0 | 0 | 0 | 183.9–202.7 |
| `calistir_bm_x86_tcp_kayip` | 3 | 0 | 0 | 0 | 292.2–315.2 |
| `calistir_arm_smp_saglamlik` | 3 | 0 | 0 | 15 | 27.1–31.2 |
| `calistir_bm_x86_ag_parca` | 3 | 0 | 0 | 0 | 24.5–25.2 |
| `calistir_bm_x86_tcp_temel` | 3 | 0 | 0 | 0 | 66.3–68.5 |
| `calistir_bm_x86_nic_matris` | 3 | 0 | 0 | 0 | 162.7–163.4 |

### Ayrık tekrar

| Kapı | Önce kırmızı | Önce dış sınır | Sonra kırmızı | Sonra dış sınır |
|---|---:|---:|---:|---:|
| Açılış süresi | 0/3 | 2/3 | 0/3 | 0/3 |
| IPv4 parça | 0/3 | 0/3 | 0/3 | 0/3 |

Açılış turu, C ve self-host için ardışık iki kâhin koşumu içeriyor.
Ayrık ortamda altı ilk örneğin tamamı 900 ms altında kaldı.

| Derleyici | Tur | Host medyanı (ms) | Konuk medyanı (ms) |
|---|---:|---:|---:|
| `kemgu` | 1 | 610.3 | 549.1 |
| `kemgu` | 2 | 616.5 | 554.8 |
| `kemgu` | 3 | 597.6 | 534.7 |
| `codegen` | 1 | 776.1 | 669.5 |
| `codegen` | 2 | 844.7 | 704.4 |
| `codegen` | 3 | 774.1 | 677.4 |

IPv4 parça ayrık süreleri 24.42, 24.63, 24.43 sn.
Kontrollü SIGTERM denemesinde sarmalayıcı rc=130 döndürdü
ve çalışan yapay kapı süreci kapandı.

## Bölüm 2

### Taban
| Tur | Duvar (sn) | Ölçülen kapı | Kırmızı |
|---:|---:|---:|---:|
| 1 | 1256.2 | 240 | 0 |
| 2 | 1243.0 | 240 | 0 |
| 3 | 1242.3 | 240 | 0 |

### İlk hızlandırma
| Tur | Duvar (sn) | Ölçülen kapı | Kırmızı |
|---:|---:|---:|---:|
| 1 | 1043.4 | 240 | 0 |
| 2 | 1039.8 | 240 | 0 |
| 3 | 1045.8 | 240 | 0 |

### İkinci hızlandırma ölçümleri
| Tur | Duvar (sn) | Ölçülen kapı | Kırmızı |
|---:|---:|---:|---:|
| 1 | 967.4 | 240 | 0 |
| 2 | 970.8 | 240 | 0 |
| 3 | 970.1 | 240 | 0 |

| Kapı | Taban turları (sn) | Taban medyanı (sn) | İlk hızlandırma turları (sn) | İkinci hızlandırma turları (sn) |
|---|---:|---:|---:|---:|
| `calistir_bm_x86_tftp_teshis` | 373.8, 373.3, 372.7 | 373.3 | 184.4, 184.6, 184.5 | 184.8, 184.7, 184.6 |
| `calistir_bm_x86_ekran_fare` | 356.1, 355.9, 355.0 | 355.9 | 336.7, 329.8, 329.8 | 329.8, 329.8, 329.9 |
| `calistir_bm_x86_ps2_irq_self` | 345.9, 344.3, 345.8 | 345.8 | 339.6, 339.7, 339.7 | 181.0, 182.1, 182.0 |
| `calistir_bm_x86_dosyalar` | 317.5, 317.0, 317.4 | 317.4 | 297.6, 288.8, 288.2 | 288.0, 288.1, 288.6 |
| `calistir_bm_x86_cok_surec_cocuk` | 285.1, 283.8, 285.2 | 285.1 | 250.9, 252.6, 251.5 | 251.0, 251.9, 250.8 |
| `calistir_bm_x86_tcp_kayip` | 281.5, 276.6, 283.5 | 281.5 | 158.8, 156.1, 154.9 | 155.6, 153.0, 159.9 |
| `calistir_bm_x86_apic` | 265.6, 265.5, 265.9 | 265.6 | 267.5, 268.3, 267.4 | 272.8, 274.4, 273.5 |
| `calistir_bm_x86_v1_tam` | 264.4, 264.0, 262.2 | 264.0 | 237.9, 238.0, 236.5 | 237.4, 236.5, 237.5 |
| `calistir_bm_x86_ps2_irq_c` | 260.6, 262.0, 261.1 | 261.1 | 255.9, 256.1, 255.9 | 140.3, 140.5, 140.4 |
| `calistir_bm_x86_kabuk_tahliye` | 255.4, 253.8, 252.6 | 253.8 | 229.8, 230.3, 230.6 | 231.8, 229.8, 230.2 |
| `calistir_bm_x86_kaynak_editor` | 247.7, 242.7, 243.4 | 243.4 | 226.0, 218.3, 217.6 | 218.0, 216.7, 217.8 |
| `calistir_bm_x86_kaynak_cocuk` | 244.1, 242.3, 242.5 | 242.5 | 224.1, 216.9, 217.6 | 216.7, 216.0, 216.9 |
| `calistir_codegen_bootstrap` | 233.6, 233.2, 235.2 | 233.6 | 232.7, 235.5, 234.8 | 232.8, 235.4, 233.6 |
| `calistir_kem_os_pc_matris_gpt` | 230.4, 228.3, 229.9 | 229.9 | 187.5, 187.4, 188.7 | 186.5, 187.5, 186.7 |
| `calistir_kem_os_pc_matris_mbr` | 233.7, 228.2, 229.0 | 229.0 | 187.2, 187.3, 187.2 | 187.2, 187.6, 186.7 |

Dokuz tam koşumda aynı 240 kapı ölçüldü ve hepsi geçti. Taban medyanı 1243.0 sn, son medyan 970.1 sn. Duvar süresi 273.0 sn (%22.0) kısaldı. Son medyan 16 dk hedefinin 10.1 sn üstünde. Koşum sonlarında yeni geçici dizin kalmadı.

### Hızlandırma kanıtları

- FAT32, ESP, GPT ve MBR denemesinde dokuz imajın boyutu ve SHA-256
  özeti eşleşti. Ayrılan disk alanı 643,17 MiB'den 30,17 MiB'ye,
  tek hazırlık turu 1,337 sn'den 0,629 sn'ye indi. UEFI hazırlığı
  diskteki ESP'yi bir kez okuyup beş dosyayı aynı bölümden denetler.
- C ve self-host için önbelleksiz ELF ile isabet ELF'i bayt eşit.
  Üç eşzamanlı çağrı her derleyicide bir derleme ve iki isabet verdi.
  Sıcak isabetler 0,059 ve 0,061 sn, önbelleksiz derlemeler
  0,296 ve 0,345 sn. İçe aktarılan modül güncellenince iki
  derleyicide anahtar değişti ve ELF yeniden üretildi.
- Paralel tur fikstürü iki derleyici satırını yazdı. İkinci
  turun yapay rc=7 çıkışını üst koşum rc=7 olarak taşıdı.
  `-j10` 20 işlemciye sığdı, `-j20` seri turu seçti.
- Üç sabotajda yama sayısı 1 ve çıkış rc=1. ELF anahtarından modül
  özeti çıkarılınca değişmiş modülde eski ELF'e isabet edildi.
  İlk bloktan sonraki dolu imaj blokları atılınca FAT zinciri
  doğrulaması `AssertionError` verdi. İkinci derleyici çağrısı
  atlanınca self-host sonuç satırı bulunamadı. Sabotajlar geçici
  kopyalarda koştu, üretilen sabotaj ELF'leri silindi.

### İkinci hızlandırma

PS/2 donanım kâhinindeki iki olumlu açılış, her tur için ayrık QMP,
seri ve disk yolları kullanılarak eşzamanlı çalıştırıldı. İki açılış
69 sn yerine 47 sn sürdü. Seri ve eşzamanlı koşumların her birinde
dört negatif firmware örneği ile iki salt okunur disk denetimi geçti.
İkinci turu atlayan sabotaj `grep -Fc` 1, rc=1 ve
`AssertionError: (1, 2)` verdi.

PS/2 IRQ ve karma hedefleri C ve self-host toplamında 40/40 olumlu
açılış ve 8/8 negatif firmware kontrolü kaydetti. HTTP, ARP,
NIC matrisi, TCP temel ve iki konuk QEMU hedefleri aynı doğrulamada
yeşil. Kapı kayıt, yüzey ve paylaşım denetimleri geçti. U045 sıfır.

## Bölüm 3

Tam takım bütçeleri, üç taban kaydının en yüksek süresinin 1,5 katı
ve 60 saniye alt sınırından çıkarıldı.

| Kapı | Taban en uzun (sn) | Bütçe (sn) |
|---|---:|---:|
| `calistir_alan_uyari` | 0,023 | 60 |
| `calistir_gorev_rho` | 7,284 | 60 |
| `calistir_kapi_kayit` | 0,092 | 60 |
| `calistir_kapi_yuzey` | 0,609 | 60 |
| `calistir_lean_tam` | 6,971 | 60 |
| `calistir_smp_mcs_test_arm` | 0,222 | 60 |

Takım dışındaki 29 bütçesiz tarif de ölçüldü. 28 başarılı tarifin
süreleri `build/dalga23/dis-butce-olcum.tsv` altında, bütçeleri
`test/kapi_butce.tsv` içinde. Lean ispat ve aksiyom kapıları
`build/` altındaki bir kaynak kopyasında geçti.
`calistir_uart_echo_bare_metal` ortak ve bağımsız koşumlarda rc=2.
Hedef, `boot/start_aarch64.S` girişini eski UART çalışma zamanı
listesiyle bağlarken `kdl_irq_isle`, `kem_heap_kur` ve beş başka
sembolü çözemiyor. Başarılı tamamlanma süresi ölçülebildiğinde
bu opt-in tarife bütçe verilebilir.

Yapay tarif `test/zaman_kabuk.sh` üzerinden koştu. Sağlam 0,10 sn
bekleme sıkı raporda rc=0. Bekleme 1,25 sn'ye çıkarılınca ölçüm
1,254 sn, Make rc=0 ve sıkı rapor rc=3. Çıktı
`calistir_dalga23_butce_ornegi ⚠ BÜTÇE (1.254 sn > 1 sn)`.
Son üç tam takım ölçümünde sıkı rapor rc=0 ve bütçesiz kapı sıfır.

## Bölüm 4

Gerçek OVMF/QEMU tabanı C ve self-host ile aynı sonucu verdi.
Var olmayan girdi `HATA yonlendirme -2`, salt okunur ESP
`HATA yonlendirme -30`. `kedi < iz.txt | bul | say` koşumunda
`bul` kullanım satırını yazdı ve 2 döndürdü. `say` başarıyla
tamamlanınca taban kabuğunun `sonuc` komutu 0 gösterdi.

Yeni kâhin aynı boru çıktısına ek olarak `HATA boru asamasi cikis 2`
ve `sonuc` çıktısında 2 bekliyor. Sağlıklı borudan sonra 0,
normal ve eklemeli yazmada dosya baytları, başarısız ESP yazmasında
bölümün SHA-256 özeti doğrulandı. Son aşamanın önceki kodu örttüğü
sabotajda `grep -Fc` 1, derleme rc=0, kâhin rc=1 verdi.

## Bölüm 5

VARSAYIM olarak `-e` ilk hatada durma seçeneği, varsayılan
kip ise hata satırını gösterip devam etme olarak seçildi.
Ortam adları ASCII harf veya alt çizgiyle başlar. Kabuk 64
değişken, 64 KiB betik ve sekiz iç içe betik çağrısı kabul eder.

C ve self-host ile yorum, CRLF, sonlandırılmamış son satır,
başarısız kullanıcı ELF'i, iç içe betik sınırı ve `/ev/.kabukrc`
yeniden açılışı ölçüldü. FAT32 kâhini `durum.txt` ve
`/.kabukrc` dosyalarının beklenen baytlarını doğruladı.

| Sabotaj | QEMU'da görülen fark | Sonuç |
|---|---|---|
| Ortam aramasını devre dışı bırak | `echo $AD` boş çıktı verdi | rc=1 |
| Çıkış kodunu sıfırla | Hatalı komuttan sonra `echo $?` 1 yerine 0 dedi | rc=1 |
| `-e` hatasını yoksay | Betik duracağı yerden sonraki satırları da yazdı | rc=1 |
| Açılış profilini atla | Yeniden açılışta `echo $YUK` boş çıktı verdi | rc=1 |

İlk üç kaynak kopyasındaki satır sonu sabotaj işareti ayrıştırmayı
bozdu. İşaret ayrı satıra taşınınca dört sabotaj da derlendi.
`grep -Fc` her kaynakta 1 verdi. Kırmızı kararlar düzeltilen dört
QEMU koşumundan, sabotaj nesneleri ve ELF'leri silindi.

İlk ara takımda `calistir_bm_x86_belge15` yeni `ayarla` ve `ortam`
komutları ile `calistir` açıklamasını mimari belgesindeki yardım
tablosuyla eşleştiremedi. Tablo güncellendi. Altı kaynak örneği
ve 51 komut C ve self-host QEMU turlarında geçti.

## Bölüm 6

İlk metin zincirinde çıktıdaki her boşluk ve satır sonu ayrı
sistem çağrısıydı. FAT32 çıktı dosyasına her çağrı ayrı yazma
işlemi yaptırdı. `wc` tek başına C turunda 9.509.680, self-host
turunda 10.952.528 bayt çekirdek heap büyümesi üretti. Aynı
oturum `uniq` aşamasına geldiğinde C yazma hatası, self-host
tahsis paniği verdi. Kullanıcı çıktısı 4 KiB tamponla birleştirildi.
Tamponlu `wc` ölçümü C turunda 787.008, self-host turunda
1.377.264 bayta düştü. İki oturum en çok sırasıyla 8.468.640 ve
10.296.784 bayt heap kullandı, `fsck.fat` temiz çıktı.

Kâhin GNU `wc` ve `grep -E` için `C.UTF-8`, sıralama ve
diğer satır araçları için `C` kullanır. GNU `wc` aynı dosyada
`C` ile altı, `C.UTF-8` ile sekiz kelime saydı. Girdi Türkçe
UTF-8, boş satır, sekme ve satır sonu olmayan son satır içerir.
Uzun grep girdisi 1.200 satırla okuma ve yazma tamponu sınırını
aşar. `diff` aynı dosyayı, silmeyi ve değiştirmeyi dener.

Desteklenen alt küme tek girdi dosyası ya da standart girdi,
`wc -l/-w/-c` için ASCII boşluklar ve `head/tail -n` için
sıfır veya pozitif sayıdır. `sort` bayt sırası kullanır, `uniq`
yalnız bitişik tekrarları atar. Satır araçlarında 64 KiB satır
sınırı vardır. `tail` ve `sort` 16.384 satır ve 2 MiB tampon,
`diff` girdi başına 512 satır ve 2 MiB ile sınırlıdır. Birden
çok eşdeğer LCS varsa `diff` silmeye öncelik verir.

| Sabotaj | QEMU'da görülen fark | Sonuç |
|---|---|---|
| `wc` satırı iki kez say | Altı satır yerine 12 | rc=1 |
| `head` bir satır erken dur | İkinci satır eksik | rc=1 |
| `tail` halka başını sıfırla | Son iki satırın sırası bozuk | rc=1 |
| `sort` sıralamayı atla | Özgün sıra korundu | rc=1 |
| `uniq` tekrar denetimini atla | İkinci bitişik `ağaç` kaldı | rc=1 |
| `grep` NFA sonucunu ters çevir | Eşleşmesiz desen kodu 1 yerine 0 | rc=1 |
| `diff` içeriği atlayıp uzunluğu karşılaştır | `çığ` → `ağaç` değişimi kayboldu | rc=1 |

Yedi kaynakta da sabotaj işareti tek, ELF derlemesi rc=0.
Kırmızı QEMU turlarından sonra sabote edilen ELF dosyaları silindi.

## Bölüm 7

`find` tek bağlama noktasında yürür. `*` sıfır ya da daha çok
karakteri, `?` tek UTF-8 karakteri eşler. Ağaç planı 32 seviye
ve 1.024 kayıtla sınırlı, yinelenen dizin kümesini reddeder.
`cp -r` var olan bir dizinin içine kaynak adıyla kopyalar.
Yeni dizin ağacına yazma yarıda kalırsa bu koşumda oluşturulan
girdileri ters sırada geri alır. Önceden var olan hedef dizin
ağaçlarını birleştirmez. Dosya başına 64 KiB, mevcut kopyalama
işlevinin sınırıdır.

`rm -r` yalnız doğrulanmış açılış veri bölümü veya `/ram` üzerinde
çalışır. Bağlama kökünü, geçerli dizini ya da atasını ve ESP'yi
reddeder. Yazılabilir olarak açık yabancı NVMe ayrı sınandı.
ESP, NVMe ve SATA bölüm/aygıt SHA-256 özetleri eşleşti.

`df` toplam, dolu, boş küme ve küme bayt boyunu verir. Linux
tarafındaki bağımsız FAT okuyucusu, kullanılabilir FAT girdilerini
doğrudan saydı ve `du` sonucunu dosya/dizin zinciri boylarıyla
karşılaştırdı. `/ram` 8 sayfada 0 → 2 → 0 dolu sayfa gösterdi.
33.001 baytlık dosya kopyası alan sınırında durdu, önceden
kopyalanan küçük dosya ve geçici hedef dizin geri alındı.

| Sabotaj | QEMU'da görülen fark | Sonuç |
|---|---|---|
| `find` desenini yok say | Dizin ve `.bin` dosyaları da listelendi | rc=1 |
| `cp -r` yalnız hedef dizini oluştur | FAT kopyasında `alt` girdisi yoktu | rc=1 |
| `rm -r` yabancı aygıt sınırını atla | NVMe isteği izin hatası yerine FAT zincir hatasına ulaştı | rc=1 |
| `rm -r` kök denetimini atla | `/ram` ağacının çocukları silindi, kökte `bulunamadi` geldi | rc=1 |
| `df` dolu sayısını bir artır | 605 yerine 606 dolu küme | rc=1 |
| `du` toplamını sıfırla | Kopyanın ayrılmış boyu sıfır yazıldı | rc=1 |

Altı kaynakta sabotaj işareti tek, derleme rc=0. Her QEMU
koşumunun ardından sabote edilen nesneler ve ELF silindi.

## Bölüm 8

İleri/geri arama, satıra gitme ve geri alma zaten editörde vardı.
Kaydetmeden çıkış onayı Esc'yi yoksayıyor ve bir imleç hareketi
sonrasında uyarıyı ekranda bırakıyordu. İki iptal yolu da
artık uyarıyı kaldırıyor. İki ardışık Ctrl+Q kaydedilmemiş
değişikliği atarak çıkıyor.

QMP klavyesi iki `Ağaç` eşleşmesi arasında yönleri ayrı sınadı.
Bulunamayan desen ve geçersiz satırda imleç aynı kaldı. Tek
Ctrl+Z yalnız son değişikliği geri aldı, boş geçmiş bildirildi.
Ekran kâhini piksel ve imleci karşılaştırdı. Konakta `fsck.fat`
temizdi ve son kaydedilmiş `ab\nx\nx` içeriği değişmedi.

| Sabotaj | Piksel kâhinindeki fark | Sonuç |
|---|---|---|
| İleri aramayı geri yürüt | İmleç yanlış eşleşmede, 41 piksel | rc=1 |
| Geri aramayı ileri yürüt | İmleç yanlış eşleşmede, 41 piksel | rc=1 |
| Girilen satır yerine ikinciye git | İmleç hedefi yanlış, 55 piksel | rc=1 |
| Ctrl+Z iki adım geri alsın | İlk karakter de silindi, 334 piksel | rc=1 |
| İlk Ctrl+Q doğrudan çıksın | Editör onaydan önce kapandı, 12.616 piksel | rc=1 |
| Esc onayı iptal etmesin | Uyarı kaldı, 4.352 piksel | rc=1 |
| İmleç hareketi uyarıyı temizlemesin | Uyarı kaldı, 4.352 piksel | rc=1 |

Yedi sabotajda işaret sayısı bir, ELF derlemesi rc=0.
QEMU karşılaştırmasından sonra sabote edilen ELF'ler silindi.

## Bölüm 9

Kabuk doğrudan kullanıcı programı çağrısının sonundaki `&` ile
iş başlatır. Aynı ek `baslat` ve ELF çalıştıran `calistir` için
geçerlidir. `isler` numarayı, PID'yi ve durumu gösterir.
`sonlandir %N` iş numarasını, `sonlandir PID` süreç numarasını
kullanır. `onplan %N` klavyeyi canlı işe verir ve `bekle` gibi
çıkış durumunu toplar. Tamamlanan işler toplanana kadar sekiz
süreç yuvasından birinde görünür.

Yerel QEMU slirp UDP kapısı, konuk programına komut satırının
pikselleri doğrulandıktan sonra işaret verdi. Arka plan çıktısı
ayrı satırda çizildi ve yazılmış komut ile imleç korundu. Canlı
ön plan işi, QMP ile verilen `k` tuşunu aldı. Ön plan PID'si
işaret gönderilmeden önce konuk belleğinden doğrulandı. Biten
iş kodu 7, sonlandırılan iş kodu 143 verdi. Toplanan iş numarası
ikinci kez kullanılamadı.

| Sabotaj | QEMU'da görülen fark | Sonuç |
|---|---|---|
| Doğrudan `&` ayrımını atla | `isden&` dosya adı sanıldı | rc=1 |
| İş numarasını sıfırla | Canlı süreç iş listesinde görünmedi | rc=1 |
| Ön plan PID'sini atama | İş klavye sahipliğini alamadı | rc=1 |
| `sonlandir` için `%N` çözümünü atla | Geçerli iş, PID hatası verdi | rc=1 |
| Arka plan çizimini atla | Yazılı komutun ekranı arka plan satırını göstermedi | rc=1 |
| Son yarım satırı kapatma | Arka plan çıktısının satır sonu gelmedi | rc=1 |

Altı sabotajda işaret sayısı bir ve çekirdek derleme rc=0.
Sabote edilen çekirdek nesneleri ve ELF'ler koşumlardan sonra silindi.

İlk kâhin programı eski klavye syscall'ının dört alanını geniş
olay kaydı düzeniyle okudu. Program basma ve Unicode alanlarını
32 baytlık ABI'ye göre okuyunca C ile tek ve dört vCPU turları
geçti. Boru kapısı altı senaryoyla 118,79 sn ölçüldü. Mevcut
1,5 kat hesabıyla bütçesi 107'den 179 sn'ye güncellendi.

## Bölüm 10

Taban QEMU'da `abcdef_çalışma.txt` için `ABCDEF~2.TXT` kısa
adı yazıldı. Sonraki `yaz /ev/LFN/ABCDEF~2.TXT zarar` başarılı
oldu. Ham dizin okuyucusu iki ayrı dosya ve yeni kayıtta
`zarar` baytlarını buldu. Bellek içi ve sektör yazıcısı yeni
kayıttan önce görünen 8.3 biçimli uzun adları ve ham kısa adları
birlikte hesaba katıyor. Var olan kısa ada çarpan oluşturma
reddediliyor. `abcdef~4.txt` örneğinde kuyruk `~3`'ten `~5`'e
geçiyor. Türkçe örneklerin ham kısa adları `_AL__M~1.TXT`,
`_AL__M~2.TXT` ve `_AL__M~3.TXT` olarak okundu.

C ve self-host QEMU turları altı uzun ad ile bir 8.3 adı yazdı
ve yeniden açılışta içerikleri okudu. FAT zinciri ikinci kümeye
uzandı. Python kâhini UTF-16LE dizisini, sıra ve sağlama
baytlarını, kısa adları ve FSInfo sayaçlarını doğruladı. Kurulu
`fsck.fat -nl` 20 dosya ve 542 dolu küme ile temiz çıktı,
Türkçe adları ve kısa adları birlikte listeledi. Yerel ortamda
`mdir` ve önbelleğe alınmış mtools paketi yoktu. Kapı `mdir`
bulunursa onun listesini de doğruluyor. ESP ve yabancı NVMe/SATA
SHA-256 özetleri aynı kaldı.

Bellek içi yazıcının bağımsız testi `~1`, `~2`, `~4` alanlarını
ve reddedilen yazmadan sonra imaj CRC'sinin eşitliğini doğruladı.

| Sabotaj | QEMU'da görülen fark | Sonuç |
|---|---|---|
| Gelen adın kısa ad denetimini atla | `ABCDEF~2.TXT` yeniden yazılabildi | rc=1 |
| Görünen 8.3 biçimli adı ayırma | `ABCDEF~5.TXT` kısa girdisi bulunamadı | rc=1 |
| ASCII dışı UTF-16 birimlerini değiştir | Bağımsız okuyucu `çalışma_günlüğü.txt` adını bulamadı | rc=1 |

Her kaynakta işaret bir, çekirdek derlemesi rc=0. Kaynaklar
geri alındı ve sabote edilen nesneler ile ELF'ler silindi.

Ara takımın ilk koşumunda iki `kabuk14` kapısı dosya araçları
ile iş denetiminin yeni yardım satırlarını beklemiyordu. Kâhin
6 yeni komutun tamamını sıra ve satır sonlarıyla karşılaştıracak
biçimde güncellendi. İki tek vCPU kapısı ve dört vCPU kapısı,
C ve self-host ile 22/22 QEMU turunda geçti.

## Bölüm 11

`indir` soketi açarken 10.000 ms okuma zaman aşımını kuruyor.
Bu ayar reddedilirse bağlantıyı kapatıp hatayı döndürüyor.
Yerel HTTP/1.1 kâhini 301, 302 ve 307 yanıtlarını, göreli
konumu, tam beş yönlendirmeli başarıyı ve altıncı yönlendirme
yanıtının reddini ölçtü.

Bağımsız `python3 -m http.server` 1.049.289 baytlık sabit
uzunluklu dosyayı verdi. Konuk FAT32 SHA-256 özeti
`f8b123cf0718e1d6c6ab38605ce19223560306f4f7ea94f122a923f8f407bfb3`.
Bağımsız parçalı sunucu 8.388.608 bayt, parça uzantısı ve son
alanı gönderdi. Disk ile PCAP'ten yeniden kurulan gövde özeti
`1c9f2482f5b03efac6b414668dd3263702fa646d8cf9522d6c0b79a9a3f4c82f`.
Linux `fsck.fat` temiz, boş çerçeve sayıları korunmuş.

Başlığı göndermeyen ve gövdeyi yarım bırakan sunucu bağlantıyı
açık tuttu. C ve self-host `-110` verdi. Komut girişi dâhil
başlık denemeleri 1.155 ve 1.166, gövde denemeleri 1.142 ve
1.149 konuk tiki sürdü. Zaman aşımıyla yarım kalan gövde,
önceden indirilen dosyayı değiştirmedi.

| Sabotaj | QEMU'da görülen fark | Sonuç |
|---|---|---|
| `Content-Length` değerini bir azalt | Küçük dosya 1.807 yerine 1.806 bayt | rc=1 |
| HTTP parçasını bir bayt eksik oku | Parça çerçevesi `-74` verdi | rc=1 |
| Yönlendirme sınırını dörde indir | `/yon5` isteği eksik kaldı | rc=1 |
| Okuma zaman aşımını 1 sn yap | Sağlıklı aktarım `-110` verdi | rc=1 |
| Okuma zaman aşımını 40 sn yap | Başlık beklemesi 35 sn kâhin sınırında tamamlanmadı | rc=1 |

Beş sabotajın işaret sayısı bir ve derlemesi rc=0. Sabote
edilen kullanıcı ELF'leri ve üretilen nesne dosyaları silindi.

## Bölüm 12

`sunucu http /ev` varsayılan 8080 portunu kullanıyor. Açık
port belirten eski çağrı da aynı sunucuya giriyor. Konakta
yalnız `127.0.0.1` QEMU hostfwd üzerinden `curl` ile istek yapıldı.
Var olmayan dizin sunucu açılırken hata verdi. Mevcut dizinin
listesi, eksik dosyada 404 ve iki bozuk yolda 403 doğrulandı.

İlk QEMU turunda `/notlar/g%C3%BCnl%C3%BCk.txt` 403 döndü.
Yüzde çözücü yüzde kodunu Unicode karakteri olarak değil önce
bayt olarak topluyor. UTF-8 çözümünün özgün baytlarla geri
dönüşü doğrulanıyor. Yüzde kodlu ayırıcılar, ikinci yüzde
çözümü, denetim baytları ve geçersiz UTF-8 reddediliyor.
Konuk `günlük.txt` içeriğini ve 8.388.608 baytlık dosyayı
`curl` ile iki derleyicide de sundu. Büyük dosyanın SHA-256
özeti `1c9f2482f5b03efac6b414668dd3263702fa646d8cf9522d6c0b79a9a3f4c82f`.
Sekiz eşzamanlı eski istemci, keep-alive ve Ctrl+C de geçti.

| Sabotaj | QEMU'da görülen fark | Sonuç |
|---|---|---|
| Varsayılan portu 8081 yap | 8080 dinleme bildirimi gelmedi | rc=1 |
| `/ev` dizin yanıtını değiştir | `/` 200 yerine 403 | rc=1 |
| Olmayan dosyayı başarılı say | `/yok.txt` 404 yerine 200 | rc=1 |
| UTF-8 baytlarını reddet | Yüzde kodlu Türkçe dosya 403 | rc=1 |
| Büyük dosyanın gövdesini değiştir | Boy aynı, SHA-256 farklı | rc=1 |

Beş kaynakta işaret sayısı bir ve ELF derleme rc=0. QEMU
karşılaştırmalarından sonra sabote edilen kullanıcı ELF'leri silindi.

## Bölüm 13 · TCP aktarım profili

QEMU 8.2.2, x86 TCG, yerel Ethernet eşi, 64 MiB, pencere
ölçeği 2. Kâhin her segmentin sıra numarasını, içeriğini ve ilan
edilen pencereye sığmasını ölçüyor. Tam akış ile bağımsız PCAP
yeniden birleştirmesinin SHA-256 özeti
`9de7fd40017b1af57ae88b1b75ce0efe74b9b464b7a71009ae1b0dfccdb1b814`.
QEMU CPU süresi `/proc` kullanıcı + sistem süresi, konuk süreleri
kalibre edilmiş TSC farkı. Python eşinin CPU süresi ayrıca ölçüldü.

| Derleyici, NIC | Önce duvar (sn), 2 ölçüm | Sonra duvar (sn) | Önce → sonra QEMU CPU (sn) | Önce → sonra RX / TCP konuk süresi (sn) |
|---|---:|---:|---:|---:|
| C, e1000 | 55,890 / 56,880 | 14,470 | 23,09 → 6,87 | 1,905 / 19,478 → 1,071 / 5,563 |
| self, e1000 | 58,050 / 57,950 | 14,494 | 37,81 → 7,73 | 1,531 / 34,335 → 1,398 / 6,086 |
| self, virtio-net | 58,728 / 58,745 | 15,057 | 36,56 → 8,13 | 1,303 / 31,857 → 1,397 / 6,186 |

PCAP'te 5 ms ve üzeri boşluklar arasındaki medyan çıkış grubu
8 segmentten e1000'de 31, virtio-net'te 32 segmente çıktı.
Sekiz yuvalı ilk toplama denemesi e1000 TX bildirimini
46.364'ten 7.019'a düşürdü, ancak aktarım 66,993 saniyeye çıktı.
Halkalara 32 yuva verildi. Intel alım kuyruğu işlenen grubun
sonunda bir kez iade ediliyor. Virtio alım ve gönderim halkaları
32'ye kadar aygıtın sunduğu boyu kullanıyor. Alım ağı ayrıştırıcısı
DNS, UDP ve TCP için DMA tamponundan çalışıyor, tanılama için
yalnız son ham çerçeveyi saklıyor. Gönderim L3 hücrelerini doğrudan
son DMA yuvasına sıkıştırıyor. TCP gönderim halkasının saran
kopyası en çok iki bitişik aralığa ayrıldı. Sağlama toplamı ve
kopya, aralık ve dört baytlı hücre kontrolünü bir kez yapıyor.
USB ECM kendi sıkışık tamponunu koruyor.

Ölçekli son aktarım e1000'de 4,42 MiB/s, virtio-net'te
4,25 MiB/s. e1000 C TX/RX bildirimleri 46.364/46.363'ten
1.548/1.501'e, virtio-net self 46.365/5.871'den
2.955/1.509'a düştü. Eş CPU süresi 4,66–4,93 sn'den
1,37–1,74 sn'ye indi. Ölçülen temiz akışlarda dört yeniden
iletimden sıfıra inildi. Ölçeksiz kipte de SYN seçeneğinin yokluğu,
ilan edilen pencereye uyum, SHA-256 ve bellek eşitliği ölçüldü.
Bu düşük gecikmeli yerel eşte ölçeksiz son ölçümler 11,07–12,81
MiB/s. Ağ gecikmesi arttığında iki kipin hız sıralaması bu
ölçümden çıkarılamaz.

| Sabotaj | Gözlenen fark | Sonuç |
|---|---|---|
| Her e1000 TX tanımlayıcısında bildirim | 46.383 çerçeve, 46.383 bildirim. Toplu TX iddiası | rc=1 |
| Her e1000 RX tanımlayıcısında ek bildirim | 46.353 çerçeve, 47.825 bildirim. Toplu RX iddiası | rc=1 |
| DMA'ya yazılan yük baytını değiştir | Bağımsız PCAP okuyucusu taşıma sağlamasını reddetti | rc=1 |
| Her virtio TX tanımlayıcısında bildirim | 46.351 çerçeve, 46.351 bildirim. Toplu TX iddiası | rc=1 |
| Tam ACK alındığında eski hızlı yeniden iletim isteğini temizleme | Aynı alım grubunun son ACK'sinden sonra yeniden iletim sayacı arttı | rc=1 |
| HTTP PCAP örtüşmesinde bir bayt değiştir ve taşıma sağlamasını yeniden yaz | 7.579.076 sıra ofsetinde 588 baytlık örtüşme reddedildi | rc=1 |

İlk geniş regresyonda C kayıp akışı 2.796.995 baytta durdu.
PCAP son yeniden iletim aralıklarının 8 ve 16 sn'ye çıktığını
gösterdi. Kapının tek başına üç tekrarı 147,07 / 136,94 / 157,28
sn sürdü ve iki derleyici üçünde de geçti. Artık yeniden
iletim yalnız çakışan RTT örneğini geçersiz kılıyor. Tam ACK
aynı RX grubunda daha önce kuyruklanan hızlı yeniden iletim
isteğini temizliyor. QMP üç kopya ACK ve bir tam ACK'yi aynı
grupta gönderdi. Eski istek temizlenmediğinde aynı tel dizisi
yeniden iletim sayacını artırdı. Düzeltilen iki yönlü 4 MiB kayıp
kapısı C/self 111,58 / 121,81 sn ve her birinde 131 konuk/PCAP
yeniden iletimiyle geçti.

HTTP regresyonunda C'nin hedef FAT32 dosyaları ve SHA-256
doğrulandı. Eski PCAP kâhini aynı sırada gelen 588 ve 1.440
baytlık segmentlerin bütün uzunluklarının eşit olmasını
bekliyordu. Gerçek kayıtta ortak 588 bayt birebir aynıydı.
Akış birleştiricisi her ortak baytı doğruluyor ve en uzun
geçerli aralığı koruyor. Özgün kaydın iki HTTP yanıtı bu
kâhinle geçti. Çelişen örtüşme sabotajı reddedildi.

ARM için ek denemede eski `calistir_dns_test_arm` hedefi
yanlışlıkla varsayılan SLIRP DNS yönlendirmesiyle bir kez çalıştı.
Bu koşum kanıt olarak kullanılmadı. Aynı ARM imajı sadece
`127.0.0.1` üzerindeki bağımsız DNS eşinden alınan yanıtla KVM'de
`DNS REPLY OK` verdi. TCP ARM hedefi kapalı yerel SLIRP portuna
bağlanan mevcut testle geçti.

## Bölüm 14 · DNS ve IPv4 sınırları

Yerel Ethernet eşi DHCP ile iki DNS sunucusu yayımladı. Büyük
harf ve son noktayla sorulan ad kanonik önbellekten yanıtlandı.
Kâhin konuk saatindeki dört saniyelik TTL bitişini bekledi.
Sıfır TTL'li yanıt iki ayrı tel sorgusu üretti. Yedi bozuk yanıt
birincilde reddedildi ve yedek sunucu doğru adresi verdi.
Sessiz senaryoda PCAP birincile bir ve yedeğe iki sorgu gösterdi.
C ve self-host zaman aşımı duvar süreleri 2,459 ve 2,635 sn.

IPv4 yeniden birleştirme üst sınırı 12.288 bayt. Bunun
12.280 baytlık UDP yükü dokuz parçayla iki kez geri döndü.
Bir bayt fazlası ve sekize bölünmeyen son olmayan parça reddedildi.
Dört yuva dolduğunda beşinci ayrı akış reddedildi. Üç saniyede
yuvalar boşaldı ve yeni geçerli aktarım aynı SHA-256'yı verdi.
Her iki derleyicide 128 bozuk çerçevenin tamamı özgün baytlarıyla
PCAP'te görüldü. Tohum 23014. Konuk yanıtı, heap artışı ve boş
fiziksel çerçeve kaybı oluşmadı.

İlk QEMU korpusunda IPv4 ayrılmış bayrağı set edilmiş 16
parçasız UDP datagramı yankılandı. Bu bayrak yalnız parça
yolunda denetleniyordu. Reddetme ortak IPv4 başlık doğrulamasına
taşındı. İki geçerli sınır aktarımının gövde SHA-256 özeti
`e728be17cce8cb6f2061fa4fa3d7fd2f36a02a7bb596300a59872150643f0ee2`.

| Sabotaj | QEMU çıktısı | Sonuç |
|---|---|---|
| IPv4 ayrılmış bayrak denetimini sök | Bozuk datagram yanıtlandı, tel kimliği 3 | rc=1 |
| DNS işlem kimliği denetimini sök | Bozuk yanıttaki 198.51.100.253 kabul edildi | rc=1 |
| DNS önbellek isabetini kapat | TTL dolmadan yeni yanıt, 198.51.100.19 | rc=1 |
| DNS'yi tek denemeyle sınırla | Geçerli yedekten önce zaman aşımı | rc=1 |
| Yalnız üç parça yuvasını dolaş | Dört etkin yuva iddiası başarısız | rc=1 |
| Üst sınırı 12.280 bayta indir | Geçerli 12.288 baytlık yankı gelmedi | rc=1 |

## Bölüm 15 · FAT32 güç kesintisi

QEMU blok yazma sayacı, 32 KiB'lık uzun adlı dosyanın iki sektöre
yayılan 18 baytlık yazımı sırasında ölçüldü. 23015 tohumu veri,
günlük hazırlığı ve meta veri yayımı aralıklarından 20 kesim
seçti. Her kesimde QEMU `SIGKILL` ile sonlandı. Aynı GPT imajı
yeniden açıldı. Konuk salt okunur ESP'ye dokunmadan kardeş
dosyayı okuyabildi. Konakta `fsck.fat -n`, bağımsız FAT okuyucusu,
FSInfo ve ESP SHA-256 karşılaştırmaları geçti.

Günlük, FAT32'nin 8–31 arası ayrılmış sektörleri boş ve
birincil/yedek FSInfo yerleşimi uyumlu olduğunda etkinleşir.
Veri, yeniden yürütülecek meta veri görüntüleri ve sağlama
değerli etkin başlık sırayla kalıcılaştırılır. Açılışta tüm
kayıtlar doğrulandıktan sonra aynı sektörler yazılır. Akış
yazımı ve günlüğe sığmayan planlarda kesik yazma kaydı korunur.
Kirli ve günlüğün kapsamadığı bir bölüm salt okunur kalır.

**VARSAYIM** Kesinti QEMU sürecine uygulanır. Konak disk
önbelleği ve sektör yazımının atomikliği bu deneyin dışında
kalır.

İlk ara takım 17 dk 48 sn sürdü. Ölçülen 240 kapıdan altısı
kırmızıydı. Güç kesintisi dahil disk kapısı 130,19 sn'de geçti.

- Kalıcı `/ev` kâhini, kapanıştan sonra dışarıdan kirli işaretlenen
  imajın salt okunur kalması gerektiğini gösterdi. Açık KEMGU yazımı
  artık temiz günlükten ayrı bir durumla kaydediliyor. `sync`, BPB
  kirli bitlerini kalıcı olarak sildikten sonra günlüğü temiz işaretliyor.
- Bellek tahliyesi, SMP bellek ve `bilgi` kâhinleri Bölüm 13'ün
  e1000 DMA sayfalarını saymıyordu. QMP, 32 RX ve 32 TX girdisinde
  iki tampon aralığını DMA tabanına göre 45.056–110.592 ve
  110.592–176.128 olarak gösterdi. 43 sayfa için mevcut toplam
  korunuyor. `bilgi` kâhini ayırmayı firmware haritasına ve
  diğer ayırmaların adreslerine karşı da denetliyor.
- Ağ araçları kapısında konuk FIN'i gönderdi ve 1.048.576 baytın
  tamamı sunucuya ulaştı. Karşı yönde PCAP 1.000.576 baytta durdu.
  Son ACK, 704 bayt pencere ilan etti. Alıcı uygulama küçük pozitif
  pencereyi açtığında sıra ilerlemeden de güncel pencereyi bildiriyor.

| Sabotaj | Ölçüm | Sonuç |
|---|---|---|
| Etkin günlüğü yeniden yürütme | İlk sürümde 77. blok yazısında 21 sahipsiz küme. Son sürümde 80. blok yazısında iki FAT kopyası farklı ve 64 sahipsiz küme | rc=1 |
| Kayıt veri sağlamasını atla | Bozuk sektör kabul edildi. Birim çıkışı 3 | rc=1 |
| Hedef sektör sınırını atla | Günlük sektörü hedef olarak kabul edildi. Birim çıkışı 4 | rc=1 |
| Başlık sağlamasını atla | Değiştirilmiş başlık kabul edildi. Birim çıkışı 4 | rc=1 |
| Küçük pozitif pencerenin yeniden ilanını atla | İkinci okumadan sonra ACK üretilmedi. Birim çıkışı 12 | rc=1 |
| Temiz günlüğün yabancı kirli biti denetimini atla | Üçüncü QEMU açılışında gerekli salt okunur uyarısı kayboldu | rc=1 |

### C23-001 · Yapı referansının değer argümanına çevrilmesi

`calistir_baremetal_diff` ilk ara takımda birleşik x86 kabuk
için 464 C ve 469 self-host `volatile` işlemi saydı. Fazladan
beş yükün tümü `kd_gunluk_ac` içindeki `kd_ev_denetle(a,*k)`
çağrılarına ait. En küçük örnek `build/d15c23/volatile.kem`.

```kem
yapı Kayit { deger: tam64; }
işlev oku(k: Kayit) -> tam64 { ver k.deger; }
işlev getir(k: &değişken Kayit) -> tam64 { ver oku(*k); }
işlev main() -> tam32 {
    değişken k: Kayit = Kayit {deger:42};
    ver getir(&değişken k) olarak tam32;
}
```

`build/kemgu --llvm --tahliye --mimari x86_64-none <dosya>`
`getir` içinde `load %Kayit, ptr %1` üretti.
Aynı çağrıda `build/codegen`, `load volatile %Kayit, ptr %3`
üretti. `ksa_bag(k)` mevcut ortak yapı kopyasını kullanır ve
iki derleyicide de aynı `volatile` yükü üretir.

### Ayrı tam takım tekrarındaki teşhis kapısı

İlk ayrı çalışma ağacının yolu `sun_path` sınırını aştı.
Kısa çalışma ağacındaki `calistir_bm_x86_tftp_teshis` koşumunda
2 MiB'lık iki yönlü TFTP aktarımı C ve self-host ile geçti.
C teşhis turunda `c.expected`, `HATA teshis ag yok` satırı
yazıldıktan sonra, `KABUK_HAZIR` satırı yazılmadan önce alındı.
Seri kayıtta S5'in başarıyla tamamlandığı ve fazladan görülen
satırın istem olduğu doğrulandı. Kâhin artık iki satırı birlikte
bekler. Teşhis alt kapısı C ve self-host ile üçer QEMU tekrarında
rc=0 verdi. Her koşum iki teşhis SHA-256 karşılaştırmasını da geçti.

### FAT ayna ayrışmasını doğrudan gözleyen kesim

Kısa yoldaki ara takım 18 dk sürdü. 240 kapının ikisi kırmızıydı.
Teşhis dışındaki kırmızıda self-host ile 20 kesimin tamamı temiz
çıktı. 79 ve 80 yazı eşiğinin ikisinde de geçerli günlük vardı,
ancak kesim iki ayna yazımı arasına denk gelmedi. QMP yazma
sayacı tek başına bu aralığı zamanlamadan bağımsız göstermiyor.

20 tohumlu kesim korundu. Ek kesim, etkin günlükle birlikte
gerçek imajdaki FAT kopyalarının ayrışmasını okuyup QEMU'yu
öldürüyor. Süreç durduktan sonra ayrışmayı yeniden doğruluyor.
`--ayna-kes` C ile 78/77/78, self-host ile 78/78/78 yazıda
kesildi. Altı ayrı QEMU koşumunda ayna ayrıştı ve yeniden
açılışta `fsck.fat` rc=0 verdi. Yeniden yürütmeyi devre
dışı bırakan derleme ayna farkı ve 21 sahipsiz küme ile
kâhinde rc=1 verdi.

## Bölüm 16 · 64 MiB akış

Üç sentetik 96 MiB FAT32 bölüm aynı 384 MiB x86 QEMU
konuğuna AHCI, NVMe ve USB BOT üzerinden bağlandı. Konuk
dosyaları yazdı ve yeniden açılışta her baytı doğruladı.
Kâhin yazma ve okumaları QMP blok sayaçlarından gözledi ve
her dosyanın SHA-256 özetini bağımsız FAT okuyucusuyla hesapladı.
ESP SHA-256 özeti eşleşti.

AHCI ve NVMe iki ayrı akış tanımlayıcısını birlikte açık
tuttu. Konuk 16 KiB parçaları dönüşümlü yazdı ve okudu.
Fiziksel disk yayımı mevcut ABI'de akış başına sırayla gerçekleşti.
Komut bittiğinde çerçeve sayacının başlangıç değerine dönmesi
de kapının koşulu.

| Aygıt | C yazma / okuma (sn) | Self-host yazma / okuma (sn) |
|---|---:|---:|
| AHCI | 0,203 / 0,192 | 0,689 / 0,416 |
| NVMe | 0,203 / 0,183 | 0,619 / 0,324 |
| USB BOT | 1,206 / 0,811 | 0,865 / 0,608 |

Yazma süresi yayın çağrısını, okuma süresi akış açılışındaki
fiziksel yüklemeyi kapsar. İki akışın başlatma, aktarım ve
kapatma dahil yazma süresi C/self-host için 4,292/5,384 sn,
okuma süresi 5,068/22,791 sn.

| Sabotaj | Ölçüm | Sonuç |
|---|---|---|
| 16 MiB akış sınırını geri getir | İlk 64 MiB açma isteği konukta çıkış 14 üretti | rc=1 |
| NVMe dosyasına AHCI veri etiketi yaz | Konuk denetimi geçti. Bağımsız kâhin NVMe'nin yanlış SHA-256 özetini reddetti | rc=1 |

## Bölüm 17 · USB sıcak takma ve çıkarma

Fare hub'ın üçüncü portuna QMP ile eklendi. Konuk `sis_fare_bekle`
ile gerçek HID hareketinde `dx=12` aldı. Sökme sonrası port hem
QEMU envanterinden hem konuk xHCI ağacından çıktı. Klavye
takma, PS/2'ye dönüş ve yeniden takılan klavyeden komut
alma iki derlemede de geçti.

Bağımsız açılışta aynı kullanıcı süreci eski FAT32 dosya
tanımlayıcısını kapatmadan USB depoyu söktü ve yeniden taktı.
Eski tanımlayıcı iki okumada da `EIO` verdi. Yeni bağlamadan
açılan tanımlayıcı aynı dosyanın ilk dokuz baytını okudu.
Etkin `READ(10)` ortasında çıkarma ayrı açılışta korundu.

| Sabotaj | Ölçüm | Sonuç |
|---|---|---|
| Açık dosya için USB sökme hatasını sıfıra çevir | Konuk `USB FD ACIK` sonrası çıkış 13 verdi | rc=1 |
| HID fare hareketinin yönünü ters çevir | Gerçek QMP hareketinde konuk çıkış 17 verdi | rc=1 |

## Bölüm 18 · Dört aygıtlı iç USB hub

Matrisin 10 ve 11 numaralı hücrelerinde qemu-xhci ve nec-usb-xhci
altında `1.1` konumundaki iç hub'a klavye, BOT depo, fare ve tablet
takıldı. NVMe'den açılış, sınanan USB diski UEFI açılışından
bağımsız tuttu. HMP ağacındaki her yaprak konuk xHCI bağlamındaki
kök, rota, üst yuva ve portla eşleşti.

QMP `device_del alt3`, `1.1.3` faresini çıkardı. Diğer üç
yaprak kaldı ve USB depodaki dosya bağımsız FAT okuyucusunun
gördüğü baytlarla eşleşti. Her iki derleyicide 12 hücre geçti.
`bh_port_tara` sökülmüş yaprağın temizliğini atladığında
QEMU `1.1.3` portunu kaldırdı, konuk ağacıyla karşılaştırma
rc=1 verdi.

## Bölüm 19 · GOP piksel ve geçmiş kâhini

| QEMU yüzeyi | Boyut | C | Self-host |
|---|---|---|---|
| GOP BGRX | 800×600 | Piksel piksel geçti | Piksel piksel geçti |
| GOP BGRX | 1280×800 | Piksel piksel geçti | Piksel piksel geçti |
| RAMFB RGBX | 800×600 | Piksel ve fiziksel baytlar geçti | Piksel ve fiziksel baytlar geçti |

OVMF RAMFB'yi BGRX olarak başlatır. RGBX koşumu yerel qtest
üzerinden QEMU RAMFB'yi XBGR8888'e geçirir ve konuktaki
etkin ekran biçimini RGBX yapar. Kabuk bundan sonra kendi
temizleme ve çizim yollarını çalıştırır. Arka planın fiziksel
baytları `10 20 40 00` ve QMP ekran görüntüsü denetlenir.
Biçimi kabul etme ve diğer GOP biçimlerini reddetme ayrıca
birim kapısında ölçülür.

| Sabotaj | İlk fark | Sonuç |
|---|---|---|
| Shift+PgUp tarama kodunu değiştir | Geçmiş görünümünde 1.969 farklı piksel | rc=1 |
| Konsol akışında kırmızı hata rengini atla | Beyaz yerine kırmızı beklenen 298 piksel | rc=1 |
| RGBX glif dönüşümünü atla | `(8, 8)` arkasında `0x402010`, beklenen `0x102040` | rc=1 |

## Bölüm 20 · Tembel bölge ve tahliye eşiği

Tek vCPU'lu gerçek QEMU'da aynı `merhaba.elf` süreci 300
kez çalıştırıldı. İlk komuttan sonra taban alındı. Geçici
sayaçlar birleşik çekirdeğin test kopyasındaydı. Özellikle
self-host'un boşta hızlı bölge açıp kapatması sırasında
aynı anı ölçmek için QMP, örnekleme boyunca vCPU'yu durdurdu.
Sayaçlar 150 ve 300 turda başlangıca göre kaydedildi.

| İlk blok | Derleyici | Eşik | Taban (B) | 150 tur heap artışı | 300 tur heap artışı | 150/300 turda tahliye |
|---|---|---:|---:|---:|---:|---:|
| Peşin | C | 512 KiB | 2.031.648 | 65.584 | 196.752 | 0 / 1 |
| Peşin | Self-host | 512 KiB | 2.876.032 | 0 | 0 | 0 / 1 |
| Tembel | C | 512 KiB | 1.506.976 | 327.920 | 524.672 | 0 / 1 |
| Tembel | Self-host | 512 KiB | 1.375.968 | 327.920 | 590.256 | 0 / 1 |
| Tembel | C | 128 KiB | 1.441.392 | 131.168 | 131.168 | 2 / 4 |
| Tembel | Self-host | 128 KiB | 1.375.968 | 196.752 | 196.752 | 2 / 5 |

| İlk blok ve eşik | Derleyici | 150 tur bölge al/ver | 150 tur blok al/ver | 300 tur bölge al/ver | 300 tur blok al/ver |
|---|---|---:|---:|---:|---:|
| Peşin 512 KiB | C | 56.037 / 56.037 | 56.042 / 56.037 | 111.741 / 111.741 | 111.750 / 111.749 |
| Peşin 512 KiB | Self-host | 284.929.611 / 284.929.610 | 284.929.616 / 284.929.610 | 576.514.465 / 576.514.463 | 576.514.475 / 576.514.471 |
| Tembel 512 KiB | C | 55.954 / 55.954 | 305 / 300 | 111.621 / 111.621 | 610 / 609 |
| Tembel 512 KiB | Self-host | 284.973.197 / 284.973.198 | 5 / 0 | 576.588.938 / 576.588.939 | 11 / 9 |
| Tembel 128 KiB | C | 55.693 / 55.695 | 307 / 306 | 111.727 / 111.729 | 613 / 612 |
| Tembel 128 KiB | Self-host | 284.947.383 / 284.947.381 | 7 / 6 | 576.551.126 / 576.551.124 | 16 / 15 |

**Kök.** Etkin kabuk bölgesi komut başına yaklaşık 1,9–2,2
KiB kullanıyor. 150 turda bölge her iki ayırıcıda altı
blokta. Peşin kip ilk komuttan sonra 8 C ve 13 self-host
yeniden kullanılabilir 64 KiB blok tutuyordu. Tembel kipte
bu sayılar 1 ve 0. Aynı büyüme tembel kipte daha fazla
`kem_bump` hareketi olarak görünüyor. 512 KiB eşiğinde
ilk tahliye 524.312 C ve 524.360 self-host baytını taradı.
Sırasıyla 5.368 ve 5.912 bayt yaşadı. Etkin bölge blokları
serbest listeye döndü. Önceden ulaşılan `kem_bump` değeri
korundu. Küresel bölge kullanımı ve her koşumun fiziksel
çerçeve sayısı sabit kaldı. Her kullanıcı sürecinin
giriş-çıkış heap farkı sıfırdı.

128 KiB adayının 300 tur mutlak tavanı C'de 1.572.560 B,
self-host'ta 1.572.720 B. Sayaçsız 150 tur kapısındaki
tavan 1.638.144 B ve 1.638.304 B. Aday ayrıca tahliye,
heap uzatma, SMP bellek, TCP verim (dört kip), TCP seçenek,
TCP kayıp, e1000, NIC matris, kabuk, ağ araçları ve açılış
kapılarını geçti. Açılış konuk medyanları 489,1 ve 533,9 ms.
Tembel kipi koruyup eşiği 512 KiB'ye döndüren deneme, iki
blokluk büyüme sınırını iki derleyicide 150 turda aştı.

**Aday kararı.** Geniş koşumda self-host `calistir_bm_x86_buyuk_elf`
kapısı ilk süreç sonrasında `boşta heap değişti` verdi.
QMP ile duran konukta istem hazırken ayna boştu. Etkin bölgede
182.888 B ve üç blok vardı. Sonraki boşta adımda tahliye
sayacı 1'den 2'ye çıktı. Hedef kurulurken `kem_bump`
1.572.720 B'den 1.638.304 B'ye yükseldi, ardından eski
bölge serbest kalınca üç adet yeniden kullanılabilir tam
blok oluştu. Etkin bölgede 10.440 B ve tek blok kaldı.
128 KiB eşiği bu işte tahliyeyi boşta ilk adıma taşıdığı
için aday reddedildi. Üretim heap'i peşin ayırmayı ve
512 KiB eşiğini koruyor.

Adayın self-host büyük ELF kapısı üç tekil koşumda
3/3 aynı hata ile rc=2 verdi. Bu ölçüm üretim dalından
ayrı bir çalışma ağacında yapıldı.

**Ara tam takım.** Üretim yapılandırmasında 240/240 kapı
yeşil ve geçici dizin sıfır. Eşzamanlı aday koşumunda
açılış ilk ölçümü 31 başka QEMU altında host 952,2 ms,
konuk 765,6 ms raporladı. Sessiz tekrar 673 sn sonra
host 739,8 ms ve konuk 588,9 ms verdi. `test_tumu_olcum`
rc=0, 25 dk 22 sn. Sıkı rapor rc=3 ve tek aşım açılış
kapısının 77 sn bütçesinde. Ölçümün beklemesi dahil
kapı 761,114 sn sürdü. İki disk turunda toplam 42
gerçek SIGKILL ve bütün `fsck.fat` kontrolleri geçti.

## Bölüm 21 · ARM kabuğunun Bölüm 4–10 envanteri

KVM ve GICv3 ile iki yerel ARM `virt` konuğu açıldı.
İlk çekirdek C, ikinci çekirdek aynı birleşik kaynaktan
self-host ile üretildi. UART istemi beklenerek ikisine
aynı seri komutlar gönderildi. C 1,108 sn ve self-host
1,083 sn. İki seri çıktının komut bölümü eşleşti.

| Bölüm | Özellikler | ARM başlangıç durumu | Ölçüm |
|---|---|---|---|
| 4 | `>`, `>>`, `<`, üç aşamalı boru | Eksik | `cat` işlemci işaretlerini yolun parçası kabul edip `HATA bulunamadi` verdi. Hedef dosya oluşmadı. |
| 5 | Betik, `-e`, `$?`, ortam ve `.kabukrc` | Eksik | `calistir`, `ayarla`, `ortam` bilinmiyor. `$A` ve `$?` için dosya arandı. Başlangıç kaynak kodunda `.kabukrc` çağrısı yok. |
| 6 | `wc`, `head`, `tail`, `sort`, `uniq`, `grep`, `diff` | Eksik | UTF-8 dosya ile yedi komutun her biri `HATA bilinmeyen komut` verdi. |
| 7 | `find`, `cp -r`, `rm -r`, `df`, `du` | Kısmi | Normal `cp` başarılı. `cp -r` hedefi oluşmadı. Diğer dört komut bilinmiyor. Mevcut ARM FAT kapısı `cd`, `mkdir`, `mv`, `rmdir` ve `sil` işlemlerini ölçüyor. |
| 8 | `duzenle`, arama, satıra git, geri al, kayıtsız çıkış | Eksik | `duzenle ES.TXT` bilinmeyen komut. Ortak UTF-8 düzenleyici sürücüleri mevcut. |
| 9 | `&`, `isler`, `sonlandir %N`, `onplan %N` | Eksik | `cat ES.TXT &` yol hatası. Diğerleri bilinmeyen komut. |
| 10 | Türkçe LFN, UTF-16 kaydı ve 8.3 çakışması | Çalışıyor | İki dosyada konuk ve konak baytları eşleşti. Kısa adlar `_AL__M~1.TXT` ve `_AL__M~2.TXT`. İki imaj `fsck.fat -n` rc=0. |

## Bölüm 22 · ARM ve x86 ortak kabuk işlemleri

Çalışan ARM kapısı yönlendirmeyi ve üç aşamalı bir boruyu
hem seri çıktı hem bağımsız FAT baytlarıyla ölçer. Betik
ilk hatada durur ve normal kipte devam eder. `wc`, `head`,
`tail`, `sort`, `uniq`, `grep` ve `diff` GNU çıktılarına
karşı sınanır. ARM'da boru aşaması, dosya ve arka plan
çıktı tamponu en çok 64 KiB. Açık arka plan betiği satır
sınırlarında UART'a döner. İptalde ilk dosya var, betiğin
son dosyası yok ve durum kodu 130. ARM düzenleyicisinde
klavye olayları PL011 üzerinden gerçek KVM konuğuna girer.

| Sabotaj | Kâhinin gördüğü | Sonuç |
|---|---|---|
| Ekleme kipinde üzerine yaz | Üç aşamalı boruda `ilk\nson\n` yerine `son\n` | rc=1 |
| Ortam genişletmesini atla | `echo $KONU` sonucu `$KONU` | rc=1 |
| Metin aracı durumunu sıfırla | Eşleşmeyen `grep` sonrası `$?` sıfır | rc=1 |
| Ağaç kopyasında dosyayı atla | `find` kopyada `ILK.TXT` bulamadı | rc=1 |
| Düzenleyici geri almasını atla | FAT dosyasında `Yikinci` yerine `XYikinci` | rc=1 |
| İş çıktısını doğrudan UART'a yaz | `arka` istemden sonra kendiliğinden göründü | rc=1 |
| ESP yazma kontrollerini atla | Ayrı sentetik ESP'ye yönlendirme reddedilmedi | rc=1 |

### C23-002 · Birleşik ARM çekirdeğinde boş dizi alan ataması

`make calistir_kem_os_arm` ile üretilen `build/kem_os_comb.kem`
kopyasında `av_is_komut` içindeki iki tipli dizi değişkeni
yerine alanlara doğrudan `[]` ata.

```kemgu
p.son_kod=y.kod; y.durum=0; y.cikti=[]; y.ortam=[];
```

Aynı kopya `--llvm --mimari arm64` ile C'de rc=0,
self-host'ta iki T014 ve rc=1 verir. Bağımsız küçük yapı
örneği iki derleyicide de geçti. Ortak düzeltme, boş
dizileri tipli yerel değişkenler üzerinden atamak oldu.

## Bölüm 24 · Sabotaj envanteri

Dalga 23'te kullanılan bozma denemelerinin tek tablosu.
Satırlar ilgili bölümün tekrar kayıtlarına dayanır.
Bölüm 21 KVM envanteri ve Bölüm 23 kılavuzu mevcut
ölçümleri kayda geçirir.

| Bölüm | Kapı veya koşum | Sabotaj | Kâhin çıktısı | Sonuç |
|---:|---|---|---|---|
| 1 | 18 işçili tarama sarmalayıcısı | Sakin tekrar olayını yoksay | Olaylı koşumda sakin_tekrar 0 | rc=1 |
| 2 | Kullanıcı ELF önbelleği | İçe aktarılan modülü anahtardan çıkar | Modül değişince eski ELF önbellek isabeti | rc=1 |
| 2 | Seyrek GPT ve MBR hazırlığı | İlk bloktan sonraki dolu blokları atla | FAT zinciri doğrulaması AssertionError | rc=1 |
| 2 | Paralel iki derleyici fikstürü | İkinci derleyici çağrısını atla | Self-host sonuç satırı eksik | rc=1 |
| 2 | PS/2 iki olumlu açılış | İkinci turu atla | Açılış sayısında (1, 2) farkı | rc=1 |
| 3 | Sıkı kapı bütçesi | 1 sn bütçeli tarifi 1,25 sn beklet | 1,254 sn bütçeyi aştı | Make rc=0, rapor rc=3 |
| 4 | x86 boru | Ortadaki aşamanın kodunu son aşamayla ört | Ortadaki Aşama 2 iken sonuc sıfır | rc=1 |
| 5 | x86 boru ve açılış profili | Ortam aramasını devre dışı bırak | `echo $AD` boş çıktı verdi | rc=1 |
| 5 | x86 boru ve açılış profili | Çıkış kodunu sıfırla | Hatalı komuttan sonra `echo $?` 1 yerine 0 dedi | rc=1 |
| 5 | x86 boru ve açılış profili | `-e` hatasını yoksay | Betik duracağı yerden sonraki satırları da yazdı | rc=1 |
| 5 | x86 boru ve açılış profili | Açılış profilini atla | Yeniden açılışta `echo $YUK` boş çıktı verdi | rc=1 |
| 6 | x86 boru metin araçları | `wc` satırı iki kez say | Altı satır yerine 12 | rc=1 |
| 6 | x86 boru metin araçları | `head` bir satır erken dur | İkinci satır eksik | rc=1 |
| 6 | x86 boru metin araçları | `tail` halka başını sıfırla | Son iki satırın sırası bozuk | rc=1 |
| 6 | x86 boru metin araçları | `sort` sıralamayı atla | Özgün sıra korundu | rc=1 |
| 6 | x86 boru metin araçları | `uniq` tekrar denetimini atla | İkinci bitişik `ağaç` kaldı | rc=1 |
| 6 | x86 boru metin araçları | `grep` NFA sonucunu ters çevir | Eşleşmesiz desen kodu 1 yerine 0 | rc=1 |
| 6 | x86 boru metin araçları | `diff` içeriği atlayıp uzunluğu karşılaştır | `çığ` → `ağaç` değişimi kayboldu | rc=1 |
| 7 | x86 ramdisk ve FAT ağacı | `find` desenini yok say | Dizin ve `.bin` dosyaları da listelendi | rc=1 |
| 7 | x86 ramdisk ve FAT ağacı | `cp -r` yalnız hedef dizini oluştur | FAT kopyasında `alt` girdisi yoktu | rc=1 |
| 7 | x86 ramdisk ve FAT ağacı | `rm -r` yabancı aygıt sınırını atla | NVMe isteği izin hatası yerine FAT zincir hatasına ulaştı | rc=1 |
| 7 | x86 ramdisk ve FAT ağacı | `rm -r` kök denetimini atla | `/ram` ağacının çocukları silindi, kökte `bulunamadi` geldi | rc=1 |
| 7 | x86 ramdisk ve FAT ağacı | `df` dolu sayısını bir artır | 605 yerine 606 dolu küme | rc=1 |
| 7 | x86 ramdisk ve FAT ağacı | `du` toplamını sıfırla | Kopyanın ayrılmış boyu sıfır yazıldı | rc=1 |
| 8 | x86 araç16 | İleri aramayı geri yürüt | İmleç yanlış eşleşmede, 41 piksel | rc=1 |
| 8 | x86 araç16 | Geri aramayı ileri yürüt | İmleç yanlış eşleşmede, 41 piksel | rc=1 |
| 8 | x86 araç16 | Girilen satır yerine ikinciye git | İmleç hedefi yanlış, 55 piksel | rc=1 |
| 8 | x86 araç16 | Ctrl+Z iki adım geri alsın | İlk karakter de silindi, 334 piksel | rc=1 |
| 8 | x86 araç16 | İlk Ctrl+Q doğrudan çıksın | Editör onaydan önce kapandı, 12.616 piksel | rc=1 |
| 8 | x86 araç16 | Esc onayı iptal etmesin | Uyarı kaldı, 4.352 piksel | rc=1 |
| 8 | x86 araç16 | İmleç hareketi uyarıyı temizlemesin | Uyarı kaldı, 4.352 piksel | rc=1 |
| 9 | x86 çok süreç arka plan | Doğrudan `&` ayrımını atla | `isden&` dosya adı sanıldı | rc=1 |
| 9 | x86 çok süreç arka plan | İş numarasını sıfırla | Canlı süreç iş listesinde görünmedi | rc=1 |
| 9 | x86 çok süreç arka plan | Ön plan PID'sini atama | İş klavye sahipliğini alamadı | rc=1 |
| 9 | x86 çok süreç arka plan | `sonlandir` için `%N` çözümünü atla | Geçerli iş, PID hatası verdi | rc=1 |
| 9 | x86 çok süreç arka plan | Arka plan çizimini atla | Yazılı komutun ekranı arka plan satırını göstermedi | rc=1 |
| 9 | x86 çok süreç arka plan | Son yarım satırı kapatma | Arka plan çıktısının satır sonu gelmedi | rc=1 |
| 10 | x86 disk ve uzun ad | Gelen adın kısa ad denetimini atla | `ABCDEF~2.TXT` yeniden yazılabildi | rc=1 |
| 10 | x86 disk ve uzun ad | Görünen 8.3 biçimli adı ayırma | `ABCDEF~5.TXT` kısa girdisi bulunamadı | rc=1 |
| 10 | x86 disk ve uzun ad | ASCII dışı UTF-16 birimlerini değiştir | Bağımsız okuyucu `çalışma_günlüğü.txt` adını bulamadı | rc=1 |
| 11 | x86 HTTP istemci | `Content-Length` değerini bir azalt | Küçük dosya 1.807 yerine 1.806 bayt | rc=1 |
| 11 | x86 HTTP istemci | HTTP parçasını bir bayt eksik oku | Parça çerçevesi `-74` verdi | rc=1 |
| 11 | x86 HTTP istemci | Yönlendirme sınırını dörde indir | `/yon5` isteği eksik kaldı | rc=1 |
| 11 | x86 HTTP istemci | Okuma zaman aşımını 1 sn yap | Sağlıklı aktarım `-110` verdi | rc=1 |
| 11 | x86 HTTP istemci | Okuma zaman aşımını 40 sn yap | Başlık beklemesi 35 sn kâhin sınırında tamamlanmadı | rc=1 |
| 12 | x86 HTTP sunucu | Varsayılan portu 8081 yap | 8080 dinleme bildirimi gelmedi | rc=1 |
| 12 | x86 HTTP sunucu | `/ev` dizin yanıtını değiştir | `/` 200 yerine 403 | rc=1 |
| 12 | x86 HTTP sunucu | Olmayan dosyayı başarılı say | `/yok.txt` 404 yerine 200 | rc=1 |
| 12 | x86 HTTP sunucu | UTF-8 baytlarını reddet | Yüzde kodlu Türkçe dosya 403 | rc=1 |
| 12 | x86 HTTP sunucu | Büyük dosyanın gövdesini değiştir | Boy aynı, SHA-256 farklı | rc=1 |
| 13 | x86 TCP verim, TCP seçenek ve HTTP PCAP | Her e1000 TX tanımlayıcısında bildirim | 46.383 çerçeve, 46.383 bildirim. Toplu TX iddiası | rc=1 |
| 13 | x86 TCP verim, TCP seçenek ve HTTP PCAP | Her e1000 RX tanımlayıcısında ek bildirim | 46.353 çerçeve, 47.825 bildirim. Toplu RX iddiası | rc=1 |
| 13 | x86 TCP verim, TCP seçenek ve HTTP PCAP | DMA'ya yazılan yük baytını değiştir | Bağımsız PCAP okuyucusu taşıma sağlamasını reddetti | rc=1 |
| 13 | x86 TCP verim, TCP seçenek ve HTTP PCAP | Her virtio TX tanımlayıcısında bildirim | 46.351 çerçeve, 46.351 bildirim. Toplu TX iddiası | rc=1 |
| 13 | x86 TCP verim, TCP seçenek ve HTTP PCAP | Tam ACK alındığında eski hızlı yeniden iletim isteğini temizleme | Aynı alım grubunun son ACK'sinden sonra yeniden iletim sayacı arttı | rc=1 |
| 13 | x86 TCP verim, TCP seçenek ve HTTP PCAP | HTTP PCAP örtüşmesinde bir bayt değiştir ve taşıma sağlamasını yeniden yaz | 7.579.076 sıra ofsetinde 588 baytlık örtüşme reddedildi | rc=1 |
| 14 | x86 AG L3 ve IPv4 parça | IPv4 ayrılmış bayrak denetimini sök | Bozuk datagram yanıtlandı, tel kimliği 3 | rc=1 |
| 14 | x86 AG L3 ve IPv4 parça | DNS işlem kimliği denetimini sök | Bozuk yanıttaki 198.51.100.253 kabul edildi | rc=1 |
| 14 | x86 AG L3 ve IPv4 parça | DNS önbellek isabetini kapat | TTL dolmadan yeni yanıt, 198.51.100.19 | rc=1 |
| 14 | x86 AG L3 ve IPv4 parça | DNS'yi tek denemeyle sınırla | Geçerli yedekten önce zaman aşımı | rc=1 |
| 14 | x86 AG L3 ve IPv4 parça | Yalnız üç parça yuvasını dolaş | Dört etkin yuva iddiası başarısız | rc=1 |
| 14 | x86 AG L3 ve IPv4 parça | Üst sınırı 12.280 bayta indir | Geçerli 12.288 baytlık yankı gelmedi | rc=1 |
| 15 | FAT32 günlük, disk güç kesintisi, kalıcı ev ve TCP birim | Etkin günlüğü yeniden yürütme | İlk sürümde 77. blok yazısında 21 sahipsiz küme. Son sürümde 80. blok yazısında iki FAT kopyası farklı ve 64 sahipsiz küme | rc=1 |
| 15 | FAT32 günlük, disk güç kesintisi, kalıcı ev ve TCP birim | Kayıt veri sağlamasını atla | Bozuk sektör kabul edildi. Birim çıkışı 3 | rc=1 |
| 15 | FAT32 günlük, disk güç kesintisi, kalıcı ev ve TCP birim | Hedef sektör sınırını atla | Günlük sektörü hedef olarak kabul edildi. Birim çıkışı 4 | rc=1 |
| 15 | FAT32 günlük, disk güç kesintisi, kalıcı ev ve TCP birim | Başlık sağlamasını atla | Değiştirilmiş başlık kabul edildi. Birim çıkışı 4 | rc=1 |
| 15 | FAT32 günlük, disk güç kesintisi, kalıcı ev ve TCP birim | Küçük pozitif pencerenin yeniden ilanını atla | İkinci okumadan sonra ACK üretilmedi. Birim çıkışı 12 | rc=1 |
| 15 | FAT32 günlük, disk güç kesintisi, kalıcı ev ve TCP birim | Temiz günlüğün yabancı kirli biti denetimini atla | Üçüncü QEMU açılışında gerekli salt okunur uyarısı kayboldu | rc=1 |
| 15 | Olay güdümlü FAT ayna kesimi | Günlüğü yeniden yürüten çağrıyı atla | FAT ayna farkı ve 21 sahipsiz küme | rc=1 |
| 16 | x86 disk 64 MiB | 16 MiB akış sınırını geri getir | İlk 64 MiB açma isteği konukta çıkış 14 üretti | rc=1 |
| 16 | x86 disk 64 MiB | NVMe dosyasına AHCI veri etiketi yaz | Konuk denetimi geçti. Bağımsız kâhin NVMe'nin yanlış SHA-256 özetini reddetti | rc=1 |
| 17 | x86 USB çıkar/tak | Açık dosya için USB sökme hatasını sıfıra çevir | Konuk `USB FD ACIK` sonrası çıkış 13 verdi | rc=1 |
| 17 | x86 USB çıkar/tak | HID fare hareketinin yönünü ters çevir | Gerçek QMP hareketinde konuk çıkış 17 verdi | rc=1 |
| 18 | x86 USB matrisi | Sökülen iç hub yaprağını temizleme | QEMU portu kaldırdı, konuk ağacında yaprak kaldı | rc=1 |
| 19 | x86 erken GOP | Shift+PgUp tarama kodunu değiştir | Geçmiş görünümünde 1.969 farklı piksel | rc=1 |
| 19 | x86 erken GOP | Konsol akışında kırmızı hata rengini atla | Beyaz yerine kırmızı beklenen 298 piksel | rc=1 |
| 19 | x86 erken GOP | RGBX glif dönüşümünü atla | `(8, 8)` arkasında `0x402010`, beklenen `0x102040` | rc=1 |
| 20 | 150 turluk kabuk tahliye ölçümü | Tembel ilk blokta eşiği 512 KiB yap | İki derleyicide de ek beş blok, iki blok sınırı aşıldı | QMP ölçümü |
| 22 | ARM çift derleyicili KVM kabuk paritesi | Ekleme kipinde üzerine yaz | Üç aşamalı boruda `ilk\nson\n` yerine `son\n` | rc=1 |
| 22 | ARM çift derleyicili KVM kabuk paritesi | Ortam genişletmesini atla | `echo $KONU` sonucu `$KONU` | rc=1 |
| 22 | ARM çift derleyicili KVM kabuk paritesi | Metin aracı durumunu sıfırla | Eşleşmeyen `grep` sonrası `$?` sıfır | rc=1 |
| 22 | ARM çift derleyicili KVM kabuk paritesi | Ağaç kopyasında dosyayı atla | `find` kopyada `ILK.TXT` bulamadı | rc=1 |
| 22 | ARM çift derleyicili KVM kabuk paritesi | Düzenleyici geri almasını atla | FAT dosyasında `Yikinci` yerine `XYikinci` | rc=1 |
| 22 | ARM çift derleyicili KVM kabuk paritesi | İş çıktısını doğrudan UART'a yaz | `arka` istemden sonra kendiliğinden göründü | rc=1 |
| 22 | ARM çift derleyicili KVM kabuk paritesi | ESP yazma kontrollerini atla | Ayrı sentetik ESP'ye yönlendirme reddedilmedi | rc=1 |
| 25 | TCP kayıp sürücü testi | Önünde onaysız veri olan yeni kesiti RTT örneği seç | Birikimli ACK kurtarma gecikmesini RTT tahmini saydı, birim çıkışı 19 | rc=19 |
| Ek 1 | Çevrimdışı FAT32 paket deposu | Yerel kaynağın SHA-256 karşılaştırmasını atla | Konuk aynı boydaki bozuk paketi kurdu, kâhin reddetti | QEMU kâhini rc=1 |
| Ek 2 | Yerel SNTP ve QMP RTC | RTC'ye yazmadan başarı bildir | QMP 2026-07-14 09:42:04, beklenen 2031-07-15 12:34:56 | QEMU kâhini rc=1 |
| Ek 3 | QMP canlı süreç dilimleri | Tek vCPU'da PID 2'nin dört sırasından üçünü atla | Dilimler 5/20/20/20, Jain 0,8622 | QEMU kâhini rc=1 |
| Ek 4 | USB/PS/2 kabuk satırı | Ctrl+A eşlemesini kaldır | `bas son` yerine `gorunmezaecho bas son` | QEMU kâhini rc=1 |
| Ek 4 | USB/PS/2 kabuk satırı | Ctrl+E eşlemesini kaldır | `bas son` yerine `baseson ` | QEMU kâhini rc=1 |
| Ek 4 | USB/PS/2 kabuk satırı | Ctrl+K eşlemesini kaldır | Silinecek kuyruk seri çıktıda kaldı | QEMU kâhini rc=1 |
| Ek 4 | USB/PS/2 kabuk araması | Ctrl+R eşlemesini kaldır | QMP ekranında arama satırı 8 sn içinde oluşmadı | QEMU kâhini rc=1 |
| Ek 5 | Sıkı self-host açılış süresi | NVMe/AHCI hazırlığını USB gözlemi sonrasına al | Çekişmesiz host medyanı 664,7 ms, eşik 650 ms | QEMU kâhini rc=1 |
| Ek 5 | FAT32 ilk kalıcı günlük başlığı | Boş günlüğe açılışta erken TEMİZ başlığı yaz | İlk kalıcı durum 0 (TEMİZ), beklenen 3 (AÇIK) | QEMU kâhini rc=1 |

## Bölüm 25 · regresyon

Sıkı bütçeyle `make -k -j10 --output-sync=target test_tumu_olcum`
iki ardışık turda 240/240 kapıyı geçti. Duvar süreleri 19 dk 24 sn
ve 18 dk 56 sn. İki turda da takım ve sıkı rapor rc=0, geçici
derleme dizini sıfır. Günlükler `build/dalga23/bolum25-tam-{1,2}.*`.

Bölüm 20 tabanının ayrık açılış tekrarlarında üç takım ve üç
sıkı rapor kararı da rc=0. Sırasıyla C host medyanları
593,0 / 591,8 / 597,7 ms, self-host medyanları 713,0 / 721,7 /
709,6 ms. Bunlar çekişmeli ara takım açılışından ayrı ölçümlerdir.

- İlk yük taramasında güç kapısının self-host `yenidenbaslat`
  komutu, yoğun QMP tuş dizisi sonrası `HATA bilinmeyen komut`
  üretti. Kâhin artık iki PS/2 tarama baytının tüketimini gözleyip
  sonraki harfi veriyor. Tam seri çıktı, tek açılış, QEMU çıkış
  kodu ve disk SHA-256 karşılaştırması korunuyor.
- Kayıplı TCP'nin üçüncü C turu 2.797.319 baytta kaldı. PCAP
  yeniden iletim aralıklarını yaklaşık 6,8, 13,6 ve son olarak
  27,1 sn kaydetti. Yeniden iletilen ön kesit, ardındaki yeni
  kesitin birikimli onayını geciktiriyor ve mevcut seçim bu
  beklemeyi RTT sayıyordu. Zaman damgasız akış için yeni örnek
  yalnız gönderim sırasında onay kuyruğunun başındaki kesitten
  başlatılıyor. Karn iptali ve geçerli yeni ölçümde RTO'nun düşmesi
  korunuyor. Birim testi, eski seçimle rc=19 ve yeni seçimle
  rc=0 verdi. Tel kaydı `build/dalga23/bolum25-tcp-ilk-kirmizi.pcap`.
  [RFC 6298 §3 ve §5](https://www.rfc-editor.org/rfc/rfc6298.html#section-3)

### 18 işçiyle tarama

Bölüm 1 planı 32 dk 14 sn'de tamamlandı. 75 kararın 73'ü geçti.
Tablodaki 30 atlama satırı ARM üst bellek alt senaryosuna ait.
KVM zaman ve SMP kapıları çalıştı. Altı açılış kararı da ilk
ölçümde geçti. C host medyanları 648,1 / 652,1 / 644,5 ms,
self-host 861,9 / 869,7 / 874,5 ms. Sınır 900 ms.

| Kapı | Tur | Kırmızı | Atlama satırı | Duvar (sn) | Sakin tekrar |
|---|---:|---:|---:|---:|---:|
| `calistir_arm_smp_saglamlik` | 3 | 0 | 15 | 28,64–32,84 | 0 |
| `calistir_arm_zaman_orani` | 3 | 0 | 15 | 27,04–31,45 | 0 |
| `calistir_bm_x86_acilis_suresi` (`codegen`) | 3 | 0 | 0 | 72,26–76,88 | 0 |
| `calistir_bm_x86_acilis_suresi` (`kemgu`) | 3 | 0 | 0 | 63,66–68,08 | 0 |
| `calistir_bm_x86_ag_l3` | 3 | 0 | 0 | 55,28–61,07 | 0 |
| `calistir_bm_x86_ag_parca` | 3 | 0 | 0 | 49,85–52,87 | 0 |
| `calistir_bm_x86_guc` | 3 | 1 | 0 | 44,26–64,08 | 0 |
| `calistir_bm_x86_nic_matris` | 3 | 0 | 0 | 105,16–122,97 | 0 |
| `calistir_bm_x86_ntp` | 3 | 0 | 0 | 20,83–21,83 | 0 |
| `calistir_bm_x86_program15` | 3 | 0 | 0 | 71,11–77,71 | 0 |
| `calistir_bm_x86_smp_ap` | 3 | 0 | 0 | 58,66–60,87 | 0 |
| `calistir_bm_x86_smp_saglamlik` | 3 | 0 | 0 | 34,66–43,68 | 0 |
| `calistir_bm_x86_smp_surec_boru` | 3 | 0 | 0 | 212,87–222,47 | 0 |
| `calistir_bm_x86_smp_tik` | 3 | 0 | 0 | 57,86–62,70 | 0 |
| `calistir_bm_x86_smp_tlb` | 3 | 0 | 0 | 118,56–136,19 | 0 |
| `calistir_bm_x86_tcp_kayip` | 3 | 1 | 0 | 153,60–161,80 | 0 |
| `calistir_bm_x86_tcp_temel` | 3 | 0 | 0 | 34,84–37,65 | 0 |
| `calistir_bm_x86_tcp_verim_self_olcekli` | 3 | 0 | 0 | 39,65–41,66 | 0 |
| `calistir_bm_x86_usb` | 3 | 0 | 0 | 11,81–12,42 | 0 |
| `calistir_bm_x86_usb_ag` | 3 | 0 | 0 | 122,14–126,97 | 0 |
| `calistir_bm_x86_usb_hub` | 3 | 0 | 0 | 80,91–86,09 | 0 |
| `calistir_x86_rtc_fat` | 3 | 0 | 0 | 39,27–43,28 | 0 |
| `calistir_x86_usb_cikar_tak` | 3 | 0 | 0 | 71,10–74,71 | 0 |
| `calistir_x86_usb_cok_uc` | 3 | 0 | 0 | 42,85–45,67 | 0 |
| `calistir_x86_usb_matris` | 3 | 0 | 0 | 93,72–101,54 | 0 |

Güç kapısının tekil tekrarları 37,06 / 36,75 / 36,67 sn.
Her birinde C ve self-host `yenidenbaslat`, `kapat`, 8042
ve üçlü hata senaryoları geçti. Ham süre ve seri karşılaştırmaları
`build/dalga23/bolum25-guc-tek-{1,2,3}.*` altında.
18 işçiyle sonraki üç karar da yeşil, 46,63 / 50,64 / 45,25 sn.

Kayıplı TCP'nin tekil tekrarları 148,08 / 155,21 / 145,78 sn.
C ve self-host her turda iki yöne 4.194.304 bayt aktardı.
Konuk ve bağımsız PCAP SHA-256 değeri `fd9565e7e4f3b08e85dee2ccabed09e07c3e34756de9d801dd6c44455135090b`.
Yeniden iletim ve sabit kaynak kontrolleri geçti. Ham ölçümler
`build/dalga23/bolum25-tcp-tek-{1,2,3}.*` altında.
18 işçiyle sonraki üç karar da yeşil, 150,59 / 164,39 / 153,98 sn.

| Kapı | İlk yük taraması | Düzeltme sonrası tekil tekrar | Düzeltme sonrası 18 işçi |
|---|---:|---:|---:|
| Güç | 1 kırmızı / 3 | 0 kırmızı / 3 | 0 kırmızı / 3 |
| Kayıplı TCP | 1 kırmızı / 3 | 0 kırmızı / 3 | 0 kırmızı / 3 |

## Bölüm 26 · Teslim kapsamı

Ana bölümlerin tamamlandığı ağaçta `git diff --name-only origin/main`
89 yol verdi. Bunlar `belgeler` (4), `drivers` (14), `otomasyon`
(3), `runtime` (6), `test` (20), `tests` (41) ve `tools` (1)
altındaki görev dosyalarıdır. `git diff --check origin/main`
ve `make -f tests/drivers/Makefile.drivers` geçti. x86 sonuçları
TCG, ARM kabuk ve zamanlama sonuçları KVM ortamından alındı.

Derleyiciye iletilecek iki kayıt [C23-001](#c23-001--yapı-referansının-değer-argümanına-çevrilmesi)
ve [C23-002](#c23-002--birleşik-arm-çekirdeğinde-boş-dizi-alan-ataması).
Bölüm 2'nin son medyanı 970,1 sn ve hedef farkı +10,1 sn.
Bölüm 20'de 128 KiB adayının üç tekil self-host büyük ELF
denemesi aynı tavanı aştı. Taban ayırıcıyla devam edildi.

## Ek 1 · Yerel paket deposu

`paket guncelle ./depo` VFS üzerinden mutlak depo yolunu
çözer. Yerel dosya mevcut geçici dosya ve işlem günlüğüyle
kurulur. Ağ aygıtı kapalıyken göreli yol, liste, kurma,
çalıştırma, yeniden açılıştan sonra bilgi ve kaldırma geçti.
Eksik yol `-2`, dosya yolu `-20`, yanlış özet `-74` verdi.
Bağımsız FAT okuyucusu paket ve depo baytlarını, kurulu
listesini ve geçici dosya temizliğini doğruladı. Dört yerel
imaj denetiminde `fsck.fat` rc=0. Yerel SHA-256 sabotajı
QEMU kâhininde rc=1, Make rc=2. HTTP ve 524.349 baytlık
paket doğrulamalarıyla birleşik C/self-host kapısı 52,18 sn.

## Ek 2 · Yerel SNTP ve RTC

Python eşi QEMU'nun yerel soketinde DHCP seçenek 42 ile açılış
eşitlemesini ve elle başlatılan iki isteği yanıtladı. İstek
damgası uyuşmayan yanıt PCAP'te görüldü, kabuk `-110` bildirdi
ve QMP RTC iki saniye olağan ilerledi. Son geçerli yanıt RTC'yi
13:34:56'ya kurdu. `saat.elf` ve PCAP ofset hesabı eşleşti.
C ve self-host kapısı 20,36 sn. RTC yazımını atlayan çekirdek
derlendi, QEMU kâhini rc=1 verdi. Sıkı bütçe raporu yeşil.

## Ek 3 · Dört kullanıcı sürecinin adaleti

QMP makineyi durdurup sekiz gerçek süreç kaydından PID,
çalışabilir durum ve dilim sayacını iki anda okudu. Dört
çocuk henüz sonuç vermeden ölçülen en az 64 dilimde Jain
eşiği 0,95. İki derleyicide tek vCPU dağılımı 17/17/16/16
ve Jain 0,9991, dört vCPU 16/16/16/16 ve Jain 1,0000.
Bağımsız CPL3/PID/CR3 ve hesap sonuçları koşulları da geçti.
Dört vCPU hızlanması C'de 3,753×, self-host'ta 3,790×.
PID 2'nin dört sırasından üçünü atlayan tek vCPU sabotajı
0,8622 ile reddedildi. Kapının iki parçası 20,40 ve 80,31 sn.

## Ek 4 · Kabuk satırı ve ters geçmiş araması

USB ve PS/2 üzerinden C ve self-host ile Ctrl+A/E/K, ardından
Ctrl+R ile güncel ve daha eski eşleşme denendi. QMP görüntüsü
eşleşmeyi ve `eşleşme yok` durumunu piksel düzeyinde doğruladı.
Eşleşmesiz Enter seri çıktı üretmedi. Esc taslağı ve imleci
geri getirdi. UTF-8 birim sınaması, geçmiş kalıcılığı, Tab ve
Ctrl+C geçti. Dört kısayol ayrı ayrı kaldırıldı ve QEMU her
birini rc=1 ile yakaladı. Birleşik kapı 55,89 sn.

## Ek 5 · Self-host açılış süresi

Her ölçüm beş gerçek OVMF açılışında aynı EFI devir işaretini
ve ilk `KABUK_HAZIR` istemini kullandı. Tabanın üç sessiz host
medyanı 715,2 / 724,0 / 724,5 ms. Ekran dolgusu, geçmiş halkası
ve hizalı disk kopyası adayı 714,1 ms. Ağ tamponlarının bütün
çerçevelerini toplu sıfırlama 665,6 ms. xHCI bağlantı gözlemiyle
NVMe/AHCI hazırlığını örtüştüren aday 646,4 / 657,4 / 641,1 ms
verdi. USB2'nin 100 ms kesintisiz CCS süresi ilk ölçülen CCS'den
başlıyor. 50 ms'yi aşan disk hazırlığında tam gözlem süresi
yeniden başlatılıyor.

FAT32 `/ev` aynı okumada BPB, yedek BPB, FSInfo ve günlük
başlığını önbelleğe alır. Toplu okuma başarısızsa aynı sektörler
tek tek doğrulanır. Sıfır dolu günlük, ilk değişikliğin kalıcı
başlığına kadar diskte boş kalır. Bu değişiklikle güç kesintisi
kâhini ilk kalıcı başlığı AÇIK olarak görür. Kabuk açılış
kaydını tamamladığında başlık yine TEMİZ olur. Disk
DMA kopyalarında hizalı okumaların azalan sırası ve yazımların
artan sırası korunur. Okunan tamponun uzunluğu ancak tüm baytlar
kopyalandığında yayımlanır.

650 ms sınırını `KEMGU_ACILIS_ESIK=650 SUREC_DERLEYICILER=build/codegen`
ile mevcut `calistir_bm_x86_acilis_suresi` kapısı uygular.
Yüklü tam takımın mevcut 900 ms ölçümü de aynı işaretleri kullanır.
Örtüşmeyi kaldıran self-host çekirdeği 664,7 ms host ve 518,8 ms
konuk medyanıyla kırmızı verdi.

Teslim kodunun üç sessiz host medyanı 643,7 / 644,7 / 646,2 ms,
konuk medyanları 498,8 / 502,7 / 500,7 ms. Üç kapının ve
üç sıkı süre raporunun çıkışı rc=0. Taban turlarının ortanca
host medyanı 724,0 ms, teslimde 644,7 ms. Fark 79,3 ms
(%11,0). Ham kayıtlar `build/dalga23/ek5-teslim-650-{1,2,3}.*`.

İlk hazır istemden önce kabuğun açılış kaydı yazdığı, tekrar
disk görüntüsünde doğrulandı. Kâhin bu yüzden QMP yazma sınırı
altında ilk kalıcı başlığı izliyor. İki derleyicide ilk başlık
AÇIK, kayıt bitince TEMİZ ve `fsck.fat` rc=0. Eski erken
TEMİZ yazımı gerçek QEMU'da durum 0 ile rc=1 verdi. Bu kapıdan
sonraki 21'er güç kesintisi de geçti. C ve self-host süreleri
85,57 ve 91,33 sn.

### C23-003 · Değişebilir referansın değişmez parametreye geçirilmesi

FAT32 başlangıç ön okumasının ilk halinde C bootstrap, birleşik
x86 kabuğunda `kd_gunluk_on_oku(a,k)` çağrısındaki `k` için T001
verdi. Self-host aynı birimi derledi. Küçük tekrar üretimi
`build/dalga23/c23003.kem`.

```kem
yapı Kayit { bas: tam64; }
işlev oku(k: &Kayit) -> tam64 { ver k.bas; }
işlev aktar(k: &değişken Kayit) -> tam64 { ver oku(k); }
işlev main() -> tam32 {
    değişken k: Kayit = Kayit {bas:42};
    ver aktar(&değişken k) olarak tam32;
}
```

`build/kemgu --llvm --tahliye --mimari x86_64-none <dosya>`
satır 3, sütun 55'te T001 ve rc=1 verir. Aynı `build/codegen`
komutu LLVM üretir ve rc=0 verir. Ön okuma işlevine yalnız
kullanılan başlangıç LBA'sı geçirildi. Birleşik IR paritesi
yeniden 42/42 geçti.

## Son teslim doğrulaması

İlk teslim tam takımı 19 dk 17 sn ve 240 kapı. Paket yardımının
mimari belgedeki karşılığı ve MMIO kâhininin xHCI döngü sembolü
güncellendi. Hedefli tekrarlar 57 komut ve dokuz MMIO bekleme
döngüsünü iki derleyicide doğruladı.

Son sıkı tam takım 18 dk 55 sn ve 240 kapı. Takım rc=0,
bütçe rc=0, yeni geçici dizin sıfır. Platforma bağlı 18 atlama
satırı var. `git diff --check origin/main` geçti. Teslim farkı
101 yol. Ham kayıtlar `build/dalga23/bolum25-tam-teslim-son.*`.
