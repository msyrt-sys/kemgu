# Dalga 34 ilerleme kaydı

Dal `codex/dalga34`, görev başlangıcı `a1b6665a`. QEMU kâhinleri
kendilerine ait çalışma dizinleri ve yerel ağ uçları kullanır.

## 1. HTTP istemcisinde gzip ve parçalı aktarım

- `indir` gzip ister ve hem sabit uzunluklu hem parçalı gzip gövdesini
  açar. Gzip CRC ve boyut doğrulaması hedef yazılmadan tamamlanır.
  Sıkıştırılmış ve açılmış gövdeler için 2 MiB ayrı sınır kullanılır.
- Python HTTP kâhini 760 baytlık gzip gövdesinden iki yolla aynı
  84.929 baytın FAT32'ye yazıldığını doğruladı. Bozuk CRC mevcut
  dosyayı korudu. Desteklenmeyen kod bir dosya oluşturmadı.
- İki derleyicide hedefli QEMU ve HTTP regresyon kapısı geçti.
  Regresyon 8 MiB parçalı aktarımı, bağlantı kullanımını ve
  zaman aşımını da doğruladı. Kayıtlar `build/d34-1-qemu.log` ve
  `build/d34-1-qemu-tam.log`.
- Gzip dalı devre dışı bırakıldığında iki konuk da 84.929 yerine
  760 bayt bildirdi ve kâhin kırmızıya döndü. Kaynak geri alındı.
  Kayıt `build/d34-1-sabotaj.log`.
- ChatGPT köprüsü 208/208 ve T045 990 dosyada sıfır ihlal. Sürücü lint
  geçti. Kayıtlar `build/d34-1-kapilar.log` ve `build/d34-1-lint.log`.

## 2. HTTP sunucusunda gzip

- Statik dosya yanıtı `Accept-Encoding` ile gzip seçiyor. Açık
  `gzip;q=0` tercihi jokeri geçersiz kılar. Statik yanıtlar
  `Vary: Accept-Encoding` taşır.
- Her iki QEMU konuğunda konak `curl --compressed` ve Python gzip
  aynı 84.929 baytı doğruladı. Boş ve 120 KiB sınırını aşan dosya,
  joker, kimlik kodlaması ve bağlantı tekrar kullanımı da geçti.
  Kayıtlar `build/d34-2-qemu.log` ve `build/d34-2-birim.log`.
- Gzip seçimi kapatılınca iki derleyicide de kâhin eksik
  `Content-Encoding` alanını yakaladı. Kaynak geri alındı.
  Kayıt `build/d34-2-sabotaj.log`.
- T045 990 dosyada sıfır ihlal saydı ve derleme ölçümü 360.612 KiB ile
  375.000 KiB sınırının altında geçti. Kayıt `build/d34-2-olcum.log`.

## 3. HTTP aralıkları ve kaldığı yerden indirme

- Statik dosyalarda sınırlı, açık uçlu ve sonek `Range` istekleri
  `206`, dosya dışı aralık `416` verir. Aralık yanıtı kimlik
  kodlamasıyla gönderilir. Çoklu aralık tam dosya yanıtına düşer.
- `indir --devam` yerel boydan başlar. İçerik aralığını doğrular ve
  ön eki koruyarak sonucu VFS akışıyla yayımlar. Eksik gövde, yanlış
  başlangıç veya isteği karşılamayan tam yanıt hedefi değiştirmez.
- İki QEMU konuğunda Python hem sunucunun dilimini hem istemcinin
  FAT32 sonucunu bayt bayt karşılaştırdı. Geçerli 416 ile tamamlanmış
  dosyaya ikinci çağrı da geçti. Kayıt `build/d34-3-qemu.log`.
- Sunucunun okuma konumu bir bayt ileri alınınca iki kâhin de ilk
  206 gövdesini reddetti. Kaynak geri alındı. Kayıt
  `build/d34-3-sabotaj.log`.
