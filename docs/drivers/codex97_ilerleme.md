# Dalga 97 · H8, H6, H5

25 Aralık 2026, 07.15 +03. Başlangıç 4232759d, görev tabanı f34119cd
(`origin/entegre/86-90`). Aynı makinede ikinci çalışma ağacı var.
Tam takım, geniş takım, dayanıklılık ve tam takıma genişleyebilen seçici
çalıştırılmadı. Teslim takımı entegrasyona ait.

## A · Kılavuz

- 07.26 · Dalga 85 tabanı 35 girdi ve yardım ekranı, 58,5 sn. Yeni
  `calistir_belge_baglari` denetimi 178 komut ve 143 komut/seçenek çifti.
  TSV raporları her çağrıda yeni bir `build/belge97-*` dizininde.
  Komutun listelenmesi, davranışının doğrulandığı anlamına gelmez.
- x86_64 QEMU'da yedi adım 7/7, ELF önbelleğiyle 22,7 sn. İlk derleme
  üç dakikayı geçtiğinden geniş takımdaki `dalga57-derle` önkoşulu.
  Tek başına `make -f Makefile -f tests/drivers/mk/97-belge.mk yedi97`.
  Önce boş veri dizini eksik çıktı. Ardından kabuğun yönlendirmesi için
  echo.elf gerekti. Kaynaktaki ok yönlendirme olarak yorumlandığı için
  programı Düzenle'de yazıp kaydettik. Son diskte not, günlük ve ELF
  ayrıca okundu. HTTP eşi yalnız QEMU sanal hattında.
- ARM64 QEMU'da 3 seri örnek ve 7 ortak komut, 0,23 sn.
  `calistir_arm_masa_eslik` 35,2 sn, altı uygulama, arama, kilit ve kayıt.
  İki mimaride de FAT32'de ikinci yazma HATA var döndü, eski metin
  korundu. Belgede ve başvuru tablosunda düzeltildi.
