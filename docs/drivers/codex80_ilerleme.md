# Dalga 80 · H5

## A — Yazma yetkisi

- Taban c5c22bd0, görev 82733395. Başlangıç 19.35 (TSİ). Hazır araçlarla
  build/kemgu, build/codegen ve iki çalışma zamanı nesnesi üretildi.
- [Yazma yolları](codex80_yazma_yollari.md) ve x86 sabit disklerinde
  varsayılan ret. RAM ve USB önceki kurallarla çalışır.
- dogrula.sh yazma_test.kem iki derleyicide 11 kontrol. QEMU blok
  kapısı her ikisinde NVMe, AHCI, USB, 65 kirli sektör ve tam imaj eşitliği.
- Mutasyonlar ayrı ayrı grep -Fc 1. Bir fazla sektör exit 3,
  yanlış port exit 4, DMA izin denetimini kaldırma QEMU'da
  BLOK_HATA DMA izin. Geri alınca iki içerik anahtarı da yeşil.
- Ortak imajın KEMGU türü eklenmiş hali bu aşamada nvme0p4 tanınmadı,
  QMP wr_bytes 0. Bir sonraki aşama için pozitif karşılaştırma tabanı.
- make test_secili TABAN=c5c22bd0, 14 hedef, 9 dk 28,60 sn, rc=0. Kart + 317 test, 300 kök kapı, iki kabul provası, atlama yok.
