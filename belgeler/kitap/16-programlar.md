# Okunacak programlar

Bir örneğin girişini [programlar](../../test/ornekler/programlar)
altındaki `ana.kem` dosyasında bulabilirsin. Önce `isle` işlevine bak.
Aşağıdaki Bash komutlarını depo kökünde çalıştır. `kur` örneği derler,
`dene` ise hem derler hem de tek bir metin verir.

```sh
make -j2 build/kemgu build/kdl_runtime.o
kur() {
    build/kemgu --llvm "test/ornekler/programlar/$1/ana.kem" > "build/$1.ll" &&
    clang -O1 "build/$1.ll" build/kdl_runtime.o -pthread -lm -o "build/$1"
}
dene() {
    kur "$1" && "build/$1" "$2"
}
```

Her aracın `--dosya YOL` seçeneği de var. `--dosya -` standart girdiyi
sonuna kadar okur. `--akis` ile aynı sürece birden çok istek yollayabilirsin.
Her istekte ondalık bayt sayısı, LF ve o kadar UTF-8 baytı gönder.
Cevapta önce durum kodu, bir boşluk ve aynı biçimde çerçevelenmiş metin
gelir. Örneğin bu tek satırın neden 4 verdiğini 09. ders anlatıyor.

<!-- kos cikis=0 -->
```kemgu
kullan test::ornekler::programlar::ortak::{say};
işlev main() -> tam32 {
    yazdir_metin(say(metin_uzunluk("çay")));
    ver 0;
}
```
```cikti
4
```

## Komut satırından metin al

