# Dalga 186 · ARM64 KEMGU-OS ve Linux

## İlk ölçüm

Taban `7ce4aa100`, 29 Aralık 2026. Dokuz ayrı açılışın medyanı.
Birim ns/iş, son sütun KEMGU süresinin Linux süresine oranı. İlk beş satır
en büyük farklar. Kalıcı silme satırı aynı KEMGU işinin ek karşılaştırması.

| İş | KEMGU | Linux | Kat |
|---|---:|---:|---:|
| Boş dosya oluştur, kapat, sil | 12 520 864 | 24 444 | 512,23 |
| 4 KiB tekrar | 298 384 | 752 | 396,79 |
| 1 MiB tekrar | 40 240 320 | 153 376 | 262,36 |
| 16 ad listele | 1 198 632 | 13 122 | 91,35 |
| TCP 32 KiB ve son onay | 4 737 840 | 99 792 | 47,48 |
| 1 MiB ilk | 40 679 200 | 1 948 096 | 20,88 |
| TCP 1 bayt yankı | 280 940 | 27 190 | 10,33 |
| Boru 256 KiB ve son onay | 1 030 448 | 271 888 | 3,79 |
| Süreç geçişi, boru turu / 2 | 7 847 | 2 188 | 3,59 |
| İki boruda 1 bayt yankı | 15 695 | 4 375 | 3,59 |
| Oluştur ve sil, iki dizin fsync ile | 12 520 864 | 6 291 900 | 1,99 |
| ELF başlat, çık, bekle | 1 181 126 | 613 590 | 1,92 |
| Yeni 4 KiB sayfayı oku ve yaz | 4 709 | 2 483 | 1,90 |
| 4 KiB ilk | 364 224 | 263 408 | 1,38 |
| PID al | 50,6 | 109,5 | 0,46 |

İlk istem QEMU başlatmadan PL011 istemine 148,12 ms. Linux'ta mevcut
açılışta `systemctl show -p ActiveEnterTimestampMonotonic getty.target`
16 020 625 µs. Bu hedef konsol hizmetini gösterir. Kullanıcı kabuğunun
ilk istem zamanı kaydedilmediğinden açılışa oran vermedim.

## Deney sınırları

- Konuk QEMU virt, KVM, GICv3, tek vCPU. Linux 7.0.0-1028-nvidia
  konak, /boot/vmlinuz* okunamıyor. vCPU ve konak istemcisi CPU 12'de.
  Konuk CNTVCT, frekans 1 GHz. Linux CLOCK_MONOTONIC_RAW. Paylaşımlı
  konakta kuyruk ve saat frekansı değişiyor. Süreler kabul eşiği değil.
- Boş çağrı yerine her iki yanda gerçek PID çağrısı, 8192 dönüş kontrolü.
  Geçiş tahmini 64 turda iki zorunlu devir ve boru çağrılarını içerir.
  Çocuk başlatma ARM'de küçük statik ELF, Linux'ta posix_spawn ile
  deneyin kendisi ve dinamik yükleyici. Sayfa işinde 128 ilk temas var.
  Linux ilk okuma ve yazmada ayrı hata alabilir.
- Konuk FAT32/virtio-blk, konak ext4. Aynı örüntü, en çok 16 KiB'lık
  okumalar. Önce dokunulmuş hedefe oku, süre dışında her baytı karşılaştır.
  İlk okuma öncesi yalnız deney imajı veya dosyasında fsync ve
  POSIX_FADV_DONTNEED. Bu bir tahliye isteği, donanımın soğukluk garantisi
  yok. Tekrar aynı dosyayı yeniden açar. Normal Linux silmesinde kalıcılık
  beklenmez. Ek satırda her ad değişiminden sonra üst dizin eşitlenir.
- TCP aynı 127.0.0.1 sunucusuna gider. Konuk virtio-net ve QEMU kullanıcı
  ağı geçidini kullanır. Linux doğrudan geri döngüde TCP_NODELAY kullanır.
  İlk yankı hariç, bağlantı kurulumu ve kapama dışarıda. Aktarımda
  4 KiB parçalar ve son bir bayt onay var. İlk hızlar TCP 6,60 / 313,15
  MiB/s, boru 242,61 / 919,50 MiB/s.