- Birim kapısı, T045 ve derleme ölçümü geçti. Öz derleyici RSS
  360.612 KiB. Kayıtlar `build/d34-3-birim.log` ve
  `build/d34-3-olcum.log`.

## 4. GIF görüntüleme

- `goster`, GIF87a ve GIF89a dosyalarının ilk karesini görüntüler.
  Genel ve yerel palet, saydamlık, dört geçişli dosyalar ve LZW kod
  genişliği geçişleri desteklenir.
- Pillow'un ürettiği üç dosya iki QEMU konuğunda GOP ekran
  dökümüyle bayt bayt karşılaştırıldı. Kısa dosya reddedildi.
  İki derleyicili birim testi ve T045 de geçti. Kayıtlar
  `build/d34-4-qemu.log`, `build/d34-4-birim.log` ve
  `build/d34-4-t045.log`.
- Paletin kırmızı ve mavi bileşenleri yer değiştirince iki kâhin de
  ilk ekran karesini reddetti. Kaynak geri alındı. Kayıt
  `build/d34-4-sabotaj.log`.

## 5. Temel JPEG görüntüleme

- `goster` tek taramalı 8 bit temel JPEG açıyor. Huffman, sabit noktalı
  ters DCT, gri ton, 4:4:4 ve 4:2:0 desteklenir. Yeniden başlatma
  işaretçileri DC kestirimini sıfırlar.
- İki QEMU konuğunda Pillow referansına göre kanal başına en büyük
  fark 4:4:4 için 2, 4:2:0 için 3, gri için 1. En büyük ortalama 0,105.
  Kâhin eşiği tepe 4 ve ortalama 0,2. Kısa dosya reddedildi.
  Kayıtlar `build/d34-5-qemu.log` ve `build/d34-5-qemu-geri.log`.
- Kırmızı ve mavi kanallar değiştirildiğinde iki kâhin de ilk
  4:4:4 görüntüyü reddetti. Kaynak geri alındı. Birim ve lint
  kapıları geçti. Kayıtlar `build/d34-5-sabotaj.log`,
  `build/d34-5-birim.log` ve `build/d34-5-lint.log`.

## Ara tam takım 5

- `make -k -j10 --output-sync=target test_tumu_olcum` `158a5594`
  üzerinde 25 dk 35 sn sürdü. 241 kapının tamamı geçti. T045 995 dosyada
  sıfır ihlal saydı. Derleme belleği kapısı geçti.
- Disk denetimi yeni geçici dizin bulmadı. Bilinçli sabotajlardan kalan
  15 dizin nedeniyle takım komutu `rc=2` döndü. Tanılar
  `build/d34-tani/ara5/` altına taşındı. Disk denetimi yeniden
  ölçüldüğünde sıfır geçici dizinle geçti. İlk koşumun ham kayıtları
  `build/d34-ara5.log`, `build/d34-ara5-zaman.tsv` ve
  `build/d34-ara5-zaman_raporu.txt`.
- `911404f3` üzerindeki tekrar 36 dk 25 sn sürdü. 241 kapıdan yalnız
  `calistir_bm_x86_cok_surec_arka` kırmızıydı. Konuk tablosu
  `hazir` bildirirken kâhin `uyuyor` bekledi. Açılış süresi kapısı
  yüklü ölçümden sonra iki konukta da yeniden ölçüp geçti.
  Ham kayıtlar `build/d34-ara5-geri.log` ve
  `build/d34-ara5-geri-zaman_raporu.txt`. Başarısız kapının tanı
  dizinleri `build/d34-tani/ara5-geri/` altında.
- Süreç kâhini QMP üzerinden hedef PID'nin uykuya geçtiğini bekliyor.
  Mevcut `ps -kaynak` alan ve çıkış kodu denetimleri aynı ölçümü sürdürür.
- Kırmızı kapı düzeltmeden sonra yalıtık olarak üç kez iki derleyiciyle
  geçti. Her tekrar `rc=0`; tanılar arşivlendikten sonra disk denetiminde
  sıfır geçici dizin kaldı. Kayıtlar `build/d34-ara5-uyku-{1,2,3}.log`.

