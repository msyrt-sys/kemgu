# Dalga 67 bulguları

## Ortak DTB kodu ve açılış

- Bu tabanda AH-2 ve AH-6 gezgini zaten var. Pi yolu aynı gezgini
  kullanıyor. İlk denemede uzunluk yuvasının adını değiştirmek virt
  tarafında E010 üretti. Sabit ad ve virt adresi korundu. Pi, gezginin
  çalışma alanını kendi RAM'ine taşıyor. RAM'in sıfırdan başlaması geçerli.
- QEMU 8.2.2, `raspi3b` için `-dtb` yokken X0'a 256 veriyor. Bu ATAG
  işaretçisinde `PLATFORM DTB yok` tanısı bekleniyor. Hatalı FDT için
  ayrı tanı var. Kâhin kendi FDT'sini üretir ve QEMU'nun belleğe
  yerleştirdiği son ağacı QMP ile geri okur.
- Görev kapsamı `linker/` dizinini içermiyor. Bağlayıcı betiği ve
  EL2 girişi `boot/rpi/` altında. Pi imajı seri bakım kabuğuna açılır.
  Üç ikincil çekirdek kimliğini kaydettikten sonra WFE'de bekler.
  10 ms kesmesi açılış işlemcisindedir. EL0, zamanlayıcıyla süreç
  değişimi ve genel VFS bu imaja bağlı değildir.

## Ölçüm sınırları

- QEMU mailbox UART saati olarak 3 MHz bildiriyor. Seri karakterler
  QEMU'da doğru aktarılıyor. GPIO14/15 ve PL011 bölücüleri 48 MHz
  için ayarlı. Kartta `config.txt` ile istenen saati doğrulamak gerekir.
  Kart revizyonu okunur. Seri numarası sorgulanmaz.
- QEMU SD yolunda başarılı yazmada bile `query-blockstats` içindeki
  `wr_operations` sıfır kalabildi. Yazma sayısını `sdcard_write_block`
  iziyle ve konak dosyasının içeriğiyle ayrı ayrı sınadım. FAT32 kök
  dizininde kısa ad kullanılıyor. Varsayılan salt okunur. Yalnız
  özel test ağacında mevcut dosya aynı uzunlukta güncellenir.
- QEMU'da `raspi4b` modeli yok. GIC-400 ve PCIe/VL805 sırası sahte
  yazmaçlarla denendi. Fiziksel EMMC2, PCIe pencereleri, VL805 ve USB
  aygıtları için kart üzerinde ölçüm gerekli. Firmware indirilmedi.
- C bootstrap ile self-host arasında tekrarlanabilen bir derleyici
  farkı bulunmadı. Derleyici kaynakları ve bellek tavanları değişmedi.
- İlk ara takımda `calistir_check_kapisi` tek başına derlenen
  `test/ornekler/kem_os_rpi.kem` için T002 verdi. Kabuk ortak ARM64
  tanımlarını kullanan bir parçadır. `runtime/mimari/arm64/rpi/kabuk.kem`
  konumuna taşındı. `tests/qemu/rpi_derle.py` artık birleştirilmiş
  kaynağı ayrıca `build/kemgu --check --mimari arm64` ile denetler.
  Muafiyet listesine dokunulmadı. Tekil tip kapısında 415 geçti, 25
  mevcut muafiyet, 0 ret. Pi imajı iki derleyiciyle tekrar geçti.

## Ek havuz ve teslim

- QEMU'nun DWC2 kökünde hub 1, HID klavye 2 adresinde görüldü. EP0
  numaralandırması ve boş port sınandı. Tuş raporları ve gerçek kartın
  LAN9514/LAN7515 bağlantısı sınanmadı.
- GENET v5 için sahte taşıyıcıda halka devri, RX taşması, kısa DMA
  ve TX zaman aşımı denendi. PHY anlaşması ile ağ yığını bağlantısı
  açık. Gerçek bir sunucuya paket gönderilmedi.
- Mini UART GPIO32/33 için işlev seçimi QMP'den okundu. QEMU'nun
  mini UART bölen yazmacı sıfır döndürdü. Bölücüler ve ek Pi 4
  UART'ları sahte MMIO üzerinde sınandı.
- İlk lint çalışmasında Dalga 43 kapsam aracı yalnız 65'e kadar
  görev tanıyordu. Dalga 67 görev dosyası dfba7f13'e sabitlendi.
  Sadece bu görevde Makefile izinli. DOKUNMA yolları için ek ret
  kontrolleri var. Yanlış görev sabitlemesi ve 14 yasak yol reddedildi.
