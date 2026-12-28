# Dalga 109 ilerleme kaydı

27 Aralık 2026, İstanbul. Başlangıç 16.14. Dalın ilk birleşimi
`6730c726cd3a716644a0a2455c846e7ddb3cac5e` seçici tabanıdır.
Görev commit'i `f634f0dd`. Tam takımlar entegrasyona bırakıldı.

## A · Temiz kurulum ve kullanım

- 16.20 · Boş ev, yerel bağımsız klon, yönetici ve aygıt bloklarının
  sayımı eklendi. Dört kurulum birim sınaması geçti. Kılavuzun
  178 komut ve 20 pencere kaydı ayrıştırıldı. QEMU ve derleme
  `kemgu-te110b` nedeniyle henüz başlamadı.

- 17.09 · `kemgu-te110b` etkinliği bitti. İlk ARM derlemesinde
  E012/E013 nedeniyle AP sırasında yalnız seri yankı bırakıldı.
  Kayıt ve görüntü güncellemesi dilim sonuna taşındı. ARM çekirdeği
  bu değişiklikle kuruldu. `calistir_kilavuz` geçti.
- 17.11 · A seçimi başladı. Haritalar kapanışa kadar eski.
- 17.21 · USB, ağsız açılış, ekransız kip ve klavye yokluğu doğrulandı.
  OVMF seri konsolda EFI imza hatasının öneki iki kez araya girdi.
  Uyarı, tek çağrıda basılan tam bir satıra dönüştürüldü.

- 17.26 · Beş hata iletisi bağımsız USB ve PXE denemelerinde kılavuzla
  eşleşti. İmzada 64. ofsette bir bayt, bellekte 512 → 128 MiB değişti.

- 17.59 · A için `make test_secili` 37 hedef seçti. Boş evde tohum,
  42 ve 21, LSP, PXE, 78 + 178 x86 komutu, 3 + 7 ARM örneği ve
  iki grafik oturum geçti. İki yönetici, bir aygıt bloğu atlandı.
  Seçim kırmızı. Haritalar eski (`calistir_uretilenler`) ve yerel
  çağrı koruması `calistir_kapi_butcesi` içindeki iki yapay birim
  sınamasını engelledi. Küçük sahte Makefile için koruma düzeltildi.
  `calistir_bm_x86_belge15` ve `calistir_kapi_secici` önkoşulda kaldı.

- 19.17 · Tam program imajında ilk deneme `koşul` içindeki UTF-8
  karakterini yarım gönderdi. Komutun tamamı gönderilince kılavuzla
  178/178 eşit yanıt ve iki mimaride 74/74 eşit program sonucu alındı.

## B · Masaüstü

- 17.09 · `calistir_masa109_8s` ayrı bir QEMU'da başladı.
- 17.15 · ARM64 tek çekirdekte 39 adım geçti. Üç beyaz imleç
  pikselinin nedeni tabletin son konumuydu. Aynı olayı ve bırakma
  konumunu uygulayınca fark kalktı.
- 17.19 · İmzalı canlı imajda 18 pencere, her birinde kullanılabilir
  çerçeveler 90304 → 86710 → 90304. Düzenleyici dolu diskte kaydı
  reddetti, kapatmayı iptal ettikten sonra metin aynen kaydedildi.

- 17.30 · Kurulu USB'nin güncelleme geçmişi ve düzenleyicinin ürettiği
  LLVM IR sınandı. İki pencerede de 4.096 sayfa doldu, çerçeve sayıları
  105214 → 101620 → 105214 oldu.

- 18.01 · `calistir_masa109 calistir_hata109` geçti. 1280×800 GOP
  ile 1 ve 4 vCPU RAMFB için ayrı ayrı 39 kare, 156 bölge eşit.
  Yirmi pencerenin tamamı geçti.

## C · Ağ, USB ve SMP

- 17.18 · ARM64 virtio ve düşük ECAM e1000e için üçer tur, x86_64
  e1000e ve virtio için üçer tur. Son dosya bayt bayt aynı.
- 17.20 · Dört çekirdek, iki AP işi, 65 tuş ve düzeltme. AP beklerken
  işlenen girdi sayacı eski yolda 0, yeni yolda 79. Yük 40 üzerinde
  olduğundan ortanca ÖLÇÜLEMEDİ. Konak sabotajları geçti.

- 17.33 · Virtio ile ara ölçümde 65.584 baytlık artış, doğal tahliyede
  geri geldi. Tahliyeden hemen sonra örnek alan ARM64 ölçümü 30'ar
  tur sonunda iki ağ modelinde de 2.444.848 canlı bayt ve 3.584 boş
  çerçeve verdi. 100 tur ve sabotaj sonuçları aşağıdadır.

- 18.10 · `calistir_arm_yanki109` ve `calistir_ag109` geçti. İlk
  `calistir_arm_ag109` içinde e1000e 100 turdan geçti, virtio için
  kısa AP bekleme evresine denk gelme şartı 8 saniyede sağlanamadı.
  Ardışık iki istemde aynı yeni bölgeyi arayan ölçüme geçildi.
