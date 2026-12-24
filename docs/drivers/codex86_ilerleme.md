# Dalga 86 doğrulama günlüğü

Taban 7209d5b1, görev 11af08e1. Çalışma ağacı kc86, ARM64 konak. Paralel koşum eki gereği
en çok dört make işi ve iki QEMU. Seçici alt make'e sabit -j10 geçiriyor. Bu yüzden yerel
bir MAKE sarmalayıcısı seçilen işleri tek tek çalıştırır ve yasak takımları başlamadan keser.
Üretilen tablolar tek bir ayrı commit ile yenilendi.

## A · H3

- İlk ölçümde 1.019 kaynakta 125 yazma. Sekiz dosyada doğrudan yazma vardı.
  46 işlevin imzası değişti. Bunlara yazan işlevlere referans iletenler de dahil.
  Salt okuyan çağrılar korundu. Kapsam dışı bulgu yok.
- `make calistir_imza_tara` dokuz küçük örnek ve sıfır yazma. Sabotajda
  `ozet_sha256_blok` salt okunur yapıldığında derleme denetimi geçti, tarayıcı
  yerel w üzerinden iki yazma buldu (76, 82), make rc 2. Geri yüklemede sıfır.
- DHCP sunucusu, JPEG, özet ve AES-XTS için dogrula.sh 4/4. 15–18 örneklerinin
  LLVM çıktıları ayrı ayrı cmp ile eşit. `make calistir_kapi_kayit` 287 kök kapı.
- `make test_secili TABAN=11af08e1` tam takımı seçti, paralel koşum kuralı gereği
  alt çağrı engellendi. Seçici sonucu yeşil sayılmadı.
- `calistir_kem_os_arm` geçti. `calistir_kem_os_x86` tabanda da sonrasında da
  6. kanıtta durdu. llvm-objdump, kem_uart_bayt sonunda kem_uart_ham_yaz'a
  atlama ve yardımcıda inb/outb gösterdi. İki ELF'in SHA-256 değerleri değişmedi.
  ARM64 `31b9d75898c322c404e0d5a58157d9f30239932a37c66b597080e48c517eaa23`,
  x86_64 `fd12ad8b915bee07e2fb0282a0f706945ee9a650e0e67fc2ee1fc108e74630d3`.
- `build/kullanici/*.elf` ve `build/kullanici/self/*.elf` ayrı, boş çıktı dizinlerinden
  derlendi. build/kemgu ve build/codegen SHA-256 eşit. 74/74 ELF SHA-256 eşit.
  Güncelleme sürücüsü dogrula.sh ile geçti. Ek ölçümde UEFI kabuk ELF'i farklı
  çıktı (C86-001). Bu yüzden tüm imajlarda eşitlik sağlanamadı.
- 22.24–22.38 TSİ. İlk üç commit erken gönderildi. Kök Makefile'da yalnız
  86-dalga86.mk include satırı var. Kök açık liste kullanıyor.

## B · H6

- 22.38–22.46 TSİ. Eşlik tablosunda açılış, taşıma, altı uygulama, kilit,
  arama ve çöp için 11 satır var. RAMFB kendi çekirdek içi masaüstünü kullanıyor.
  Terminal tek komutun ilk çıktı satırını gösterir. Dosyalar açık dizinde ad
  arar. Derin içerik arama, kilitten kullanıcı değiştirme ve ayrı masaüstü
  sürecinin PID görünümü yalnız x86 tarafında sınandı.
- `calistir_kem_os_arm` geçti. Hazır çekirdekte `calistir_arm_masa_eslik`
  KVM 2,24 sn, TCG 2,01 sn. Ortak PSF, PNG, arama ve kilit kâhini. Aynı çekirdekte
  dalga42_arm_kahin.kos ve dalga43_arm.kos geçti. Piksel bekleme, 32 olaylık
  virtio kuyruğunda dokuz harflik parolanın sonunun kaybolmasını önledi.
