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

## B • Yerleşim

- Ortak başlık, araç, içerik ve durum satırları. 1280×800'de 800×536
  pencere, ilk iki başlık arasında 32 piksel. Elle verilen boy ve konum
  aynı oturumda saklanıyor. 1920×1080'de otomatik %200.
- İlk deneme Türkçe baytların işaret genişletmesini ve tüm araç
  satırlarında ilk dalın seçilmesini gösterdi. Baytlar 255 ile maskelendi,
  araçlar açık eşitlikle seçildi. 1920 kipinde 23 satır veren alt pay düzeltildi.
- İlk ARM64 eşlik koşumu 18 pencereyi iki girişle geçti. Günlük sınamanın
  9. işinde otomatik açılışın da kullanıcı tercihi sanıldığını kaydedilen
  karede PSF ile doğruladım. Kaydı elle yapılan değişikliklerle sınırladım.
- Seçili takım 13 hedef seçti. A'daki iki tablo yenilenene kadar rc=2.
