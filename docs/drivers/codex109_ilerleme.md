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
  çerçeve verdi. 100 turda ve sabotajda da aynı denetim kullanılacak.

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
