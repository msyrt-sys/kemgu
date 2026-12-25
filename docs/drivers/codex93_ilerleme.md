# Dalga 93 · İlerleme

Taban `origin/entegre/86-90` (66ae80ac), görev a500e61d. Linux ARM64
üzerinde en çok iki yerel QEMU, en çok dört make işi. 25 Aralık ekine
göre tam takımlar entegrasyonda. Saatler İstanbul saatidir.

## A · H4, H5 ve H6

- 04.05'te ayrı kaynak kopyalarıyla ilk denemeler. Masaüstünün beşinci
  turunda Ayarlar kapanışı eşitlik denetimi durdu. HLT koşulu eklenince
  kısa prova 24 tur ve 62,426 saniye, 94.141 boş çerçevenin tümü geri
  geldi. Hizmetin üç dakikalık ön kaydı, ek QMP alanlarından önceki
  biçimde. Ön kayıtlar kabul süresine katılmadı.
- 04.09'da kullanıcı systemd birimleriyle iki ayrı 480 dakika başlatıldı.
  Her birinin kaynakları, araçları, imajları ve günlükleri kendi build
  dizininde. İki kopyada da k.elf SHA-256
  `a582aa945a89256ec15a9753944d886055376fb2d24df7b0963e4dd17e91957d`.
  H6, `make -j1 masa89_8s` için kopyalanan kemgu ve codegen'i kullandı.
  Hizmet `tools/kosucu/kabul87_kos.py --dakika 480` ile yalnız
  127.0.0.1 üzerindeki üç test eşine erişti.
- 04.12 · `make -j1 calistir_kabul_egilim calistir_kapi_kayit calistir_kapi_secici`
  rc 0. Yedi yeni ve altı mevcut sınama, 833 kayıtlı kapı, 104 gerekçeli
  istisna. Artış denetimini kapatan geçici kopyada test_sayaclar rc 1.
  İki yığında ayrı ayrı +64 bayt/dk yapay kayıt gerçek CLI'da rc 1.
  Seçici 10 dakikalık hizmet ve masaüstü istediği için iki QEMU yuvası
  boşalınca koşulacak. Seçicinin sabit -j10 çağrısı yerel MAKE
  sarmalayıcısında -j1 ile sınırlandı.
- 04.22 · 65 güncel dosya ve 321 köprü testi, atlama 0. 12.11 · iki
  koşu da 480/480. Hizmet 28.800,234 sn. İlk masaüstü 11.001 tur,
  28.801,535 sn. Sonraki kabukta echo 1 → 4 farkı −65.632 bayt
  olduğundan masa89_8s rc 2. HLT koşulunu kabukta da uygulayınca
  12.14 kısa provasında her iki net değer 7.728.288 bayt, iade tam.
  12.14'te yeni bağımsız 480 dakika başladı.
- Seçicinin ilk denemesinde taban dalı 44 commit ilerlemişti. Tam
  takım seçildi ve başlamadan reddedildi. Karşılaştırmalar oturum
  başındaki taban 66ae80ac ile sürüyor.

## B · H5

- 12.20 · `make -j1 acilis93`, 20 çift, başlangıç %6,809, rc 2.
  Yalnız günlük oturumunu birleştirince yazmalar 81 → 57, FLUSH
  50 → 34, maliyet %7,309. Tek başına eşik geçilmedi.
- 12.28 · `make -j1 kesinti93` üç ayrı noktada rc 0. Aynı diskte
  bir kez onarım, ilk kayıt korunarak ikinci kayıt, iki temiz BPB,
  günlük CRC ve fsck. Ağ ve ses aşamalarına ek olarak ilk depolama
  aşaması da kesildi. Deneyler birer QEMU kullanıyor.
- 12.30 · `bash otomasyon/chatgpt/dogrula.sh tests/drivers/blok/onbellek_test.kem`
  rc 0. Güncellemede ilk sektörün dışlanması çalıştırmada rc 1 verdi.
  Geri alıp kısa sektörü de sınayınca rc 0.