- x86_64 TCG dalga43-arama 46 sn, dalga43-kilit 78 sn ve
  calistir_x86_masaustu_temel 68 sn geçti. Bu üçü mevcut kapılar.
- Sabotajda yalnız ARM birleşik kaynağında resmin her satırı ilk satırdan
  çizildi. ELF derlendi, son piksel 487598 yerine 2a6077, kapı rc 1.
- `make test_secili TABAN=4f6fc11b` 12 hedefe genişledi. Ortak sürücü
  takımını da seçtiği için yerel sınırda kesildi. İlgili kapılar yukarıda
  tek tek koşuldu. Kayıt denetimi 288 kök kapı, imza taraması sıfır.

## C · H4

Kök kapı `KEMGU_ELF_ONBELLEK=1 make -j1 calistir_x86_masaustu_temel`.
Uzun koşu aynı komutta `H4_N=3` ile elle başlar. Her iki koşuda da aynı x86_64
TCG konuğunda altı uygulama açılır, içerik PSF ve PNG pikselleriyle doğrulanır.
Görüntüleyici kapanınca Dosyalar hâlâ açık, diğerlerinde ana penceredeyiz.
Masaüstü kapanınca fiziksel sayfa haritası başlangıca bire bir dönmeli.
Kabuk her ELF için bir ısınma turu yapar. İlk kullanımda 32 baytlık tek seferlik
kalıcı artış görüldü. Sonra her çağrıda çıktı ve başarılı süreç çıkışı aranır.

H4 sütun sırası uygulama, tur, çekirdekte canlı bayt, geçici blokların toplam
boyu, kalıcı bölgenin kullanılan baytı, boş sayfa, açık FD, kullanıcı yığını ve
geçici bloklar hariç canlı çekirdek baytı. QMP durduğunda boş listeyi ve
kabuk_tur_bolge zincirini dolaşır, tahsis başlığını da sayar. Geçici alan
1 MiB altında kalmalı. Kabuk 512 KiB eşiğinden sonra onu sıfırlar.
N ve 4N farkı net, kalıcı, kullanıcı, boş sayfa ve FD için tam sıfır olmalı.
Sayfalar hem bitmap hem konuk sayacından okunur. Tüm tur sonlarında önceki
H6 yığın üst sınırı ve piksel denetimleri de sürer.

- Kısa 69 sn. İlk turda kullanıcı penceresi tahsisleri farklı olduğundan H4
  karşılaştırması bir masaüstü ısınmasından sonra. Terminal'in iki gerçek
  kaydında altı alanı ayrı ayrı 1 artırma sabotajı 6/6 kırmızı.
- İlk uzun koşu 158 sn. 3 ve 12 tur karşılaştırıldı. 90.516 boş sayfa,
  kapanınca 94.110. FD 0. Geçici bloklar 524.672 bayttan 65.584'e indi.
  Net çekirdek masaüstünde 7.834.400, kabukta 7.801.600 bayt.
- Kısa kabuk echo, hesapla, kedi ve saat. Uzunda ayrıca hesap, tablo, degistir,
  alanla, wc, say, head, tail, grep, sort, uniq, bul ve kes. Bu liste bütün
  ELF'leri kapsamaz. Oyunlar ve kalan kabuk programları için aşağıdaki
  H4 ek ölçümüne bakın.
- `make test_secili TABAN=48af8c71` beş hedef seçti. PXE kâhini aynı anda
  üç QEMU açtığından alt çağrı durduruldu. Kayıt geçti. Seçici örneklerinin
  önkoşulu üretilen iki tablonun bayat olduğunu bildirdi. Kapanışta yenilenecek.

Son H4 koşusu (masaüstünde de ısınma turu) 152 sn, 6 + 17 çift örnek
başarılı. Kilit testinde PPM dosyası sonraki ölçümle değiştiğinden maskeli
örnek artık geri tuşundan önce saklanıyor. `dalga43-kilit` ve RAMFB tekrar geçti.

