# Dalga 87 ilerleme günlüğü

24 Aralık 2026, `codex/dalga87`, başlangıç `d9d6ca73` (Dalga 84 tabanı `7209d5b1`).
Yalnız bu ağaç, yerel QEMU ve build altındaki imajlar. Eşzamanlı en çok iki konuk.

## A · Ortak GPT diski (H5)

- Taban ölçümü 22.26–22.30. `calistir_kurulum_qemu` ARM kabuğu, x86 USB ve PXE
  açıyor. Temiz ağaçta ilk deneme altı eksik x86 nesnesiyle durdu. Kaldırılan
  X86_KAHIN_C_ON yerine ek mk dosyasından nesne önkoşulunu bağladım.
  `calistir_x86_bolum_kesinti` hazır bölümde ikinci dosya için 20 kesinti
  denedi (56 sn). İki kapı birlikte 195 sn, atlama yok.
- `kur ortak nvme0 ONAY` veya `kur ortak sata0 ONAY` ilk uygun 1 MiB hizalı boşluğa
  36 MiB KEMGU801 veri bölümü ekler. Var olan ESP'ye önyükleyici kurmaz.
  Standart 512 bayt sektör, 128 × 128 girdi ve en çok 2 TiB desteklenir.
  Kurulum izni yereldir. Bağlamak için yeniden başlatılır.
- `dogrula.sh tests/drivers/disk/ortak_kur_test.kem`, `calistir_kapi_kayit`,
  `calistir_ortak_kur` geçti. Sonuncusu derleme önbelleğiyle 61,8 sn.
  İki denetleyicide altışar ret, NBD ve QMP'de sıfır yazı. İki yabancı bölümün
  SHA-256 değerleri, ESP dosyaları ve GPT girdileri aynı. İlk/son yazılabilir
  LBA 79873/153599. Kimlik sektörü 79872 ve 153600 reddedildi. Kabuk kodu 1,
  masaüstü çöp kutusu kayıt işlevi ve sis_ac kodları −30. Masaüstü işlevi
  kullanıcı ELF'inde doğrudan çağrıldı, fare arayüzü bu testin dışında.
- Dört FLUSH, NBD'de sekiz sınır. İki aygıtın her birinde yedi eski, bir yeni
  düzenle yeniden açılış. NBD FUA bildirmiyor. Bu, yalnızca ölçülen önbellek
  modelinin FLUSH sınırları için geçerli. Ara sektör yırtılması denenmedi.
- `make test_secili TABAN=d9d6ca73` bayat sürücü haritasıyla tam takıma döndü.
  Yerel make sarmalayıcısı iç çağrıyı reddetti (rc 2). Haritalar kapanışta yenilenecek.
- Geçici çekirdeklerde üç sabotaj kırmızı. ONAY çıkarılınca 17 yazı ile
  izinsiz kurulum oldu. Yedek başlık yerine tablo yeniden yazılınca CRC
  uyuşmadı. Üst sınır +1 olunca NBD (153600, 153600) kaydetti. 22.41.

## B · Pi kuyruğu (H7)

- 22.42–22.46. `make rpi_kuyruk_imajlari calistir_rpi` ve ayrı
  `calistir_pi_kuyruk` geçti. Aynı smp_queue_arm.c iş döngüsüne geçici
  derleme dizininde alım gözlemi ve dört çekirdeğin ilk iş buluşması
  ekleniyor. PSCI girişi bağlanan Pi kodunda yok.
- raspi3b, iki imajda ikişer komut. Örnek ürün 378362 µs, çekirdek başına
  216/285/425/354 iş. 32 tur, toplam 657280, kayıp, tekrar, sıra ve eksik
  CPU sıfır. Nesne dökümünden türetilen 24 DC/DSB çifti dışında ham imajlar
  aynı. Ek bir bayt bozulunca karşılaştırma kırmızı. NOP imajı TCG'de geçti.
  Fiziksel doğrulama yapılmadı. İki kart belgesi görevdeki B.8 gereği güncellendi.
- `make test_secili TABAN=4c45a25c` belge kapısının ardından henüz
  yenilenmeyen surucu_kapilari.tsv ve KAPI_YUZEY_HARITASI.md nedeniyle
  durdu (rc 2). `calistir_kapi_kayit` 288 bağlı kapıyla geçti.

## C · Kabul provası (H5, H4)

