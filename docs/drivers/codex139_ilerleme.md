# Dalga 139 · H6

Taban `1f77e80c`, dal `codex/dalga139`. Başlangıç 28 Aralık 23.41 TSİ.
Yalnız yerel QEMU ve build altındaki imajlar. Paralel koşum eki geçerli.

## A · Ortak düzen

- 23.46 · Değişiklik öncesi `olc_masa135` ARM64 KVM üzerinde geçti. Dar
  pencere ve iki başlık, 22 olayda RGB eşitliği, 100 turda ilk ve son
  2.095.616 piksel ve 311 glif. ARM64 kullanıcı ELF boyu 1.202.432 bayt.
- 23.47 · `calistir_masa139` ile 64 metin çifti en az 5,169 ve 12
  yüzey çifti en az 3,486. Mavi seçim, hata çizgisi, araç çizgisi, ipucu,
  hata yazısı ve serbest renk bozması doğru nedenle reddedildi.
  Kullanıcı ELF birleşik kaynağında eksik PNC_KENAR içe aktarımı
  giderildikten sonra x86_64 tip kapısı geçti.
- `python3 -B tools/kapi/kapi_secici.py --taban 1f77e80c` tam takımı
  seçti. Paralel koşum eki nedeniyle `test_secili` yürütülmedi.

## B · On iki madde

- 29 Aralık 00.05 · Çerçeve, araçlar, başlat menüsü, görev çubuğu,
  simgeler ve altı uygulamanın içerik düzeni değişti. Çizim ile fare aynı
  araç ve kutu koordinatlarını kullanıyor. Kısayol renkleri dahil 72 metin
  çifti en az 5,169. Altı renk bozması reddedildi.
- 117 ARM64 ilk denemede on sekiz pencere kapatıldıktan sonra geri yükleme
  tıklamasını kaçırdı. Sekmeleri yalnız geçerli masadaki açık kimliklere
  göre sıralayınca 18 pencere, fare ve klavye geçti. Birleşik kaynak tip
  kontrolü geçti. Seçici yine tam takıma yöneltti, çalıştırılmadı.