## D · H5

`make calistir_x86_bozuk_dosya` altında tek TCG konuğu, ağ yok. Geçici
GPT diski yalnız build altında. `tests/drivers/uart/bozuk86.py` korpusu
üretir, `docs/drivers/codex86_bozuk.tsv` beklenen mesaj ve çıkış kodudur.
14 biçim × 4 hata ve her biri için sağlam örnek. PNG genişliği değiştirilince
CRC, TAR boyu değiştirilince sağlama yeniden hesaplanır. TXT ve HTML'de
kesik UTF-8, NUL ve 65.537 bayt, CSV'de kapanmayan veya yersiz tırnak ve
65.537 bayt kullanılır. Başlıksız metin için uydurma ikili başlık yok.
Kayıt ayarları CFG ve KEMOT41 oturum DAT yedeğini kapsar.

- Etkin ayarı değiştirmeyen yönetici komutları `ayarlar denetle /ev/sistem.cfg`
  ve `ayarlar denetle /ev/oturum.dat`. Mevcut ayar ve oturum çözücüleri
  çağrılır. Açılıştaki varsayılan ayara dönüş davranışı değişmedi.
- Sağlam görüntüler ve metin için tuş bekleme durumu görülmeden çıkış tuşu
  gönderilmez. Kod 0 şart. Sağlam WAV bir sessiz çerçeve, ses aygıtsız
  konukta çözücüden geçerek AC97 yok hatası verir. Bozuk WAV yalnız biçim
  hatası vermeli. Gzip'in sağlam çıktısı /ev'den tekrar okunur.
- Her bozuk örnekte tek satır, uygulama varsa süreç çıkışı, hemen ardından
  `echo $?`, `sistem durum`, QMP ve H4 kaynak denetimi. Ayrı ARM64 KVM
  testinde bozuk PNG'nin hata satırı ve aynı pencerede sonraki PNG'nin tüm
  pikselleri geçti. `make calistir_arm_masa_eslik` RAMFB süresi 2,96 sn.
- Sabotaj için build içinde boş resim hatası sonrası çıkış 2 yerine 0 yapıldı.
  Yeniden derlenmiş ELF, aynı iletiye karşın bos.png pid=4 aşamasında reddedildi.
- `make test_secili TABAN=687ea412` tam takıma genişledi. Paralel koşum eki
  gereği başlatılmadı. İmza taraması sıfır, kapı kayıt denetimi 289 kök kapı.
- Kök H5 kapısı 49 sn geçti. Tüm kapanışlarda net çekirdek 1.590.240,
  kalıcı 1.211.184 bayt, boş sayfa 112.899, FD 0.

## E · Teslim

- `git fetch origin` ve `git merge origin/main` (6c3583d0, zaten güncel).
  Dalga 84 #537 açık olduğu için `git merge origin/codex/dalga84` (1abd49e8).
  Makefile çakışmasında iki dalın satırları korundu. 84'e göre yalnız 86
  include satırı eklendi. Seçici haritasındaki eski şemsiye yerine
  dalga43_masaustu.py ile aynı iki kök hedef kaydedildi.
- `make uretilenler_yenile` bir kez, iki tablo ayrı commit ddbfda4d.
  `make -j2 calistir_kapi_kayit calistir_uretilenler calistir_kapi_secici calistir_chatgpt_kopru`
  99 sn geçti. Kayıt 819 farklı kapı ve 103 gerekçeli istisna, 60 türev
  güncel, köprü kart ve 319 test. `make -j1 -f Makefile -f tests/drivers/Makefile.drivers lint`
  geçti. `git diff --check origin/main` temiz. 156 yol, görev 86 kapsamı
  dışında yol yok. İki görev dosyasının içeriği korundu.
- A karşılaştırması yalnız imza değişikliklerini ölçer. B ve D'de bilinçli
  ürün değişiklikleri yapıldığı için teslim ikilileri A tabanıyla eşit sayılmaz.