## 6. Tee, herbiri, sirala ve tekil

- `tee` dosyaları ve standart çıktıyı aynı baytlarla besler.
  `herbiri -n` sözcükleri gruplandırıp argüman olarak ELF'ye geçirir.
  `sirala -u` anahtar eşitse ilk girdiyi korur. `tekil -d` yalnız
  bitişik tekrar gruplarını birer kez çıkarır.
- GNU tee, xargs, sort ve uniq iki QEMU konuğunun FAT32 çıktısıyla
  karşılaştırıldı. Geçersiz grup boyu, kapanmayan tırnak ve yazılamayan
  hedef de sınandı. Kayıt `build/d34-6-qemu.log`.
- `sort -u` tekrar süzgeci kaldırılınca iki kâhin de `sirali.txt`
  dosyasındaki ek satırları yakaladı. Kaynak geri alındı.
  Kayıt `build/d34-6-sabotaj.log`.
- Kılavuz, yardım, T045 ve derleme ölçümü geçti. Öz derleyici
  360.772 KiB. Kayıtlar `build/d34-6-lint.log` ve
  `build/d34-6-olcum.log`.

## 7. Satır içi değiştirme

- `degistir` mevcut regex motoruyla tek veya tüm eşleşmeleri
  değiştirir. Satır aralığı, farklı ayıraç, bütün eşleşme için `&`
  ve `-f` ifade dosyası desteklenir.
- GNU sed ile dört örneğin baytları iki QEMU konuğunda karşılaştırıldı.
  Ters aralık reddedildi. Birim ve lint kapıları geçti. Kayıtlar
  `build/d34-7-qemu.log`, `build/d34-7-birim.log` ve `build/d34-7-lint.log`.
- Genel değiştirme kapatılınca iki kâhin de eksik değiştirmeyi yakaladı.
  Kaynak geri alındı. Kayıt `build/d34-7-sabotaj.log`.

## 8. Alan işlemcisi

- `alanla` tek alanı yazdırır ya da bir sütunu toplayıp sonda
  sonucu yazar. Varsayılan boşluk ayrımı, `-F` ve `-f` desteklenir.
- GNU awk ile iki derleyicide dört örnek karşılaştırıldı. Eksik alan,
  boş ve sayısal olmayan değer, ondalık toplam ve geçersiz ifade
  sınandı. Kayıtlar `build/d34-8-qemu.log` ve `build/d34-8-lint.log`.
- Alan numarası bir artırılınca iki kâhin de çıktı farkını yakaladı.
  Kaynak geri alındı. Kayıt `build/d34-8-sabotaj.log`.
- T045 1.001 dosyada sıfır ihlal saydı ve derleme ölçümü
  360.260 KiB ile geçti. Kayıt `build/d34-8-olcum.log`.

## 9. Sistem çağrısı izi

- `iz` seçilen ön plan ELF sürecinin 128 çağrıya kadar adını,
  üç sayısal argümanını ve dönüşünü gösterir. ABI adları syscall
  tablosundan üretilir. Her kayda TSC de yazılır.
- Bilinen yedi çağrı, bilinmeyen numara, hatalı komut ve izlenmeyen
  çalıştırma iki QEMU konuğunda sınandı. Dönüşler sıfırlanınca iki
  kâhin de reddetti. Kaynak geri alındı. Kayıtlar `build/d34-9-qemu.log`
  ve `build/d34-9-sabotaj.log`.
- Lint, T045 ve derleme ölçümü geçti. Öz derleyici 360.408 KiB.
  Kayıtlar `build/d34-9-lint.log` ve `build/d34-9-olcum.log`.

## 10. Çekirdek günlüğü

- x86 halkasında konsol baytları iki düzey biti taşır. `gunluk`
  açılış ölçümlerini ve sürücü iletilerini seçilen en düşük düzeyden
  itibaren listeler. Süreçlerin normal çıktısı bir düzey taşımaz.
