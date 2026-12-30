# Sözlükteki kod ile ilk tanı

30.12.2026 · ARM64 · e19e1e199. Aşağıdaki her satırı tek başına
`deneme.kem` dosyasına yaz. Sonunda bir satır sonu olsun.
`build/codegen --checkdump --mimari arm64 deneme.kem` çıktısında
ilk üç alan kod, satır ve sütundur. Bu kip tanı yazsa da başarıyla çıkar.
`--check` ve `--llvm` ise aynı ilk kodla 1 döndürür. Düzeltmeler
[Hata sözlüğünde](../../../belgeler/Hata_Sozlugu.md) aynı başlıkta sınanır.

Başlıklar `selfhost/codegen.kem` ileti tablosundan gelir. Bu dört örneği
başlıktaki kodun üretildiğine kanıt saymıyoruz. Dilin kabul ettiği
programlar için bir kural değişikliği gerekmiyor.

## C220-001 · L011

`işlev f(){ r#; }` → `L013 1 14`. Beklenti ham metin başlangıcında eksik
tırnak. `ham_basi_mi` tırnağı baştan arıyor. Tırnaksız girdi
`ham_emit` içindeki L011 denetimine gelmiyor. Tarayıcı kare işaretinde duruyor.

Öneri · Tanı dizininde L011'i iç denetim olarak işaretle ve bu yazımın
L013 verdiğini göster. Ham metin ön denetimi değişirse bu örneği yine sına.

## C220-002 · P000

`işlev f(){` → `P071 2 1`. Genel söz dizimi iletisi yerine ayrıştırıcı
kapanış eksikliğini bildiriyor. P000 özel tanı kaydedilmediğinde kullanılan yedek.

Öneri · Dizin üreticisinde P000 için yedek bilgisini göster. Kapanış
örneğini P071 altında tut. Özel tanıyı genel iletiyle değiştirme.

## C220-003 · T015

`işlev f(){ |x| x; }` → `P013 1 15`. Kapanış parametresinin tipini
denetlemeden önce ayrıştırıcı iki nokta istiyor. T015 sabiti yalnızca
ileti tablosunda geçiyor.

Öneri · Dizin üretiminde yalnız ileti tablosunda bulunan anahtarları
ayır. Bu satır için P013'e bağ ver. Tipli biçim `işlev f(){ |x: tam32| x; }`.

## C220-004 · T023

`ver;` → `P001 1 1`. Dönüş deyiminin konumunu incelemeden önce
ayrıştırıcı dosya düzeyinde tanım bekliyor. T023 sabiti yalnız ileti
tablosunda geçiyor.

Öneri · Dizin üretiminde T023 için P001'e bağ ver. Yeni bir üretim
yeri eklenirse önce doğrudan tanık iste. Sözlüğün ayrı ilk tanı listesi
bu dört davranış değiştiğinde kapıyı kırmızıya çevirir.

## C220-006 · T040 iki kez basılıyor

`kullan bulunmayan;` → `--checkdump` tek `T040 1 1` döndürüyor.
`--check` bir hata yazıyor. `--llvm` ise standart hata akışına aynı
`T040 1 1` satırını iki kez yazıyor. Her iki ret kodu da 1.
235 örnekte konum dökümlerinin farklı uzunlukta olduğu tek durum bu.

Öneri · Modül yükleme hatasını bir kez kaydet. Çıktıları karşılaştırırken
dosyayı, yolu ve konumu birlikte kullan. Aynı satırda farklı modül
adları varsa iki tanıyı birleştirme. Düzeltme sonrasında sözlükteki
notu ve `tek_tani` içindeki T040 çift satır beklentisini birlikte kaldır.

## C220-007 · Yazmaç kısıtını arka uç reddediyor

`işlev f(){ güvensiz { satıriçi_asm { mimari: arm64 şablon: "nop" bozulan("x0") } } }`

`--check` ve `--llvm` başarılı. Çıkan ara kodu
`clang -target aarch64-unknown-linux-gnu -x ir -c -o build/deneme.o -`
komutuna standart girdiden verince Clang kısıtı ayrıştıramıyor.
`bozulan("~{x0}")` ile aynı komut geçiyor.

Bu bir araç sınırı. P263 metin bekliyor, yazmaç kısıtının her
ayrıntısını doğrulamıyor. Sözlükte doğru biçimi gösterdim.
Öneri · Satır içi komut örneklerinde nesne üretimini son adım yap.
Bu örneği P263 için olumsuz arka uç sınaması olarak tut.