- Birleşimden sonra H4 kısa kapısı tekrar geçti, 75 sn. 94.109 → 90.515 → 94.109 boş sayfa.

## Son tam takım

24.12 paralel koşum eki uyarınca çalıştırılmadı. Entegrasyonda Claude
koşacak. Bu dalda test_tumu, test_surucu_genis ve test_dayaniklilik sonuçları
yok. Seçici genişlemeleri yukarıda ayrı ayrı kaydedildi.

## Ek havuz · G73

`KEMGU_KESINTI_SAYAC=1 make -j1 calistir_x86_bolum_kesinti` ardından
aynı sayaçla `make test_secili TABAN=32937de5` geçti. Seçici yalnız bu
kapıyı seçti. İki koşuda da x86_64 TCG, tek sıra denetimi ve iki tohumda
toplam 20 kesinti, kurtarmalar dahil 41 açılış. Tohum 80 için yayın
öncesi/sonrası 3/7, 81 için 4/6. 11 grupta 22 FLUSH. Yanıt kilitliyken
tamamlanan yazma 1, FLUSH 0.

Önceki döngü kilidi 50 ms aralıklı seri okumalar arasında denetliyordu.
Yeni kâhin seri soketini ve NBD sunucusunun bildirimini birlikte bekliyor.
Sunucu kilit anını monotonic ile damgalıyor. 21 istekte komuttan kilide
ortanca 68,80 ms, kilitten uyanmaya 53 µs. Yapay 512 KiB seri yükü eksiksiz
alındı. Yalnız seri veri verildiğinde kilit denetimi kırmızı.

| Ölçüm | Önce | Sonra |
|---|---:|---:|
| İlk açılış ortancası, 20 örnek | 566 ms | 578 ms |
| Kurtarma açılışı ortancası, 20 örnek | 626 ms | 570 ms |
| Derleme dahil geçen süre | 52,86 sn | 21,04 sn |

Derleme önbelleği ve makine yükü değişti. Toplam süre farkı yalnız
bildirimle açıklanamaz. 50 ms'lik yoklamanın 21 örnekteki nominal ek
beklemesi, hiç örtüşme olmasa bile yaklaşık 1,05 sn ile sınırlı.
Bu konakta x86_64 için yalnız TCG var. Tanımlı yerel koşucuya iki SSH
bağlantısı da zaman aşımına uğradı. G73'teki 83 sn KVM ve 13 sn TCG
farkının nedeni doğrulanamadı. Aynı komut x86_64 KVM'de koşulduğunda
açılış, kilit, bildirim, QMP sayaçları ve sync ayrı ayrı karşılaştırılabilir.

## Ek havuz · ölçüm yöntemi

En uzun beşi saptamak için `tools/kosucu/sureler.tsv` yerel sütunu azalan
sırada alındı. Yalnız bu dalın kök Makefile'ında halen aynı adla tanımlı
hedefler sayıldı. Eski birleşik ekran/fare/bölüm ve dosyalar/gezgin adları
artık tanımlı değil. Sıralama için tam takım çalıştırılmadı.

Her hedef `KEMGU_ELF_ONBELLEK=1 make -j1 D84_ARM_HAZIR=1 <hedef>`
ile ölçüldü. Hazır ARM çekirdeği bu dalda derlendi. İki sıra eşzamanlı
çalıştı. Hazırlık ve konuk süreleri geçen süreye dahil. Birinci koşuda
ELF önbelleğinde eksik girdiler de derlendi. İkinci koşuda yeniden
kullanılabildikleri için toplam süre farkı tek başına hızlanma kanıtı değil.