- İki QEMU konuğu açılış, ağ aygıtının yokluğu, hatalı filtre ve
  sahte önek vakalarını doğruladı. Düzey süzgeci kaldırılınca iki
  kâhin de uyarı görünümündeki bilgi kayıtlarını yakaladı. Kaynak geri
  alındı. Kayıtlar `build/d34-10-qemu.log` ve `build/d34-10-sabotaj.log`.
- Mevcut `log` kapısı iki derleyicide halka sarımını, 296 düşen
  satırı ve kaydedilen 8.183 baytı doğruladı. Lint, T045 ve
  derleme ölçümü geçti. Kayıtlar `build/d34-10-lint.log` ve
  `build/d34-10-olcum.log`.

## Ara tam takım 10

- `make -k -j10 --output-sync=target test_tumu_olcum` (`448a5bd3`),
  21 dk 24 sn, `rc=2`. Süreç bileşeni olmadan birleştirilen x86
  çekirdeklerinde izleyici iki süreç sembolüne erişiyordu. İlk
  koşumun raporunda 240 kapı vardı. Ham kayıtlar `build/d34-ara10.log`
  ve `build/d34-ara10-zaman_raporu.txt`.
- Süreç alanlarının adreslerini yalnız kabuk iz başlatırken bağlar.
  SMP'nin ayrı syscall yolu da aynı kayıt biçimini kullanır.
  Yalıtık hazırlıkta tip kapısı 392/417 geçti, 25 muaf ve sıfır kırmızı
  vardı. UEFI ve iki iz kâhini doğrulandı. Tanılar arşivlendikten sonra
  disk sayacı tekrar sıfırdı.
- `a91d659d` üzerinde aynı tam takım 27 dk 53 sn, `rc=2`.
  240 kapıdan 239'u geçti. ARM SMP TCG/8 vCPU ölçümünde konak
  çekişmesi 0,99 idi ve 600 saniye içinde sessizlik sağlanamadı.
  Tek kırmızı kapı `calistir_arm_smp` oldu. T045 sıfır ihlal,
  derleme ölçümü ve disk denetimi temizdi. Tam kayıtlar
  `build/d34-ara10-geri.log` ve `build/d34-ara10-geri-zaman_raporu.txt`.
- Tam takım bittikten sonra `make calistir_arm_smp` tek başına
  üç defa çalıştırıldı. Üçü de `rc=0` ve TCG/GICv2, TCG/GICv3,
  KVM/GICv3 matrisi yeşil. Kayıtlar `build/d34-ara10-arm-smp-{1,2,3}.log`.

## 11. Masaüstü sistem izleyicisi

- `baslat masaustu izleyici` CPU, yönetilen bellek ve ağ etkinliğini
  son 60 saniyelik sütunlarda çizer. CPU sayacı x86 BSP ve AP'lerin
  sayaçlarını toplar. Ağ ölçeği 1 MiB/s'dir.
- Bağımsız QEMU ekran kâhini önce boşta bellek grafiğini, sonra
  kullanıcı yükü ve yerel HTTP aktarımıyla üç grafiği ölçtü. Geçersiz
  masaüstü kipi reddedildi. Örnekleme birim testi halka sarımını sınadı.
- Ağ ölçümü sıfırlanınca iki ekran kâhini yükte ağ sütunu bulamadı.
  Kaynak geri alındı. Kayıtlar `build/d34-11-qemu.log`,
  `build/d34-11-birim.log` ve `build/d34-11-hazir-sabotaj.log`.

## 12. Hesap tablosu

- `tablo --hesapla` hücre başvurularını, iki hücre toplamını ve
  dikdörtgen `TOPLA` aralığını değerlendirir. Döngü, dosya dışı
  başvuru ve taşan sayılar ayrı hata verir.
- `--kaydet` formülleri tutar. Python Decimal ve csv iki QEMU
  konuğunda hesaplanan değerleri ve tırnaklı CSV gidiş dönüşünü
  doğruladı. Döngülü dosya hedef oluşturmadı.
