# KEMGU ile geliştirmeye başla

[Konak araçlarını hazırla](kurulum/README.md) ve [ilk programı](../README.md#ilk-program)
çalıştır. Dil için [kitap](kitap/01-baslangic.md), derleyici için
[mimari](MIMARI.md), işletim sistemi için [kullanıcı programları](KEMGU_OS_Program_Yazma.md)
ile devam et.

## Test gereksinimi

Değişikliği en küçük örnekte göster. Çalışan örneğin yanında hatalı
girdiyi de sına. `make calistir_kitap` derslerdeki çalıştırılabilir
örnekleri ve beklenen tanıları doğrular. `make calistir_kilavuz`
kullanıcı oturumlarını QEMU'da çalıştırır.

Yalnız ilk programı sanal makine açmadan sınamak için paketleri kurduktan
sonra `make -f Makefile -f tests/drivers/mk/220-belge.mk belge220_ilk`
çalıştır. Bu sınama Git dizinindeki dosyaları boş bir klasöre çıkarır.
Henüz `git add` ile kaydetmediğin değişiklikleri kullanmaz.
Tohumdan derler, ilk programı iki kez çalıştırır ve dil sunucusunu dener.
Geçici klasör kapanışta silinir.

## Commit mesajı kuralları

Değişikliğin kapsamını ve gerekçesini yaz. İlgili kapıların sonuçlarını
[katkı rehberindeki](../CONTRIBUTING.md) inceleme kaydına ekle.
