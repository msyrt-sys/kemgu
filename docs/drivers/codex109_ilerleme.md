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

## D · Takım

- 16.25 · 631 çağrı kalıbı ve 631 girdi eşleşti. Kayıt denetimi ve
  423 tekil tarifi ayıran plan geçti. Sekiz üst ad tekrar çalıştırılmıyor.
  Yapay kesinti, hata, atlama ve devam sınandı. Geniş takım çalıştırılmadı.