- [Koşu ve karar kılavuzu](codex87_kabul.md). QEMU provası mevcut Dalga 41
  eşlerini, seri koşucuyu ve H6 ekran özetlerini kullanır. Yeni bağımlılık yok.
  Konuk yeniden açılırsa veya kimlik, PID, konuk saati ya da CPU süresi
  sürekliliği bozulursa sonuç kırmızı. Kesinti sonrası yeni dosyaya BAŞTAN.
- `make -j1 calistir_kabul_egilim` altı test, 0,076 sn. Gürültülü 1440
  örnekte ısınma sonrası yığın eğimi +0,00346 bayt/tur, sınır 0,07633,
  yeşil. Tur başına 64 bayt eklenince +64,00346, kırmızı. 120 örnekte
  +63,095 ve sınır 9,010, yine kırmızı. Eksik gerçek günlük 5/120 ile rc 1.
- `make -j1 calistir_kabul_10dk` 22.49–22.59, 600,07 sn, 10/10,
  KISA, rc 0. `build/kabul87/8f54ebf165a6961c.jsonl` çevrimdışı da aynı.
  Kök takım bu provayı çalıştırmaz. Harita, tarif, .PHONY, açık dışlama ve
  kök takımdan ayrılık seçici kayıt denetiminde birlikte zorlanıyor.
- Sınıf denetimi Pi kuyruğunun kaydını eksik buldu. Pi ve ortak disk için
  tek konuk tavanlarını ve Pi sınıfını ekledim. `calistir_kapi_butcesi`
  289 kapı, 189 bellek kaydı ve 56 koşucu testinde geçti. shellcheck
  kurulu olmadığı için bir koşucu sınaması atlandı. `calistir_kapi_kayit`
  ve `python3 -B tools/kapi/secici_ornekleri.py` geçti.
- A tekrar ölçümü, 22.59–23.01. Üç geçici çekirdeği bu kez doğrudan
  `kur87.py` içindeki denetimlerden geçirdim. Onaysız işlem `red`,
  yedek başlık ve tablonun ikisini de atlama `kontrol` (iki tablo farklı),
  üst sınır +1 `sinir` (LBA 153600) içinde yakalandı. Kaynakta sabotaj yok.
- 23.01–23.03, yeni kök kapıları tek işte 78 + 5 + 1'den az saniye.
  Çekirdek önbelleği isabet etti, ret ELF'i yeniden derlendi. Kök toplam
  artışı bu ölçümde dört dakikanın altında.
- `make -j1 test_secili TABAN=28fab431` 23.03–23.15. Dil kartı ve 320 test,
  ikinci gerçek 10 dakika, eğilim, bütçe ve kayıt geçti. Kapanışa bırakılan
  iki üretilmiş dosya bayat olduğu için rc 2. Tüm seçici denemelerinde
  iç make çağrısı tek işle sınırlandı ve yasak takım adları engellendi.
- 23.15, bağımsız QEMU'da yalnız bu deneme için -no-reboot kaldırıldı.
  `yenidenbaslat` sonrasında araç açılış satırını tanıyarak kırmızı verdi.
  Önce okunabilen /ram deneme dosyasının kaybı ayrıca doğrulandı.
- 24 Aralık 22.48–25 Aralık 00.48, `kabul_2s` tarifindeki aynı
  `tools/kosucu/kabul87_kos.py --dakika 120` çağrısı. 7200,105 sn,
  tek konuk ve PID, 120/120 örnek, rc 0. İlk 60 örnek ısınma. Son
  60 örnekte çekirdek yığını +349,88 bayt/tur, standart hata 669,40,
  eşik 2677,58. Boş çerçeve, açık tanıtıcı ve TCP yuvası eğimleri sıfır.
  Sonuç YEŞİL. Çalışma sırasında eklenen zaman aralığı ve soket sayısı
  denetimleriyle aynı dosya baştan değerlendirildi ve geçti. Soket eğimi
  de sıfır. Gerçek gürültüde 64 bayt/tur sızıntıyı dışlayan bir sonuç değil.
- Yerel ham kayıt `build/kabul87/5666253a0e6f8080.jsonl`, SHA-256
  `7642e347f8f85e063db3dc28d4a3d5e5b09b6341c4a55374478c7ddd66f620e7`.

## D · Birleştirme ve teslim