- 18.12 · `calistir_arm_ag109` yeniden geçti. Her mimaride iki aygıt,
  aygıt başına 100 kopma, 104 ping. x86 çerçeve ve canlı bayt
  44764 / 3622944, ARM 3584 / 2444848. ARM küresel bölge e1000e
  için 625384, virtio için 625320 bayt. Onar turluk tüm örnekler sabit.

- 18.49 · `calistir_usb109` 50/50. Basılı kalan tuş ve kayıp 0.
  `calistir_smp_queue_test_arm calistir_arm_kuyruk_hazir calistir_arm_smp_kilit
  calistir_arm_smp_asiri calistir_arm_smp105` geçti. Hazır kuyruk 100/100.

## D · Takım

- 16.25 · 631 çağrı kalıbı ve 631 girdi eşleşti. Kayıt denetimi ve
  423 tekil tarifi ayıran plan geçti. Sekiz üst ad tekrar çalıştırılmıyor.
  Yapay kesinti, hata, atlama ve devam sınandı. Geniş takım çalıştırılmadı.
- 18.57 · `calistir_eslik109 calistir_kapi_kapsam calistir_kapi_kayit
  calistir_kapi_butcesi` geçti. 58 koşucu birim sınaması, biri atlandı.
- 19.04 · İlk kırmızıdan sonra bağımsız işleri ilerletme ve konuk içindeki
  koşullu RAM denetimini kapı atlamasından ayırma sınamaları geçti.

## E · Pi 4

- 18.12 · `rpi4_sd109 calistir_pi109 calistir_rpi` döndü. Ürün ve
  deney FAT32 geri okuma başarılı. `raspi4b` modeli yok, Pi 4 açılışı
  ATLANDI. Gerçek karta erişilmedi.

## F · Regresyonlar

- 18.33 · `calistir_uzun107` 60 dakika, dört kaynak eğimi 0.
- 18.44 · 109, 103, 104, 105, 107 ve 108 sabotajları, iki mimaride
  104 ölçümü, 108 ilk pencere ve 103 program karşılaştırması geçti.
  `calistir_sftp105` iki konuk istedi. İkinci konuk için yer yokken
  QMP beklemesi doldu. Ayrı koşuma alındı.
- 18.57 · `calistir_omur105 D105_SURE=180` iki mimaride geçti.
  Üç dakika eğim kabulü sağlamaz.
- 19.11 · 103 süreç ve masa, 104 oturum, ayar ve ağ, 105 betik, ağ ve
  SMP, 107 PXE ve gecikme, 108 masa ve ARM süreç, kılavuz geçti.
- 19.34 · `calistir_saat108` 60 dakika geçti. Dört kaynak eğimi 0.
  Gecikme kararı yüksek yük nedeniyle ÖLÇÜLEMEDİ.
- 19.55 · İki konuk için yer açıldıktan sonra `calistir_sftp105`
  iki QEMU ile 20/20 geçti.
- 21.46 · `lint calistir_eslik109 calistir_kapi_kayit calistir_kapi_butcesi`
  geçti. QEMU olmayan PATH ile 109'un konuk kapıları ATLANDI yazdı.
- 23.56 · `calistir_omur105` 7.200 saniye ARM64 ve 7.200 saniye
  x86_64 geçti. Her iki konukta FD, boş çerçeve ve kullanıcı belleği
  eğimi 0. Çekirdek eğimi x86_64 için 0, ARM64 için −5,29 bayt/sn
  ve 17,47 bayt/sn sınırı içinde. Ayrı `calistir_omur105_8s`
  (iki mimaride sekizer saat) koşulmadı.
- 23.56 · Kart üreticisi dosyalarının konumlarında yapay içerikle uzun
  adlar, alt dizin ve geri okuma sınandı. Yapay imaj geçici dizindeydi.

## Bölüm seçimleri

Her biri `make -j1 test_secili TABAN=6730c726cd3a716644a0a2455c846e7ddb3cac5e`.
İç make paralelliği de bire indirildi. A'dan sonra tüm programları
içeren imaja eklenen yardım denetimi seçim kümesini büyüttü.

| Bölüm | Bitiş | Seçilen | Sonuç |
|---|---|---:|---|
| A | 17.59 | 37 | Haritalar ve koşucu birim sınamaları |
| B | 19.54 | 40 | Yalnız haritalar |
| C | 20.33 | 40 | Yalnız haritalar |
| D | 21.09 | 40 | Yalnız haritalar |
| E | 21.45 | 40 | Yalnız haritalar |

Beş seçim de sıfırdan farklı döndü. `calistir_uretilenler` bağımlılığı
nedeniyle `calistir_bm_x86_belge15` ve `calistir_kapi_secici` de
yeniden yapılmadı. Haritaların tek seferde yenilenmesi kapanışa bırakıldı.

## Birleşim ve son denetimler

