# KEMGU 1.0 sürüm notları · Taslak

Yayın kararı henüz verilmedi. Kabul koşullarını ve açık kararları
[1.0 hedefinde](KEMGU_1.0_Hedefi.md) izleyebilirsin.

## Ne var?

- KEMGU derleyicisi kendi kaynak dilinde yazıldı. İlk derleme
  depodaki LLVM tohumuyla başlar. Linux ARM64, Linux x86_64 ve
  Windows x86_64 için ayrı tohum bulunur.
- [Dil kitabında](kitap/01-baslangic.md) işlev, veri tipi, tek
  kullanımlık kaynak ve görev örnekleri var. Hata kodlarını
  [tanı dizininde](kitap/tani-dizini.md) ara.
- KEMGU-OS'u QEMU'da ARM64 seri kabuğuyla veya x86_64 UEFI ile açabilirsin.
  x86_64 imajları için USB ve imzalı PXE yolları var. Grafik oturumda
  pencere açabilir, taşıyabilir ve kapatabilirsin.
- [Kullanıcı programları](KEMGU_OS_Program_Yazma.md) dosya okuma,
  yerel ağ istemcisi ve pencere çizimini gösterir.

## Nasıl denenir?

[Kurulum adımlarından](KEMGU_Kurulum.md) kendi konağını seç.
[İlk programı](../README.md) derle ve `42` çıktısını kontrol et.
Linux'ta sanal makine paketlerini kurduktan sonra
`make calistir_kurulum_qemu` ile ARM kabuğunu, USB açılışını ve
PXE masaüstünü dene. `make calistir_kilavuz` [kabuk oturumlarını](KEMGU_OS_Kullanici_Kilavuzu.md)
gerçek klavye girdileriyle karşılaştırır.

## Neler yok ve sınırlar neler?

- Android hedefi, dinamik özellik çağrısı ve Lean DRF ispatının
  ikinci sürümü bu taslağın kabul kapsamı dışında. Linguist kabulü
  de yayın koşulu değil.
- Yeni kripto ilkelleri ve hedef donanımın gerektirmediği yeni
  sürücü ve protokoller sonraya bırakıldı. Mevcut ses araçlarına
  rağmen ses desteği için sürüm kararı bekleniyor.
- QEMU deneyleri fiziksel bilgisayarda açılışı, gerçek ekranı veya uzun
  süreli kararlılığı doğrulamaz. İmajın içeriği açılış türüne göre değişir.
  Geçici deneme anahtarlarını yayın anahtarı olarak kullanma.
- [Dil tanımına](dil/KEMGU_Dil_Tanimi_1.0.md) uygun kaynaklar için
  hedeflenen 1.x uyumluluğu, daha önce üretilen ikilileri ve çekirdek
  çağrı arayüzünü kapsamaz.
