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
