# Dalga 80 · H5

## A — Yazma yetkisi

- Taban c5c22bd0, görev 82733395. Başlangıç 19.35 (TSİ). Hazır araçlarla
  build/kemgu, build/codegen ve iki çalışma zamanı nesnesi üretildi.
- [Yazma yolları](codex80_yazma_yollari.md) ve x86 sabit disklerinde
  varsayılan ret. RAM ve USB önceki kurallarla çalışır.
- dogrula.sh yazma_test.kem iki derleyicide 11 kontrol. QEMU blok
  kapısı her ikisinde NVMe, AHCI, USB, 65 kirli sektör ve tam imaj eşitliği.
- Mutasyonlar ayrı ayrı grep -Fc 1. Bir fazla sektör exit 3,
  yanlış port exit 4, DMA izin denetimini kaldırma QEMU'da
  BLOK_HATA DMA izin. Geri alınca iki içerik anahtarı da yeşil.
- Ortak imajın KEMGU türü eklenmiş hali bu aşamada nvme0p4 tanınmadı,
  QMP wr_bytes 0. Bir sonraki aşama için pozitif karşılaştırma tabanı.
- make test_secili TABAN=c5c22bd0, 14 hedef, 9 dk 28,60 sn, rc=0. Kart + 317 test, 300 kök kapı, iki kabul provası, atlama yok.

## B — Bölüm kimliği

- [Biçim ve imaj aracı](codex80_bolum.md). İki başlık ve tablo, tür,
  disk ve bölüm GUID'leri, imza, CRC ve iki uç denetlenir. İzin,
  birinci sektör hariç FAT32 alanına aittir. Araç bağlı dosya, dizin,
  simgesel bağlantı, bozuk GPT ve ikinci eklemeyi reddeder. Blok dosyası
  kipini taklit eden test açma çağrısını da yasaklar.
- İlk dolgu imajında mkfs geometriden 31 sektör kırptı. 1/1 geometriyle
  fsck temiz ve üç boş küme. 4096 bayt biçimi Identify sırasında reddedildi,
  LBA okuması 0. Bu durumda seri ret iletisi zorunlu.
- ortak80.py C ve self, NVMe ve AHCI üzerinde 4/4. Yaz, sil, dolana
  kadar yaz, taşanı reddet, kapat. Her adımda dış SHA-256 aynı.
  fsck.fat 72561/72561 küme. Her derleyicide 12 olumsuz imajın tamamı
  aynı kaldı ve QMP hem yazma isteği hem bayt sayısını 0 ölçtü.
  Soğuk derlemeyle son koşum 158,30 sn.
- dogrula.sh iki derleyicide geçti. Disk GUID, bitiş ve CRC koşullarını
  kaldırma C çalıştırmada sırasıyla 5, 6, 7 döndürdü. Son iki grep 1,
  ilkinde genel yanlış sözcüğü 4 eşleşme verdi.
  Disk GUID mutasyonu tekil ifadeyle tekrarlandı, grep 1, exit 5.
- make test_secili TABAN=98324caf, 12 hedef, 8 dk 48,34 sn, rc=0.
  Kart + 318 test, BELGE15 177 komut, atlama yok.

## C — Kalıcılık

- Yerel Unix soketinde NBD, blkdebug, cache=writeback ve NVMe izinde
  ikinci dosya ile sync için 11 sıralı grup ve 22 FLUSH. İlk FLUSH
  yanıtı tutulurken sonraki yazma gelmedi. Kalıcı kopyaya yalnız
  tamamlanmış FLUSH grupları geçti. QMP flush_operations tek başına
  NVMe komutunu göstermediği için ölçümde kullanılmadı.
- QEMU SIGKILL ve aynı imajdan tekrar açılış, konukta okuma,
  konakta FAT içeriği, fsck.fat ve korunan SHA-256. Kısa kapıda
  C 10/10, self 10/10, toplam 106,96 sn. Uzun koşumda tohumlar
  80 ve 81, C 100/100 (34 farklı konum), self 100/100 (32 farklı
  konum), toplam 377,23 sn. İkisinde de 55 yayın öncesi, 45 sonrası.
  İlk dosya sync sonrasında her seferinde aynıydı.
- Geçici çekirdek kopyasında bd_flush çağrısını çıkarma, grep -c 1.
  Self QEMU 19 yazma kabul etti, son boşaltma 0 kaldı, kâhin kırmızı.
- bolum durum ve kabul tablosu. Donanımsız kabul testleri 4/4.
  İlk seçici eksik komut yardımı buldu. Kılavuz, yardım ve indeks yenilendi.
- make test_secili TABAN=e9b1335f tekrarında 14 hedef, 7 dk 58,90 sn,
  rc=0. BELGE15 her iki derleyicide 178 komut. 1 GiB ve altındaki
  ARM sanal makinelerinde üst bellek alt deneyi beş kez atlandı.

