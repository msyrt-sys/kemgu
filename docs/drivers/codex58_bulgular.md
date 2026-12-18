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