- TOPLA'nın son satırı atlanınca iki kâhin de farklı toplamı gördü.
  Kaynak geri alındı. Kayıtlar `build/d34-12-qemu.log` ve
  `build/d34-12-hazir-sabotaj.log`.

## 13. Kelime avı

- `kelime_avi` tohuma göre dört özgün kelimeyi 10×10 ızgaraya
  yerleştirir. Oklar ve boşlukla iki uç seçilir. Aynı kelime
  tekrar seçilince puan artmaz.
- İki QEMU konuğunda PSF kâhini 100 glifi okudu, iki tohumun
  farklılık ve bir tohumun tekrarlanabilirliğini doğruladı. QMP
  ile hatalı seçim, doğru seçim, ters tekrar ve çıkış sınandı.
- Puan artışı kaldırılınca iki kâhin beklenen 5 puanı göremedi.
  Kaynak geri alındı. Kayıtlar `build/d34-13-qemu.log` ve
  `build/d34-13-hazir-sabotaj.log`.

## 14. ARM HTTP

- ARM64 `indir` sabit veya parçalı gzip yanıtını açar.
  `--devam` aralık bilgisiyle 206 ve tamamlanmış dosya için 416
  yanıtını doğrular. Girdi ve çıktı 64 KiB ile sınırlıdır.
- ARM64 `sunucu http` tek bağlantıda statik dosya, gzip ve
  byte range sunar. Python istemci ve bağımsız FAT okuyucusu
  bozuk CRC, aralık başlangıcı ve eksik dosyayı sınadı.
  Curl sıkıştırılmış yanıtı açtı.
- Aralık kodu 200 yapılınca iki QEMU konuğunda kâhin 206 denetimini
  reddetti. Kaynak geri alındı. Kayıtlar `build/d34-14-qemu.log`
  ve `build/d34-14-hazir-sabotaj.log`.

## 15. ARM görüntü ve sistem izleyicisi

- ARM RAMFB'de GIF87a, animasyonun ilk GIF89a karesi ve temel
  JPEG görüntülenir. İki derleyicide GIF piksel farkı sıfırdı.
  JPEG tepe farkı 2/3/1, en yüksek ortalama 0,105'ti.
- `baslat masaustu izleyici` ARM'da etkin CPU süresini, çekirdek
  heap doluluğunu ve ağ baytlarını çizer. Kâhin iki konukta
  gerçek yerel VirtIO ağında 80 UDP yankısını ve grafik artışını
  ölçtü. Kısa medya ile RAMFB'siz açılış da sınandı.
- Pikselin mavi kanalı ters çevrilince iki RAMFB kâhini ilk GIF
  görüntüsünü reddetti. Kaynak geri alındı. Kayıtlar
  `build/d34-15-qemu.log` ve `build/d34-15-hazir-sabotaj.log`.
- İlk C konuğunda UDP yükü ağ grafiğine yansıdı ve CPU rengi
  piksel ölçeğinin altında kaldı. Kâhin 40 bağımsız tablet
  hareketini RAMFB'de doğrulayarak CPU yükünü de üretti.
  Düzeltilen kapı art arda üç kez iki derleyicide geçti.
  Kayıtlar `build/d34-15-qemu-ilk.log` ve `build/d34-15-qemu-{1,2,3}.log`.

## Ara tam takım 15

- `make -k -j10 --output-sync=target test_tumu_olcum` `1558109e`
  üzerinde 19 dk 53 sn sürdü ve `rc=2` döndü.
  240 kapıdan 239'i geçti. Tek kırmızı `calistir_bm_x86_tcp_kayip`
  öz derleyici turuydu. ARM SMP, T045 ve derleme ölçümü geçti.
  Ham kayıtlar `build/d34-ara15.log`, `build/d34-ara15-zaman.tsv`
  ve `build/d34-ara15-zaman_raporu.txt`.