## D — USB girdi

- C ve self, iki QEMU aygıtında 100'er tur ve ilk tahliyeye dek ısınma.
  İki portta her tur U3 ve U0, geri sil tuşu basılıyken çıkarma, eşzamanlı
  fare DMA verisi ve yeniden kurulmuş TRB. Tekrar kodu 14 → 0, indisler
  -1, iki kayıt sıfır, aynı iki yuva ve halka yeniden kullanıldı.
  Üç ardışık durgun örnekte canlı bellek C 1000224 → 1000224,
  self 1065840 → 1065840 bayt, 10 tahliye. 23,57 sn.
- Bileşik yapılandırma, kimlikli fare ve Türkçe Q kayıtları iki
  derleyicide geçti. Kayıtların son 56 baytını temizlememe QEMU'da
  zaman aşımı ve eski TRB adresleriyle, kimlik karşılaştırmasını
  kaldırma C exit 2 ile yakalandı. İki mutasyonda grep -Fc 1.
- make test_secili TABAN=dc768566 ilk denemede USB kapanışını yakaladı.
  Yabancı /ev geçmiş yazmaya çalışınca kapanış kesik FAT yazısı gördü.
  Otomatik /ev günlüğü ve ESP tanısı artık aynı aralık iznini soruyor.
  Yabancı /ev okunabiliyor. USB testinde kapanışa kadar BOLUM RET yasak.
- Düzeltme sonrası aynı seçicide 14 hedeften 13'ü geçti. Kart + 319
  test ve BELGE15 178 komut. USB çıkarma kapısı 240 sn sınırına takıldı
  (rc=124). Yalnız başına da bir derleyici hâlâ kullanıcı programlarını
  hazırlıyordu. Kâhin kendi usbfd.elf dosyasını derliyor. Diğer programlar
  kullanılmıyor. make calistir_x86_usb_cikar_tak SUREC_SENARYO=fd-yalitim
  ile aynı kâhin, iki derleyici ve 16 USB_CIK satırı, rc=0, 40,40 sn.
  Kök tarifte yalnız bu kapının ön derlemesi E'de daraltılacak.

## E — Teslim

- git merge origin/main (98898afc) zaten güncel. Kök Makefile değişikliği
  doğrudan test_tumu seçtiği için önce yeni alt makefile ve bulgularla
  make test_secili TABAN=9637557a çalıştı. Dört hedef, 8 dk 45,71 sn,
  kart + 319, BELGE15 iki kez 178 komut, rc=0.
- Üç yeni kapı kök takıma ve x86 sınıfına eklendi. USB çıkarma
  kâhininin hazırlığı iki genel ELF'e indirildi, usbfd.elf ve 240 sn
  sınırı aynı. Kayıt mutasyonu grep -c 1, üçü de takım dışı bulundu.
  Geri yükleyince 303 kök kapı, gerekçeli 35 dış kapı, 59 güncel
  üretilen dosya, 188 QEMU bellek satırı. Koşucu testleri 56, bir atlama.
- Son çekirdekle üç yeni kapı ve USB çıkarma birlikte 101,36 sn.
  USB 29,86 sn, kesinti 100,50 sn, ortak disk 4 olumlu ve 24 bozuk
  imaj. İki derleyicide de atlama yok.

## Son tam takım

- 22 Aralık 2026, ef0d6fea, git merge origin/main sonrasında yalnız bir
  kez `make -k -j10 --output-sync=target test_tumu_olcum`. Başlangıçta
  geçici dizin 0. Ortak kilit 20.49.03–21.22.00, ölçülen süre 47 dk 42 sn,
  bitiş 22.09.43. 303 kayıtlı kök hedef, 284 zaman kaydı olan kapı.
  rc=2, 6 kırmızı. İkinci tam takım çalıştırılmadı.
- Yeni kapıların üçü de geçti. Ortak disk 73,40 sn, kesinti 44,01 sn,
  USB 31,01 sn. Ham zamanların toplamı 148,43 sn, sınır 480 sn.
- Süre bütçesi uyarısı 35. Çekişme nedeniyle x86 açılışı iki, ARM SMP
  iki ve ARM paralel bir OLCULEMEDI. Atlamalar arasında üst bellek
  deneyi 5 kez (RAM ≤ 1 GiB), C denetiminin reddettiği 5 VirtIO örneği,
  host bağlanamayan 8 MMIO örneği ve iki LLVM koşusunda dörder yabancı
  mimari örneği var. Yeni kapılar atlanmadı. Hata tanısı için 16 geçici
  dizin kaldı. Bütçeler değiştirilmedi.