Ölçüm için build altında geçici bir Python sitecustomize modülü ile
`time.sleep` çağrısının doğrudan çağıranı tests/qemu altındaysa başlangıç
ve bitiş `monotonic_ns()` ile kaydedildi. Aynı anda uyuyan iş parçacıkları
çift sayılmasın diye aralıkların birleşimi alındı. Pay = birleşim süresi /
make süresi. Bu ölçüme derleyici alt süreçlerinde bekleme, QMP çağrısının
kendisi, başka bir süreçteki uyku veya önceden var olan soket select süreleri
girmez. Yeni dosya bildirimi beklemeleri ayrıca ölçüldü.

Süreler saniye. Adlarda `calistir_` öneki atlandı. Her satırda iki koşu
da geçti. Son sütun yeni dosya bildirimi beklemelerinin birleşimi.

| Kapı | Önce toplam | Uyku | Pay | Sonra toplam | Uyku | Pay | Olay |
|---|---:|---:|---:|---:|---:|---:|---:|
| bm_x86_kabuk_tahliye | 538,06 | 137,16 | %25,49 | 176,40 | 70,67 | %40,06 | 21,63 |
| kem_os_arm_ag | 525,15 | 75,98 | %14,47 | 508,29 | 0,34 | %0,07 | 67,05 |
| bm_x86_duzenle | 255,53 | 179,13 | %70,10 | 235,55 | 108,01 | %45,85 | 57,85 |
| bm_x86_uefi_kabuk | 254,68 | 182,19 | %71,54 | 210,34 | 41,94 | %19,94 | 110,48 |
| bm_x86_klavye16 | 255,09 | 207,51 | %81,35 | 255,69 | 53,50 | %20,92 | 157,81 |

Klavye testinde süreçte Enter bırakma sonrası hesap ELF'inin dönüşünü
beklemek gerekiyor. Uyku azaldı, geçen süre azalmadı. Tahliyede uyku
saniyesi azalırken derleme süresinin kısalmasıyla pay arttı. ARM64'te
170.610 bildirim beklemesi yapıldı, bunların 42'si olay gelmeden döndü.
Bu değer konuk seri yazma sayısı değildir. İşlemci maliyeti ölçülmedi.

Linux'ta QMP soketinin dizin oluşturma olayı ve UART dosyasının yazma
olayı inotify ile izleniyor. Önce izle, sonra oku. Yalnız durum koşulu
sağlanınca geç. Süre aşımı ve süreç çıkışı suskun UART'ta en geç 250 ms
aralıkla yeniden incelenir. İzlenemeyen yolda ve diğer platformlarda
önceki sınırlı yoklama sürer. Yalın USB harflerinde ilk konuk HID raporu
gelince bırakılır, iki rapor ve önceki duruma dönüş aranır. UEFI USB
deneyi her basma ve bırakmada iki saat tıkı yerine gerçek HID sayacını
okur. PS/2, değiştiriciler, özel tuşlar ve doğruluğu ölçen boşta
gözlem süreleri korundu. QMP bellek sayacının kendisi yoklamalıdır.

`python3 -B tests/qemu/yuklu_kahin_test.py` 3/3. Ayrı yazılan A, B ve C
tamamlanana dek iki bildirim okunmalı. Son baytın D olması ve D'nin
hiç gelmemesi ayrı hata verdi. build altındaki kopyada inotify kapatılınca
uyku tuzağı, poll tümüyle atlanınca sıfır bildirim sayısı kırmızı.
Ayrı soket deneyinde ilk bağlantı denemesinden sonra QMP soketi oluşturuldu,
uykusuz bağlantı ve yanıt geçti. Hatalı 100 çağrıdan sonra açık tanıtıcı
sayısı değişmedi. `make test_secili TABAN=2cdb587c` tam takıma genişlediği
için alt çağrı başlatılmadı.

## C · H4 ek ölçüm ve son birleşim

Kapanışta `git fetch origin` ana dalda #536'yı gösterdi. `git merge origin/main`
147b8ada'yı 2784e475 ile aldı. Dalga 84 yeniden kontrol edildi, zaten
güncel. Derleyici kaynaklarına yerel düzenleme yapılmadı. Yukarıdaki
beş bekleme ölçümü bu son birleşimden öncedir.