- QEMU tel kaydı 8, 16 ve 32 saniyelik yeniden iletim aralıkları
  gösterdi. TCP geri çekilme tavanı 60 saniye, kâhinin ilerleme
  zaman aşımı 35 saniyeydi. Kâhin 65 saniyelik aralığı kullanır.
  600 saniyelik toplam süre sınırıyla iki yönün pcap ve SHA-256
  denetimleri de çalışmaya devam eder. Tanı arşivi
  `build/d34-tani/d34-ara15/` altında.
- `make calistir_bm_x86_tcp_kayip` düzeltme sonrası art arda
  üç kez iki derleyicide geçti. Kayıtlar
  `build/d34-ara15-tcp-{1,2,3}.log`. Disk sayacı sıfır geçici dizin.

## 16. Kullanıcı kılavuzu

- Yeni komutların yardım ve kılavuzu, görüntü örnekleri ve ARM
  platform ayrımları doğrulandı. Dalga 34 kapıları tek hedefte
  toplandı. İz adları modülünün özeti çekirdek önbelleği
  girdisinde yer alıyor.
- Kılavuz doğrulayıcısı, örnekteki `renk420.jpg` adını
  `renk421.jpg` yapan kopyayı reddetti. Kayıtlar
  `build/d34-16-lint.log`, `build/d34-16-kapilar.log` ve
  `build/d34-16-sabotaj.log`.

## 17. Teslim doğrulaması

- Sabotaj envanterindeki 17 bölüm sırası denetlendi. 13. bölümü
  çıkaran geçici kopya reddedildi. Kayıt `build/d34-17-sabotaj.log`.
- İlk teslim çifti için `a1316eaf` üzerindeki birinci tam takım
  19 dk 54 sn, 240 kapı ve `rc=0` ile tamamlandı. İkinci koşum
  27 dk 21 sn, 239/240 kapı ve `rc=2` döndürdü.
  ARM SMP TCG/GICv2 4 vCPU konuk ölçümü, konak çekişmesi
  0,97 iken 62,7 Hz'e düştü. 600 saniyede sessizlik sağlanamadı.
  Kayıtlar `build/d34-17-a.log` ve `build/d34-17-b.log`.
- `make calistir_arm_smp` tek başına üç kez geçti. TCG tekrarının
  sessizlik aralığı 30 dakikaya çıkarıldı. Kâhin 75–125 Hz
  ölçümünü ve DTB/QMP/seri tutarlılığını denetliyor. Kayıtlar
  `build/d34-17-arm-smp-{1,2,3}.log`.
- Teslim tam takımı 1, `8b27665b` üzerinde 19 dk 18 sn, `rc=0`.
  240 kapı, T045, derleme ve disk denetimi geçti.
  Kayıtlar `build/d34-17-c.log` ve `build/d34-17-c-zaman_raporu.txt`.
- Teslim tam takımı 2, `8b27665b` üzerinde 19 dk 20 sn, `rc=0`.
  240 kapı, T045, derleme ve disk denetimi geçti.
  Kayıtlar `build/d34-17-d.log` ve `build/d34-17-d-zaman_raporu.txt`.
- Her iki zaman raporunda `calistir_bm_x86_belge15` için süre uyarısı
  var. Hedef 142 saniye, ölçümler 148,658 ve 148,431 saniye. Kapı
  iki koşumda da geçti.

## Ek 1. PNG dışa aktarma

- `resim kaydet png` kaynak görüntüyü aynı boyutta PNG yazar.
  Pillow iki QEMU konuğunda çok bloklu RGBA PNG, BMP ve ilk GIF
  karesinin çıktı piksellerini doğruladı. Bozuk kaynak reddedildi.
- Kodlayıcı genişliği bir artırıldığında iki Pillow karşılaştırması da
  çıktıyı reddetti. Kaynak geri alındı. Kayıtlar `build/d34-ek1-qemu.log`
  ve `build/d34-ek1-hazir-sabotaj.log`.

## Ek 2. Düzenli ifadede geri başvurular

