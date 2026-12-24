# Dalga 86 doğrulama günlüğü

Taban 7209d5b1, görev 11af08e1. Çalışma ağacı kc86, ARM64 konak. Paralel koşum eki gereği
en çok dört make işi ve iki QEMU. Seçici alt make'e sabit -j10 geçiriyor. Bu yüzden yerel
bir MAKE sarmalayıcısı seçilen işleri tek tek çalıştırır ve yasak takımları başlamadan keser.
Üretilen tablolar kapanışa kadar yenilenmez.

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
  ELF'leri kapsamaz. Özellikle ağ istemcileri, etkileşimli oyunlar ve test
  yükleri için uygulama başına uzun ömür kanıtı yok.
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