- Kırmızı hedefler calistir_bm_x86_ramdisk, calistir_bm_x86_ag_pc,
  calistir_kem_os_pc_matris_gpt, calistir_kem_os_pc_matris_mbr,
  calistir_bm_x86_http ve calistir_bm_x86_usb_ag. Eski testler kimliksiz
  iç bölüme yazma izni istemişti. Bağımlı calistir_bm_x86_disk tarifi
  bu nedenle o koşuda başlayamadı.

### Tekil tekrarlar

- Çekirdek ve izin kuralı değişmedi. KEMGU yazma fikstürlerini yalnız
  isteyen senaryolar seçiyor. MBR iç diskinde ret ve aynı SHA-256, GPT
  üzerinde kimlikli bölüme yazma, RAM ve USB pozitifleri ayrı.
- İki PC matrisinde 72/72 hücre, ağ PC'de 16/16, USB ağda 8/8.
  HTTP NVMe ve AHCI 73793 bayt iki derleyicide birebir. Beş kapı yeşil.
- RAM diskinde ilk tekrarda yabancı bölümün rm -r işlemi de beklendiği
  gibi salt okunur yanıtı verdi. Eski özyinelemeli silme engeli izinli
  SATA üzerinde ayrıca sınandı. `make calistir_bm_x86_ramdisk` 9 dk
  32,48 sn, rc=0. Böylece ilk altı kırmızının tamamı ayrı geçti.
- Bağımlı disk tarifinin kendisi `bash test/bm_x86_disk_harness.sh`
  ile 6 dk 42,33 sn, rc=0. İki derleyicide GPT, MBR, iki BOT, 21'er
  SIGKILL, NVMe/AHCI/USB 64 MiB özeti ve fsck. Kapı kaydı, seçici ve
  59 üretilen dosya tekrar doğrulandı. Bu sonuçlar ikinci tam takım
  sonucu değildir.

## Ek 1 — ARM64 virt

- `make calistir_arm_h5_bolum` kök kapıya ve ARM sınıfına bağlandı.
  H5 girişinde VirtIO MMIO, 512 bayt sektör ve aynı iki GPT kopyası ile
  bölüm başlığı zorunlu. Eski ham disk tanı girişleri kapsam dışında.
- TCG, C ve self, iki olumlu ve 24 bozuk imaj. PL011 eşiklerinde dış
  SHA-256 aynı. Her derleyicide altı sınır ve aygıt reddi, QMP sıfır
  yazma, ardından yaz, sil, doldur, fsck ve üç dosyada tam içerik.
  Bozuk imajların tümünde yazma ve bayt sayıları sıfır.
- Son sektörü bir artıran mutasyon birleşik konuk kopyasında grep -Fc 1,
  `H5 SINIR` beklerken `H5 RED H5 izin` verdi. İki derleyicili kapı
  75,85 sn. Kayıt denetiminde 304 kök kapı var.
- `make test_secili TABAN=282be53f` 11 hedef, 9 dk 19,58 sn, rc=0.

## Ek 2 — Dosyalar penceresi

- Sistem ölçümü isteğe bağlı bölüm kayıtları taşıyor. Pencere etiketi
  bağlama yolunu değiştirmiyor. Eski çekirdekler ilk 216 baytı kullanıyor.
- Önce değişiklik olmadan QEMU'da USB ve SATA etiketleri görüldü,
  `KEMGU %2` hücresi bulunamadı. Yeni imajda konak FAT girişlerini
  bağımsız saydı. C ve self ekranındaki glifler birebir doğru, tıklama
  `/diskler/nvme0p1` açtı. Geçici kaynakta yüzdeyi bir artırma grep -Fc 1,
  C ile aynı hücre denetiminde kırmızı.
- `make calistir_x86_ortak_disk` 127,16 sn, rc=0. Son çekirdekte
  kesinti 20/20, 70,85 sn ve USB 100'er tur, 23,59 sn. ARM H5 dahil
  dört ayrı kapının ölçümlerinin toplamı 297,45 sn (sınır 480 sn).
  Günlüklerin derleyici adlarıyla karşılaştırmasında C ve self için
  yukarıdaki farklı kesinti konumları ve canlı bellek sayıları düzeltildi.
- `make test_secili TABAN=dc792a06` 6 hedef, 3 dk 22,12 sn, rc=0.
  Süreç ABI, kullanıcı metni, köprüde 319 test, masaüstü, kesinti ve
  ortak disk geçti. Ana dala göre 75 yol, görevden sonraki fark 49 yol.
  Görev dosyası ve diğer dalganın korunan yolları değişmedi.
- Ek belge denetimi iki bayat kapı haritası buldu. Haritalar yenilendi,
  59 üretilen dosya güncel, 304 kök kapı kayıtlı. Belgeler ve haritalar
  dahil `make test_secili TABAN=dc792a06` son tekrarında 10 hedef,
  3 dk 39,98 sn, rc=0. Tam takım tekrarlanmadı.