- 12.31 · Kayıt denetimi rc 0. Üretilen dosya denetimi
  `belgeler/KAPI_YUZEY_HARITASI.md` için bayat çıktı bildirdi.
  Üretim 25 Aralık ekine göre kapanışa bırakıldı.
- 12.34 · 321 köprü testi ve `dalga46-esp-gunluk` geçti. İşaretsiz
  ve yazma hatalı diskler ile altı ardışık açılış doğrulandı.
  Lint önkoşulu aynı yüzey haritasını bekliyor.
- 12.39 · `make -j1 acilis93` rc 0. 20 çift %4,306, son kayıt %0,550.
  12.51'de aynı işlemci sınıfında arşivlenen ilk ELF ile geri deneme
  %6,865, rc 1. A ve B için seçili kapılarda güncel çekirdeğin üç
  kesinti noktası da geçti, kullanıcı aracı bağlanırken C93-001 çıktı.
- 12.52 · `git merge origin/main` (5638dc5e), köprü tabanı artık
  96afec77. `make -j1 test_secili TABAN=origin/entegre/86-90` için
  yerel make sarmalayıcısı aynı sınırla devam ediyor. Konuk araç
  bağlandı. 13.10'da açılış medyanı 505,6 / 421 ms, beş çekişmeli
  örnek nedeniyle kapı ÖLÇÜLEMEDİ. Seçici üretilen haritada durdu.

## C · H6

- 12.53 · İlk dört önizlemede belge p95 720,93 ms, kaydırma
  5,60 ms. Zinciri tek geçişte kopyalama ile belge 233,40 ms.
  Son bileşen için tam ad eşleşmesini kullanan kopyada 106,06 ms.
- 13.14 · Aynı çekirdek ELF dosyasıyla 20 tam pencere ve 20 hücre farkı
  örneği. Kaydırma 12,87 → 7,15 ms. Hücre farkını kapatan kopya
  `atir 00009` pikselinde rc 1. FAT eşitliğini tersine çevirmek
  yeni testte çalıştırma çıkışı 2 verdi. Dizin, sektör, sektör yazma
  testleri geri alınca geçti.
- 13.20 · `make -j1 calistir_x86_akicilik89 ORNEK89=20` ile
  `make -j1 -f Makefile -f tests/drivers/Makefile.drivers dalga48-duzenle`
  rc 0. İlk ekran en kötü 111,50 ms, sayfa p95 7,72 ms. Boşta
  60,868 sn, 52 örneğin 49'u HLT, kesme vektörü yalnız 0x30.
  İlk kesinti80 çağrısında QEMU seri soket aktarılamadan rc 1 ile
  kapandı. Yerel kilit için kullanılan sabit 9 numaralı tanıtıcı
  dinamik hale getirildi. İkinci deneme yalın QEMU ile.
- 13.36 · 321 köprü testi rc 0. `make -j1 calistir_x86_bolum_kesinti`
  yalın QEMU, tek işçi, rc 0. İki tohum, 20 kesinti, 11 FLUSH grubu.
  `make -j1 test_secili TABAN=origin/entegre/86-90` açılışın üç kesinti
  noktasını geçti, ölçümde çekişme=5, harita önkoşulunda rc 2.

## D · C92-001

- 13.38–13.56 · `kurulum_imajlari` küçük x86_64 USB'de C92-001
  geçti. ARM64 kurulum imajı ve yalıtılmış PXE denemesi geçti.
  `calistir_bm_x86_paket` kurma ve kaldırma, `calistir_bm_x86_kabuk14`
  on oturum, `calistir_kilavuz` 35 komut ve USB belgesi rc 0.
  Takma adlar ortak işleve geçince ilk kılavuz koşusu bunları
  bulamadı. Denetleyici artık bu işlevi ve ELF listesini denetliyor.
- 13.56 · `calistir_bm_x86_belge15` üretilen harita önkoşulunda
  durdu. `SUREC_KAHIN=belge15_kahin bash test/bm_x86_surec_harness.sh`
  ile konu karşılaştırmalarını doğrudan çalıştırdım.
- 13.58 · BELGE15 OK, 8 örnek, 178 komut, 29 kılavuz konusu.
  Bölüm seçicisi aynı tabanla yeniden başlatıldı.
