# Dalga 25 ilerleme

Çalışma `codex/dalga25` dalında `61980a12` görev commit'i üzerinden başladı.

## Bölüm 1 — TCP halkaları

- VirtIO TX uygun indeksini grup başına yayımlar. RX, tamamlanma
  indeksini ve DMA bariyerini grup başına okur. Intel TX, tampon
  adresini hesaplar ve bağlantı durumunu TCP grubu başına yoklar.
- C, önce/sonra üçer 64 MiB tur, x86 QEMU TCG. e1000
  4,427 / 4,428 / 4,416 → 4,421 / 4,419 / 4,417 MiB/s.
  VirtIO 4,246 / 4,249 / 4,246 → 4,256 / 4,288 / 4,246 MiB/s.
  e1000 hız artışı ölçülmedi.
- Self-host koşumları e1000 4,416 ve VirtIO 4,256 MiB/s.
  Her turda SHA-256 ve tel sırası doğrulandı. Her paketten sonra
  bildirim yapan sabotaj C ve self-host ile `toplu TX` denetiminde
  kırmızı verdi.
