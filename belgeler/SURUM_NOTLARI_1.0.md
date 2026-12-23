# KEMGU 1.0 sürüm notları · Taslak

Bu metin 1.0 için hazırlanıyor. Yayın kararı ve kabul ölçütlerinin
güncel durumu [KEMGU 1.0 Hedefi](KEMGU_1.0_Hedefi.md) belgesinde.

## Dili kullanırken

KEMGU kaynakları UTF-8 metindir. Türkçe anahtar kelimelerle işlev,
yapı, çeşit ve modül tanımlayabilirsin. `seçimlik` yokluğu, `sonuç`
hata dönüşünü tipte gösterir. `eşleş` kapalı bir çeşidin eksik dalını
bildirir. Genel işlevlere `özellik` ile kısıt koyabilirsin.

Derleyici bellek bölgelerini çıkarır. `tekkez` kaynak tüketimini,
`yetki` bir kaynağa erişim iznini izler. Görevler arasında veri
iletmek için kanal kullanılır. `sabitsüre` gizli veriye bağlı bazı
işlemleri, `gerçekzamanlı` işaretli işlevler için süre denetimi ise
sınırı belirlenemeyen bazı işlemleri reddeder.

[Kurulum](KURULUM.md) ile başlayıp [ilk programı](kitap/01-baslangic.md)
çalıştır. İki derleyicide sınanan derslerin yanında bir
[tanı dizini](kitap/tani-dizini.md) var.

## KEMGU-OS

x86_64 ve ARM64 QEMU konuklarında kabuğu ve dosya işlemlerini
deneyebilirsin. x86_64 için USB ve PXE açılış yolları, pencere
yöneticisi ve masaüstü uygulamaları bulunur. Komutlar, klavye
kısayolları ve disk işlemleri [kullanıcı kılavuzunda](KEMGU_OS_Kullanici_Kilavuzu.md).
Kullanıcı süreci geliştirmek için [program yazma kılavuzunu](KEMGU_OS_Program_Yazma.md) aç.

## Bilinen sınırlar

- Bu kaynak ağacında ilk derleme C11 derleyicisi ile başlar. Yalnız
  LLVM tohumundan başlayan kurulum henüz yok.
- Uzun yaşayan bölgeler bellek biriktirebilir. Arka plan tahliyesi
  henüz yok. Ham işaretçi kullanan kod adres ve yaşam süresi koşullarını
  kendisi korur.
- Vektör karşılaştırmalarında kod üretimi henüz yok. Özellik çağrıları
  için dinamik dağıtım 1.0 kapsamı dışında.
- Dizi sınırının aşılması ve sıfıra bölme paniğe yol açar. Kurtarılabilir
  hataları işlemden önce denetle ve `sonuç` ile bildir.
- QEMU'da açılan bir imajın belirli bir fiziksel kartta da açılacağı
  varsayılamaz. Firmware, aygıt ve sürücü desteğini ayrıca doğrula.

## 1.x kaynak uyumluluğu

H2'deki söz, 1.0 dil tanımına uygun kaynakların 1.x derleyicilerinde
derlenmesidir. Bu söz 1.0 öncesi deneysel sözdizimini, daha önce
üretilmiş ikilileri veya çekirdek çağrı arayüzünü kapsamaz.
