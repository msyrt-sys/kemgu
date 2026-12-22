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

## B — Bölüm kimliği

- [Biçim ve imaj aracı](codex80_bolum.md). İki başlık ve tablo, tür,
  disk ve bölüm GUID'leri, imza, CRC ve iki uç denetlenir. İzin,
  birinci sektör hariç FAT32 alanına aittir. Araç bağlı dosya, dizin,
  simgesel bağlantı, bozuk GPT ve ikinci eklemeyi reddeder. Blok dosyası
  kipini taklit eden test açma çağrısını da yasaklar.
- İlk dolgu imajında mkfs geometriden 31 sektör kırptı. 1/1 geometriyle
  fsck temiz ve üç boş küme. 4096 bayt biçimi Identify sırasında reddedildi,
  LBA okuması 0. Bu durumda seri ret iletisi zorunlu.
- ortak80.py C ve self, NVMe ve AHCI üzerinde 4/4. Yaz, sil, dolana
  kadar yaz, taşanı reddet, kapat. Her adımda dış SHA-256 aynı.
  fsck.fat 72561/72561 küme. Her derleyicide 12 olumsuz imajın tamamı
  aynı kaldı ve QMP hem yazma isteği hem bayt sayısını 0 ölçtü.
  Soğuk derlemeyle son koşum 158,30 sn.
- dogrula.sh iki derleyicide geçti. Disk GUID, bitiş ve CRC koşullarını
  kaldırma C çalıştırmada sırasıyla 5, 6, 7 döndürdü. Son iki grep 1,
  ilkinde genel yanlış sözcüğü 4 eşleşme verdi.
  Disk GUID mutasyonu tekil ifadeyle tekrarlandı, grep 1, exit 5.
- make test_secili TABAN=98324caf, 12 hedef, 8 dk 48,34 sn, rc=0.
  Kart + 318 test, BELGE15 177 komut, atlama yok.
