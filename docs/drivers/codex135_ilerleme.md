# Dalga 135 • H6

Taban `1589f244`, yerel dal `codex/dalga135`. Başlangıç 28 Aralık 22.28 TSİ.
Tam takım, uzaktaki koşucular ve fiziksel makine kapsam dışında.

## A • Görüntü

- QEMU x86_64, OVMF, ağ kartı yok. Dört GOP kipinde dokuzar sahne.
  Görüntüler [ölçüm dizininde](codex135_ekran/once.tsv). 36 karenin
  33'ünde en az bir sorun var. Normal temada odak kontrastı 4,42.
- İlk denemede seri hatta açılış öncesini de tarayan hata filtresi yanlış
  alarm verdi. Kabuk işaretinden itibaren okunduğunda 36/36 kare alındı.
- Fotoğrafın [kaynağı ve lisansı](../../tests/drivers/masa135/README.md).
- `make -j1 test_secili TABAN=1589f244` altı hedef seçti, üretilen
  sürücü ve yüzey haritaları bayat olduğu için rc=2. Yenileme son adımda.