İlk uzun komuta ek olarak elle şu komut çalıştırılır.

```sh
H4_N=3 KEMGU_ELF_ONBELLEK=1 python3 -B -u tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/omur86_ek.py
```

Birinci konukta 6 pencere ve 17 kabuk uygulaması, ikincide 34 kabuk
uygulaması var. İkinci konuk ağ kartı olmadan /ev FAT bölümünden açılır.
Aynı H4 ölçümünü kullanır. 74 ELF kaynağının 51'i kabuk uygulaması,
biri masaüstü ve 22'si kendi özel uyaranları olan test yükleri olarak
sınıflandırıldı. Liste dışı kaynak, çift sayım ve atlanan uygulama hatadır.

- Yedi etkileşimli uygulama girdi beklerken konuk süreç tablosunu oku,
  sonra QMP ile kapat. Kelime Avı ve Yılan bu grupta.
- 19 komut arasında bir çocukla asal sayma, PNG dönüştürme, iki fark
  biçimi, dosya kilidi ve kemgu --token bulunuyor. `cevir`, `herbiri`
  ve `tee` doğrudan kabuk yönlendirmesi, çıktı ve `echo $?` ile sınandı.
  Ağsız konukta ping ve teshis hata yolu, yerel dizin eksikken paket
  liste hatası ölçüldü.
- indir, nc, sohbet, ssh, ssh-anahtar, sunucu, tftp ve tls için yalnız
  yardım veya kullanım hatası ölçüldü. Başarılı bağlantı, kimlik
  doğrulama, anahtar üretme ve dosya aktarımında N/4N kanıtı yok.
- Bu ek çalışmada ELF derlemesi, ana dal güncellemesinden gelen konak
  derleyicisinin yeniden bağlanmasından önce başladı. Seçicinin kısa H4
  ve H5 kontrolleri yeniden oluşturulan derleyiciyi kullandı.

### Sonuçlar · 24.12 TSİ

- Ek ömür komutu derleme dahil 463 sn geçti. Isınmadan sonra 3. ve 12.
  turlarda 34 çift ölçüm. 68 kaydın tümünde net 1.721.648, kalıcı
  1.211.648 bayt, 112.899 boş sayfa, açık tanıtıcı ve kullanıcı yığını
  sıfır. İki ayrı konuktaki 51 programın tümünde ölçülen kapanışlar
  arasında artış yok.
- `KEMGU_ELF_ONBELLEK=1 make test_secili TABAN=2784e475` yerel tek iş
  sarmalayıcısıyla 392 sn geçti. Kayıt, seçici, H5 ve kısa H4. Yeniden
  derleme bu süreye dahil. H5 14 sağlam ve 56 bozuk dosya, fark sıfır.
  Kısa H4 boş sayfa 94.109 → 90.515 → 94.109, süreç kapanınca kullanıcı
  yığını sıfır. `make -j1 calistir_arm_masa_eslik` ARM64 çekirdeğini
  yeniden derleyerek 41 sn geçti, RAMFB kısmı KVM ile 2,05 sn.
- Bağlama sırasında erken başlatılan lint geçici olarak çalıştırılamayan
  build/kemgu nedeniyle durdu. Bağlama bitince cmp ile iki konak ikilisi
  eşit. Lint ve imza kapısı tekrar geçti. Kayıt, türevler, seçici ve
  ChatGPT köprüsü son birleşimden sonra 137 sn geçti. 319 test, 60 güncel
  türev. Son fetch ve iki merge güncel. PR farkında 168 yol, kapsam dışı
  sıfır. 16 yasak yol örneği reddedildi.
- Son ayrı kısa H4 ölçümü 57 sn geçti. Hazır ELF önbelleğiyle kök kapı
  90 sn sınırı içinde kaldı.