- `degistir` yedek metinde \1–\9 ile yakalama gruplarını açar.
  İki QEMU konuğunda GNU sed ile üç örnek karşılaştırıldı. Satır başı
  dayanağı, yakalanmayan ve numarası geçersiz gruplar sınandı.
- Tüm geri başvurular birinci gruba sabitlenince iki kâhin de
  değişen çıktıyı reddetti. Kayıtlar `build/d34-ek2-qemu.log` ve
  `build/d34-ek2-hazir-sabotaj.log`.

## Ek 3. Sistem çağrısı süre özeti

- `iz -c` her çağrı türünün sayısını ve çekirdek içinde geçen toplam
  süreyi mikrosaniye olarak verir. İlk 128 kaydın üstündeki kayıplar
  ayrıca gösterilir.
- Tek ve iki vCPU'lu QEMU konuklarında 37 ABI sorgusu, bir yazma
  ve bir çıkış çağrısı iki derleyiciyle ölçüldü. Sayaç artışı
  kaldırılınca 37 yerine 1 okundu. Kayıtlar `build/d34-ek3-qemu.log`,
  `build/d34-ek3-smp.log` ve `build/d34-ek3-hazir-sabotaj.log`.

## Ek 4. Hesap tablosu sütun grafiği

- `tablo --grafik N` hesaplanan sütunu pencerede çizer. İki QEMU
  konuğunda pozitif, negatif ve formüllü sütunların yükseklikleri
  ayrı gözlendi. Geçersiz sütun reddedildi.
- Negatif sütun rengi değiştirildiğinde iki piksel kâhini de
  negatif alanı kaybetti. Kayıtlar `build/d34-ek4-qemu.log` ve
  `build/d34-ek4-hazir-sabotaj.log`.

## Ek 5. İlerlemeli JPEG ölçümü

- Pillow 67×45 piksel, 4:2:0, SOF2 işaretli, 2.616 baytlık ve on
  taramalı bir JPEG yazıp açtı. İki x86_64 QEMU konuğu
  `HATA JPEG ilerlemeli JPEG` ve süreç kodu 2 verdi.
- İlerlemeli çözücü eklenmedi. Kâhin bu tanı genel kare hatasına
  çevrildiğinde iki turda da kırmızı oldu. Ayrıntılar bulgular
  dosyasında. Kayıtlar `build/d34-ek5-qemu.log` ve
  `build/d34-ek5-hazir-sabotaj.log`.

## Ek havuz sonrası doğrulama

- İlk birleşik koşumda x86_64 izleyici iki derleyicide de piksel
  ölçümünü geçti. Öz derleyici konuğunda `izlemeyuk.elf` çıkış
  bildirimi, kapanış kâhininin seri çıktıyı kaydetmesinden sonra geldi.
  Kâhin artık kapanıştan önce bu arka plan yükünün başarılı bitişini
  bekliyor. Kayıt `build/d34-son-hedefli-ilk.log`, tanılar
  `build/d34-tani/son-ilk/` altında.
- Düzeltilen izleyici kapısı iki derleyiciyle üç yalıtık turda geçti.
  Kayıtlar `build/d34-son-izleme-{1,2,3}.log`.
- Birleşik `test_dalga34` yeniden geçti. 17 x86_64 ve iki ARM64
  senaryosu iki derleyiciyle doğrulandı. Beş birim kapısı, lint ve
  QEMU kılavuz kapısı geçti. Kılavuz doğrulayıcısı 138 örnek,
  387 komut satırı ve 120 kâhin saydı. Kayıt `build/d34-son-hedefli.log`.
- `test-drivers`, derleme ölçümü, T045 ve disk denetimi geçti.
  Öz derleyicinin tepe RSS ölçümü 361.572 KiB, T045 sonucu 1.009
  dosyada sıfır ihlal, yeni geçici dizin sayısı sıfır. Kayıtlar
  `build/d34-son-surucu.log`, `build/d34-son-olcum.log` ve
  `build/d34-son-disk.log`.