Argüman, programı başlatırken verdiğin değerdir. `arg_sayi()` program
adını da sayar. `arg_al(0)` o adı verir. İlk kullanıcı değerini
okumadan önce sayıyı denetle. İlk dersteki gibi derle.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    eğer arg_sayi() == 2 {
        yazdir_metin(arg_al(1));
    } değilse {
        yazdir_metin("Bir ad ver.");
    }
    ver 0;
}
```
```cikti
Bir ad ver.
```

Bu çıktı argümansız çağrı içindir. `build/merhaba.exe "Ali Can"`
ile dene. Kabuk tırnak içini tek değer olarak iletir. Çıktı `Ali Can` olur.

## Boş dosyayı okuma hatasından ayır

Tutamaç, açtığın dosyayı gösteren değerdir. `dosya_ac` yerleşiktir.
Tutamaç denetimini [dosya modülünden](../stdlib/dosya.md) al.
Geçerli tutamacı bir kez kapat. `dosya_oku` ise yolu alır ve
dosyayı kendisi açar. Yalnız dönen metne bakarsan boş dosyayla
okuma hatasını karıştırabilirsin.

Bu örneği okuma sırasında değişmeyen küçük, normal metin dosyalarında
kullan. Önce açmayı dene. Sonra boyutu okunan bayt sayısıyla karşılaştır.
Dosya iki açılış arasında değişirse bu yöntem güvence vermez.

<!-- kos cikis=0 -->
```kemgu
kullan stdlib::dosya::{handle_gecerli_mi};
işlev durum(yol: metin) -> metin {
    değişken h = dosya_ac(yol, "okuma");
    eğer değil handle_gecerli_mi(h) { ver "okunamadı"; }
    dosya_kapat(h);
    değişken n = dosya_boyut(yol);
    eğer n < 0 { ver "okunamadı"; }
    değişken s = dosya_oku(yol);
    eğer (metin_uzunluk(s) olarak tam64) != n { ver "eksik okuma"; }
    eğer n == 0 { ver "boş dosya"; }
    ver s;
}
işlev main() -> tam32 {
    değişken yol = "";
    eğer arg_sayi() == 2 { yol = arg_al(1); }
    yazdir_metin(durum(yol));
    ver 0;
}
```
```cikti
okunamadı
```

Yol vermezsen boş yol açılamaz. Yeni bir boş dosyanın yolunu verince
`boş dosya` görürsün. Dosyaya satır sonu eklemeden `çay` yazıp yeniden
çalıştır. Dört bayt okunur ve `çay` yazılır.

## Metin ve dil

**JSON** · 09 ve 10. derslerdeki bayt konumlarıyla hata taşımayı birlikte izle.
`dene json $'al /kent/0\n{"kent":["Van"]}'` ilk öğeyi döndürür. İlk satıra
`girinti` veya `yaz` koyarak belgeyi biçimlendir. Sayı yazımı korunur.
Dizgi kaçışlarını standart kitaplık okur. İç içe geçme sınırı 64’tür.

**Markdown** · 02. dersteki dallanmaları önce bloklarda sonra satır içinde izle.
`dene markdown $'# Not\n- **önemli**\n- <etiket>'` başlık ve liste üretir.
Bu alt küme paragraf, alıntı, kod çiti ve basit bağlantıları da tanır.
İç içe vurguyu ve iç içe listeleri desteklemez.

**Desen** · 03. dersteki çeşitler ve eşleşme bir karakteri, iki satırlı
tablo ise metnin tamamını sınar. `dene desen $'a[b-d]+.?\nabcc'` 1 verir.
İlk satır ASCII desenidir. Nokta, tek aralık, ters aralık, kaçış,
`?`, `+` ve `*` kullanabilirsin. Gruplama yoktur.

**Hesap tablosu** · 04. dersteki değiştirilebilir başvuru üzerinden
ziyaret durumunu izle. `dene tablo $'A1=2+B2*3\nB2=(9-5)/2'` önce B2’yi
hesaplar. Başvuruyu A1’e çevirerek döngü tanısını gör. Hücre adları
bir büyük Latin harfi ve pozitif sayıdır. Dört işlem tamsayılarla yapılır.

**Betik** · 02 ve 10. dersler için `dene betik '0 !s 4 [ kopya $s + !s 1 - ] at $s'`
komutunu dene. `!s` tepeyi saklar, `$s` değeri geri yükler. Köşeli
parantezler tepe sıfır olana kadar yineler. Sonuç 10’dur. Sözcükler
boşlukla ayrılır. 100.000 adım dolunca işlem durur.

## Veri ve kurallar

**Sıkıştırma** · 09. dersteki baytları önce 255 baytlık LZ penceresinde,
sonra Huffman ağacında izle. `kur sikistir` sonrasında
`kod=$(build/sikistir +abcabcabcabc)` ve `build/sikistir "-$kod"` ile
metni geri al. Onaltılık gösterim taşıma içindir. Girdi sınırı 65.536 bayt.

**Depo** · 05 ve 10. derslerdeki kaynak kapatma ve hatadan dönme yollarını
incele. `kur depo` sonrasında `(cd build && ./depo 'K ad Ece' && ./depo 'A ad')`
iki süreçte aynı günlüğü kullanır. `S ad` siler, `D` daraltır. Boşluksuz
anahtar ve değer kullan. Tek yazıcı ve 1 MiB günlük sınırı vardır.
Son LF’si eksik kaydı yok saymak güç kesintisinde kalıcılık garantisi vermez.

**Satranç** · 03 ve 06. derslerden sonra
`dene satranc $'3\nrnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -'`
ile 8.902 yaprağı say. İkinci satır FEN konumudur. İlk satıra `a2`
yazarsan iki yarım hamlelik malzeme araması çalışır. Rok, geçerken alma
ve terfi hesaba katılır. Tekrar geçmişi ve elli hamle beraberliği izlenmez.

**Satır farkı** · 04. dersteki dizileri kullanarak en uzun ortak alt diziyi
bul. `dene fark $'a\nb\036c\nb\036a\nd'` taban, sol ve sağ belgesini
birleştirir. İki belge verirsen değişiklikleri görürsün. Ayırıcı 30.
bayttır. Kesişen farklı değişiklikler ilk çakışma satırını bildirir.

## Eşzamanlılık ve iletişim

**Işın izleyici** · 07. dersteki kanalla tek indisli pikselleri taşı.
`kur isin && build/isin '256 -50' > build/kure.ppm` iki küreyi P3 olarak
yazar. İlk sayı kare görüntünün kenarı, ikincisi ilk kürenin yatay kaymasıdır.
İki görev aynı diziyi değiştirmeden çıktı sırasını korur.

**HTTP** · 05 ve 08. dersler için yerel bir test dizini kur.
`kur http && mkdir -p build/www && echo merhaba > build/www/a.txt`
sonrasında `(cd build && python3 -B ../tests/programlar/dinle.py ./http)`
çalıştır. Başka bir terminalde `build/http 'al PORT a.txt'` yazarken PORT
yerine basılan sayıyı koy. Python yalnız 127.0.0.1’de bağlantıyı kabul eder.
KEMGU GET ve HEAD isteklerini yanıtlar. Sadece kendi düz metin dosyalarını
içeren, sembolik bağ olmayan bir www dizini kullan.

**Zamanlayıcı** · 11. dersteki özellik sınırını öbek sıralamasında bul.
`dene zaman '7 100'` tohum 7 ile 100 iş üretir. Önce bitiş zamanı,
meşgul süre, toplam bekleme ve en uzun bekleme görünür. Ardından en
kalabalık kuyruğun boyu ve yürütme sırasının sayısal özeti gelir.

## Üç ek okuma

**Takvim** · 06. dersteki modül sınırını takip et. `dene takvim '2024 2 29'`
Per verir. Günü çıkarınca ayı HTML tablosu olarak görürsün. Hücrelerin
etiketlerini Markdown aracının `sar` işlevi oluşturur.

**Taş alma oyunu** · 02. dersteki döngüyü izleyerek `dene oyun '10 7 2 3'`
ile 10 taştan önce 2, sonra 3 al. İkinci sayı bilgisayarın tohumudur.
Son taşı alan kazanır. Sıra sendeyse komuta bir hamle daha ekle.
`dene oyun 'incele 8 1 2 3'` her konumda kazandıran en küçük hamleyi
veya 0 gösterir. Rastgele seçim işlevi zamanlayıcıdan gelir.

**Assembler ve sanal makine** · 03 ve 06. dersleri birlikte okumak için
`dene sanal $'it 3\nit 7\nçarp\nyaz\ndur'` ile 21 üret. `:ad` etiketine
`git ad` ile koşulsuz, `sıfır ad` ile tepeden sıfır çekince atla.
`koy 0` ve `al 0` ilk yazmaca erişir. Aritmetiği tablo ve betikle paylaşır.

## Denetleme

`make -f Makefile -f tests/drivers/mk/94-programlar.mk calistir_programlar`
kısa kâhini çalıştırır. Aynı komutta son hedefi `programlar94-genis`
yaparak her aracı dört kipte dene.

## Programın bir işlevini çağır

`ana.kem` komut satırını okur. [Takvim işlevini](12-stdlib.md#bir-ayın-günlerini-say)
kullandığın gibi diğer programların yardımcılarını da doğrudan alabilirsin.
`hesap` önce işlemi, sonra iki `tam64` sayıyı alır. Bölmeyi `"/"` ile seç.
`bicim` bir satırın içindeki işaretleri HTML etiketlerine dönüştürür.

<!-- kos cikis=0 -->
```kemgu
kullan test::ornekler::programlar::betik::aritmetik::{hesap};
kullan test::ornekler::programlar::markdown::satirici::{bicim};
işlev main() -> tam32 {
    eşleş hesap("/", 9, 3) {
        tamam(n) => { yazdir_tam64(n); }
        hata(m) => { yazdir_metin(m); }
    }
    yazdir_metin(bicim("**üç**"));
    ver 0;
}
```
```cikti
3
<strong>üç</strong>
```

## Alıştırma 1

Takvim modülünden yararlan. 1900 ve 2000 yıllarının şubat ayları
kaç gün sürer? Yüzyıllar arasındaki farkı artık yıl kuralıyla açıkla.

[Çözümü aç](cozumler.md#ders-16-1)

## Alıştırma 2

Betik modülünün aritmetik işlevine 8 ve 0 ver. Bölme hatasını
programı durdurmadan nasıl gösterebilirsin?

[Çözümü aç](cozumler.md#ders-16-2)

## Alıştırma 3

Markdown modülüne `**a & b**` ver. Etiketi üretirken hangi karakter
kaçırılır? Çıktının tamamını yazdır.

[Çözümü aç](cozumler.md#ders-16-3)

[Sonraki bölüm · Hızlı program yazmak](17-hizli-program.md)