- 25 Aralık 00.49, `git fetch origin` ardından `git merge origin/main`
  (147b8ada) ve açık [Dalga 84 PR'ı](https://github.com/msyrt-sys/kemgu/pull/537)
  için `git merge origin/codex/dalga84` (1abd49e8). İstisna tablosu ile
  kayıt denetiminde iki tarafın kuralları birleştirildi. Ortak dosyalarda
  84'ten devralınan değişiklikler var. Kök Makefile'a 87 değişikliği yok.
- Kayıt denetimi 821 farklı kapı, 104 gerekçeli istisna. İki saat kapısı
  dayanıklılık sınıfında. Seçici için 10 dakikalık tek ek kapı var.
  Dalga 84'ün kapsam listesi bu dalın altı yolunu reddettiği için 87
  görev dosyasının Git nesne kimliğine ve KAPSAM listesine bağlı denetim
  eklendi. B.8'de adı verilen iki kart belgesi ayrı tanımlandı. On yasak
  yol örneğiyle ret doğrulandı. 43/44 ekran ve mutasyon envanterleri geçti.

## Son tam takım

24 Aralık paralel koşum eki uyarınca bu ağaçta tam takım, geniş sürücü
ve dayanıklılık takımları çalıştırılmadı. Teslim takımını entegrasyonda
Claude çalıştıracak. Aşağıdaki kapılar bağımsız koşuldu.

- 00.53, `make -j1 uretilenler_yenile` 60 çıktının ikisini yeniledi.
  Yalnız bu iki dosya 27ffe2d9 commit'ine girdi.
- `make -j1 -f Makefile -f tests/drivers/Makefile.drivers lint` 6 sn,
  rc 0. `make -j1 test_secili TABAN=066d3b9a` 529 sn, rc 0. Belge
  kâhini altı kaynak ve 178 komut, dil kartı ve 320 sürücü testi geçti.
- `make -j1 calistir_ortak_kur calistir_rpi calistir_kabul_egilim`
  yeni derleyiciyle 120 sn, rc 0. Ortak kurulum 108,62 sn. İki Pi
  imajı arasında yine yalnız 24 DC/DSB çifti farklı.
- `make -j1 calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru calistir_kapi_butcesi`
  94 sn, rc 0. 60 dosya güncel, 320 test geçti. Koşucu sınamaları 58,
  shellcheck yokluğunda bir atlama.
- Birleşim sonrası 10 dakikalık prova da 10/10, 600,342 sn, rc 0.
  [İki saatlik gerçek kayıt](codex87/kabul120.jsonl) depoya eklendi.

## Ek havuz

- Dalga 39 ARM KVM, 50 bağımsız açılış, 49 başarılı. 48. açılışın ikinci
  bağlantısı reddedildi, seri kayıt ve üç paket korundu. Tüm PCAP SHA-256
  değerleri denetlendi. Ölçüm kırmızı, rc 1.
- ESP tanısı, 14 açılış. Çift medyan farkları aşamalar için 190,87 ms,
  rapor için 145,96 ms, son günlük için 50,44 ms. Ölçüm tamamlandı,
  %9,632 düzeltilmiş etki mevcut %5 ölçütünü geçmedi.
  [Yöntem ve kayıtlar](codex87_bulgular.md).

## Güncel main ile son doğrulama

- 01.10'da 84–86 entegrasyonu [#540](https://github.com/msyrt-sys/kemgu/pull/540)
  main'e girdi. `git fetch origin` ve `git merge origin/main` ile
  2b0a4ccd alındı. Çakışan iki üretilmiş tablo birleştirme sırasında kendi
  üreticileriyle çözüldü. Yeni çok dalgalı kapsam denetimine yalnız 87
  görevi, nesne kimliği ve B.8'deki iki belge eklendi. 40 yol doğrulandı.
  İlk görev commit'i d9d6ca73, dosya nesnesi
  `b30cab7e5f137d318d2301dbf9eb5c9a69582dd9` değişmedi.
- `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kapi_kayit calistir_uretilenler lint`
  5 sn, rc 0. 827 kapı ve 60 güncel çıktı.
- 01.12–01.34, `make -j1 test_secili TABAN=origin/main` tüm PR farkı
  için 18 hedef, 1359 sn, rc 0. İç make tek işle sınırlandı. 320 köprü
  testi, belge kâhininde sekiz kaynak ve 178 komut, 10/10 kabul provası,
  0,045 sn'de altı yapay test, 90,73 sn'de ortak disk, Pi ürün ve deney,
  eski kesinti ve kısa dayanım kapıları geçti. 58 koşucu sınamasında bir
  shellcheck atlaması. PXE raporu dört atlanan, sıfır eksik ve sıfır yasak.
- İki saatlik kabul ve ek havuz ölçümleri bu son birleşimden önce yapıldı.
  Son birleşimden sonra 10 dakikalık sürüm aynı iş yüküyle geçti. 01.35'te
  son fetch ve merge güncel. Tam takımlar entegrasyona bırakıldı.
