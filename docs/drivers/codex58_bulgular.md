# Dalga 58 bulguları

1. Eski ağ girişi ELF'i EFI içine gömüyordu. G6 girişi KEMGU.EFI ile
   KEMGU.KGU'yu ayrı alıyor. İmza, güvenilen bir EFI içindeki yayıncı
   anahtarına göre denetleniyor. İlk EFI'nin kendisini ve kalıcı sürüm
   sayacını bu imza korumaz. Gerçek donanım sınanmadı.

2. İlk ara takımda calistir_kapi_yuzey yeni boot/efi/ag.kem dosyasını
   kapsamadı. Kök tarifteki UEFI deneyi artık aynı ELF'i PXE paketi
   olarak da bağlıyor, gövde ile özeti karşılaştırıyor. Kaynak grafiği
   boot yolunu da izliyor. Yenilenen yüzey belgesi, seçici ve
   calistir_bm_x86_uefi ayrı ayrı geçti (kapi.log).

3. İlk takımda USB kâhininin ecm-hub-es kaydındaki ilk çerçeve
   103 bayt, hedefi AG18 MAC, ICMP kimliği 18 ve sıra numarası 6023.
   Aynı anda çalışan AG18'in RX sayacı 6170'te kaldı. İki deney artık
   EthernetEs'in var olan koşuma özel Unix datagram yolunu kullanıyor.
   Sağlama denetimleri ve bekleme sınırları aynı kaldı.

4. dalga45-profil ilk karede 102240 yerine 204480 piksel ölçtü.
   Önceki masaustu.kem ile de iki derleyicide aynı sonuç. Fare sabitken
   örneklenen sunum sayacı yarım saniyede bir 102240 artıyor. Pencere
   hasarı 284×160 mantıksal piksel kaldı. Ölçekli profilin geçici
   kaynağında işlemci grafiğini sabit tutmak görev çubuğunun bu bağımsız
   güncellemesini ayırdı. Saat kontrolü ve tam alan eşitliği korundu.
   Normal uygulama işlemci grafiğini güncellemeye devam ediyor.

## Dalga 57'den devredenler

- [C56-001 ve C56-002](codex56_bulgular.md) açık. Aynı en küçük girdilerde
  iki konak derleyicisi de düz a harfini tek satır yazdı, kaçışlı çift
  tırnaktaki ters eğik çizgiyi korudu. Ham metin ifadesi P010 ile durdu,
  dönüş 1 ve IR çıktısı boştu.
- C56-003 açık. dalga56-oz ile ortak 104678 baytlık birimde iki konukta
  da tahsis reddi, tek işlevde 42. İki konak aracı kendi yorumlu ve sade
  sürümlerinden aynı IR'ı üretti. Paketlerin tam IR'ı 624367 ve 624366
  bayt. İkisi de ilk küreselde 21601 ofsetinde reddedildi, yarım ELF yok.
- [C53-002](codex53_bulgular.md) açık. TCG'de geçerli SSDT ve
  monitor açıkken 800 ve 2500 MHz, AP MWAIT sayacı sıfır. İlk eşzamanlı
  ölçümde AP2 uyanıktı. Tek başına üç tekrar geçti. Kâhin artık BSP'yi
  dışarıda bırakıp üç AP'nin aynı anda HLT'de olmasını 3 sn içinde
  arıyor. Eksik ve bozuk ACPI tabloları ayrı ayrı sınanıyor.

## Sabit nokta

| Konuk | C / self IR bayt | İlk ret ofseti | İlk redde dek tepe bayt |
|---|---:|---:|---:|
| x86-64 | 624510 / 624509 | 21601 | 1229856 |
| ARM64 | 550226 / 550225 | 20933 | 338992 |

320 simge iki birimin işlev sayılarına yeterli. Her iki hedefte de
`@kem_bump = internal global i64 0` ilk desteklenmeyen satır.
Yazılabilir küresel veri ve `_start` girişi hâlâ gerekli. Ortak
104834 baytlık sade kaynakta konuk ön ucunun tahsis reddi de sürüyor.
ELF₁ üretilemedi, ELF₂ ve ELF₃ karşılaştırılamadı.

## Fiziksel doğrulama sınırı

Güç yönetimi yerel WS-Man taklidiyle, SOL bayt akışı yerel soketle,
gerçek kabuk çıktısı QEMU PTY ile sınandı. Döngü amtterm sürecini güç
komutundan önce başlatır. AMT oturumunun o anda kurulduğunu bildiren
ayrı bir onay beklemez. Cihazdaki bağlantı süresi, güç kesintisinde
SOL sürekliliği ve PCI seri yönlendirmesi fiziksel doğrulama bekliyor.
