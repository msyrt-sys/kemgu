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