- 27 Aralık 23.57 · `git fetch origin`, ardından `git merge origin/main`
  (`d1728817`). `origin/entegre/110` ve `origin/codex/dalga108`
  günceldi. Üretilmiş yüzey haritasında main sürümü alındı.
  ARM kabuğu, AP'de beklerken özel tuş alınmadıysa ana dalın
  `kbk_bekle` çağrısını koruyor.
- İlk taban birleşimden sonra ana dalın 197 eşlenmeyen dosyasını
  da içerdiği için seçici `test_tumu` önerdi. Çalıştırılmadı.
  Son seçim PR farkını almak için `TABAN=origin/main` kullanıyor.
- 28 Aralık 00.32 · ARM yankı ve iki ağ, GOP ve RAMFB, süreç,
  kuyruk, kilit, aşırı abonelik, sabotajlar, yirmi pencere, USB,
  x86 ağı, Pi imajları, kurulum QEMU ve kılavuz kapıları tekrar geçti.
  Pi 4 model atlaması sürüyor. ARM ağ kaynakları 3584 / 2449232,
  x86 ağ kaynakları 44795 / 3557360 olarak yine sabit kaldı.
- 01.02 · Birleşimden sonra ayarlar, betikler, 107 gecikme,
  ARM süreç, SFTP, tam imajda 178 yardım yanıtı, program çiftleri,
  boş evde temiz kurulum, kapı kaydı, eşlik ve lint geçti.
  `calistir_kapi_butcesi` içindeki sahte koşucu konuk havuzunu
  −3451 MiB hesapladı. Konak belleği o sırada kısıtlıydı.
- 01.04 · `taskset -c 5 make -j1 calistir_kapi_butcesi` ile tek CPU
  kullanan koşucuda 58 birim sınaması başarılı, bunlardan biri atlandı.
  Bellek sınırı ve koşucu hesabı değiştirilmedi.
- 01.05 · `git fetch origin` sonrasında ana dal yine `d1728817`.
  Birleşim sonrası 65 tuşluk AP denemesinde ham yankı sayacı 0 → 58,
  sabotaj tekrarında 0 → 46 oldu. Yük 33,36 ve üzeri olduğu için
  ortanca ÖLÇÜLEMEDİ.
- 01.09 · `calistir_arm_bosta106` TCG tek çekirdek GICv2,
  TCG ve KVM iki çekirdek GICv3 ile geçti. 108 ve 105 ARM
  sabotajları da geçti.
- 01.11 · `calistir_masa109_8s` 480 dakika, 480 tur, 18.720 adım,
  panik 0. Canlı yığın 9.851.216 bayt, boş çerçeve 93.898,
  FD ve soket 0. Dört eğim de 0. İki seri kopması ısınmadan önce
  kasıtlıydı. Ölçümde yeni kopma yok. İki disk için yazma 0.
  Yapay 1 KiB/iş artışı yakalandı. Bu oturum birleşim öncesi
  imajla yapıldı. Birleşimden sonra 39 adım tekrarlandı.

## Ek havuz ve kapanış

- 01.13 · G121 zaten bağlıydı. `calistir_kem_os_x86` hem QEMU
  ile hem QEMU'suz PATH ile geçti. G73 için sayaçlı
  `calistir_x86_bolum_kesinti` iki tohumla 10 + 10 kurtarma yaptı.
  `query-kvm` 41/41 kapalı, x86 için yalnız TCG mevcut.
- 01.14 · `calistir_arm_ilk109` bir ve dört vCPU'da toplam 40 ilk
  pencere ve 80 tuş doğruladı. Yükten dolayı süre ÖLÇÜLEMEDİ.
- 01.14 · `olcum104_iki_mimari`, eşlik ve kayıt denetimi tekrar
  geçti. Üç uzak dalın da güncel olduğu doğrulandı.
- 01.15 · `make -j1 uretilenler_yenile` 65 dosyadan yalnız
  `belgeler/KAPI_YUZEY_HARITASI.md` ve `tools/kapi/surucu_kapilari.tsv`
  dosyalarını güncelledi. QEMU'suz PATH ile
  `make -j1 calistir_uretilenler` geçti, yeni ARM ölçümü ATLANDI dedi.
- 02.05 · `make -j1 test_secili TABAN=origin/main` 45 hedefle geçti.
  A–E sırasında eski haritalara takılan üç kapı da geçti. Koşucu
  birim sınamaları bir CPU ile çalıştı. Bütçe, bellek ve kapı kayıt
  denetimleri başarılı. Temiz klon yine iki yönetici ve bir aygıt
  bloğunu atladı.
- 02.06 · `make -j1 calistir_kapi_kayit calistir_uretilenler
  calistir_chatgpt_kopru lint` geçti. 914 kapı, 65 güncel dosya,
  dil kartı ve 322 test. Son fetch sonrasında ana dal `d1728817`.
  49 dosyalık fark kapsam içinde, görev dosyası `f634f0dd` ile aynı.
  Tam takım, geniş takım ve toplu dayanıklılık hedefleri çalıştırılmadı.
