# İlk projeni kur, sına ve paylaş

Bir dükkân altışar ürün alan koliler gönderiyor. Önce kaç koli
gerektiğini bulan bir araç yaz. Sonra fiyatı ayrı bir kitaplıkta
hesapla ve ikisini aynı programda kullan. Klasörler birbirinden
bağımsız olacak.

## Paketi aç ve kur

Yalnız güvendiğin, kendi Linux mimarin için hazırlanmış ilk saat
arşiviyle başla. [Kurulum gereksinimlerine](../tools/kurulum/Kurulum.md)
ek olarak GNU make 4, Bash ve grep gerekir. Paket, komut satırı
derleyicisini getirir. Aşağıdaki yapım, sınama ve belge tariflerini
bu sayfadan oluşturacaksın. Depo veya ağ bağlantısı gerekmez.

Arşiv dışında boş bir dizinde başla. Aynı terminalde kutuları sırayla
uygula. Bir komut hata verirse dur. Sağlama listesi aktarım hatalarını
bulmaya yarar. Son satırda `1.0.0-aday1` görmelisin.

```shell
tar -xzf "kemgu-ilk-1.0.0-aday1-$(uname -m)-linux.tar.gz"
(cd "kemgu-ilk-1.0.0-aday1-$(uname -m)-linux" && sha256sum --quiet -c SHA256SUMS)
"./kemgu-ilk-1.0.0-aday1-$(uname -m)-linux/kur.sh" --hedef "$HOME/.local/kemgu"
export PATH="$HOME/.local/kemgu:$PATH"
kemgu surum
```

## Ortak yapım tarifi

Kurulu Linux paketinin komutunu kullan. Her projede iki giriş dosyası
var. Biri kullanıcıya sonucu verir, diğeri yanlış sonuçta 1 ile çıkar.
GNU make hangisinin yeniden derleneceğine dosyaların değişim zamanına
göre karar verir. Aşağıdaki tarifte satır başındaki `>` işaretlerini koru.

```shell
cat > sablon.mk <<'YAP'
SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c
.RECIPEPREFIX := >
.DELETE_ON_ERROR:
.PHONY: sina
program: ana.kem $(moduller) Makefile
>kemgu derle ana.kem -o program
sinama: sina.kem $(moduller) Makefile
>kemgu derle sina.kem -o sinama
sina: sinama
>./sinama
API.md: $(moduller) Makefile
>grep -h '^/// ' $(moduller) | cut -c5- > API.md
YAP
```

Her modülün başındaki üç eğik çizgi ve bir boşlukla başlayan satırlar
Markdown belgesine geçer. Genel işlevin neyi kabul ettiğini burada yaz.

## 1. Komut satırından koli sayısı

Sıfır ürün için boş koli gönderme. Sayıyı en çok altı rakamla sınırla.
Böylece beş eklerken tam32 aralığını aşmazsın.

```shell
mkdir arac
printf '%s\n' 'moduller := koli.kem' > arac/Makefile
cat sablon.mk >> arac/Makefile
cat > arac/koli.kem <<'KEM'
/// # Koli sayısı
/// koli_say(adet) 0 ile 999999 ürün için gereken altılı koli sayısını verir.
genel işlev koli_say(adet: tam32) -> tam32 {
    ver (adet + 5) / 6;
}
KEM
cat > arac/ana.kem <<'KEM'
kullan koli::{koli_say};

işlev oku() -> tam32 {
    eğer arg_sayi() != 2 { ver -1; }
    değişken s = arg_al(1);
    eğer metin_uzunluk(s) == 0 veya metin_uzunluk(s) > 6 { ver -1; }
    için b: metin_baytlari(s) {
        eğer b < 48 veya b > 57 { ver -1; }
    }
    ver metin_tam(s) olarak tam32;
}

işlev main() -> tam32 {
    değişken adet = oku();
    eğer adet < 0 {
        yazdir_metin("Bir ile altı basamak arasında bir doğal sayı ver.");
        ver 1;
    }
    yazdir_tam(koli_say(adet));
    ver 0;
}
KEM
cat > arac/sina.kem <<'KEM'
kullan koli::{koli_say};
işlev main() -> tam32 {
    eğer koli_say(17) != 3 { ver 1; }
    eğer koli_say(0) != 0 { ver 1; }
    eğer koli_say(7) != 2 { ver 1; }
    yazdir_metin("Koli geçti");
    ver 0;
}
KEM
```

Derle ve 17 ürün için üç koli gerektiğini doğrula. Sınama başarılıysa
“Koli geçti” yazısını görürsün. Sıfır ve yedi ürün denemeleri, boş
koli sayma ve son ürünü dışarıda bırakma hatalarını yakalar.
Son komut ürettiğin belgeyi gösterir.

```shell
(cd arac && make -s program)
./arac/program 17
(cd arac && make -s sina)
(cd arac && make -s API.md)
cat arac/API.md
```

## 2. Başka projelerde de kullanacağın fiyat kitaplığı

Her siparişte 5 lira sabit ücret, her koli için 7 lira var. Kitaplık
tek bir kaynak modülü. Yanındaki küçük program, bu modülü kullanan
bir müşterinin nasıl çağrı yapacağını gösteriyor. İki koli için
19, ardından “Fiyat geçti” görmelisin. Sıfır koli taban ücretini,
166667 koli ise aracın kabul ettiği en büyük siparişi sınar.

```shell
mkdir kitaplik
printf '%s\n' 'moduller := fiyat.kem' > kitaplik/Makefile
cat sablon.mk >> kitaplik/Makefile
cat > kitaplik/fiyat.kem <<'KEM'
/// # Gönderi ücreti
/// ucret(sayi) 0 ile 166667 koli için 5 lira taban ve koli başına 7 lira alır.
genel işlev ucret(sayi: tam32) -> tam32 {
    ver 5 + sayi * 7;
}
KEM
cat > kitaplik/ana.kem <<'KEM'
kullan fiyat::{ucret};
işlev main() -> tam32 {
    yazdir_tam(ucret(2));
    ver 0;
}
KEM
cat > kitaplik/sina.kem <<'KEM'
kullan fiyat::{ucret};
işlev main() -> tam32 {
    eğer ucret(2) != 19 { ver 1; }
    eğer ucret(0) != 5 { ver 1; }
    eğer ucret(166667) != 1166674 { ver 1; }
    yazdir_metin("Fiyat geçti");
    ver 0;
}
KEM
(cd kitaplik && make -s program)
./kitaplik/program
(cd kitaplik && make -s sina)
(cd kitaplik && make -s API.md)
cat kitaplik/API.md
```

## 3. İki modülü birleştir

Kaynakların bu andaki kopyalarını al. İlk iki projedeki değişiklikler
bu kopyalara kendiliğinden geçmez. On dokuz ürün üç koliye sığmaz.
Dördüncü koliyle toplam 33 lira olur. Sınama ayrıca tam dolan
üçüncü koliyi ve beşinci kolinin ilk ürününü kontrol eder.

```shell
mkdir sevkiyat
printf '%s\n' 'moduller := koli.kem fiyat.kem' > sevkiyat/Makefile
cat sablon.mk >> sevkiyat/Makefile
cp arac/koli.kem kitaplik/fiyat.kem sevkiyat/
cat > sevkiyat/ana.kem <<'KEM'
kullan koli::{koli_say};
kullan fiyat::{ucret};
işlev main() -> tam32 {
    yazdir_tam(ucret(koli_say(19)));
    ver 0;
}
KEM
cat > sevkiyat/sina.kem <<'KEM'
kullan koli::{koli_say};
kullan fiyat::{ucret};
işlev main() -> tam32 {
    eğer ucret(koli_say(19)) != 33 { ver 1; }
    eğer ucret(koli_say(18)) != 26 { ver 1; }
    eğer ucret(koli_say(25)) != 40 { ver 1; }
    yazdir_metin("Sevkiyat geçti");
    ver 0;
}
KEM
(cd sevkiyat && make -s program)
./sevkiyat/program
(cd sevkiyat && make -s sina)
(cd sevkiyat && make -s API.md)
cat sevkiyat/API.md
```

“Sevkiyat geçti” satırından sonra belgede önce koli sayısını, sonra
gönderi ücretini görmelisin. Sınama 1 ile biterse o dizindeki sınama
kaynağında beklediğin sayı ile programın yazdığı sayıyı karşılaştır.

## Paylaş ve alıcı gibi dene

Yalnız dört kaynağı, yapım tarifini ve ürettiğin belgeyi paketle.
Böylece alıcı programı kendi makinesinde derleyebilir. Burada alıcıyı
boş bir dizinle temsil ediyoruz. Aynı paketin kurulu olduğu diğer
makineye yalnız sevkiyat arşivini taşımak yeterli.

```shell
(cd sevkiyat && tar -czf ../sevkiyat.tar.gz ana.kem sina.kem koli.kem fiyat.kem Makefile API.md)
mkdir alici
tar -xzf sevkiyat.tar.gz -C alici
(cd alici && make -s -B program sina API.md)
./alici/program
cat alici/API.md
```

`-B` tüm ürünleri yeniden oluşturur. Beklenenler “Sevkiyat geçti”,
33 ve iki başlıklı belge. Şimdi alıcının giriş dosyasındaki siparişi
18 ürüne indir. Aşağıdaki kutu yalnız bu dosyanın yerine geçer.

```shell
cat > alici/ana.kem <<'KEM'
kullan koli::{koli_say};
kullan fiyat::{ucret};
işlev main() -> tam32 {
    yazdir_tam(ucret(koli_say(18)));
    ver 0;
}
KEM
(cd alici && make -s program sina API.md)
(cd alici && ./program)
```

Bu kez üç koli için 26 lira görmelisin. Sınama hâlâ 19 ürünlük
siparişi deniyor. Yalnız ana program yeniden derlenir, sınama tekrar
çalışır. Ortak modülü düzenlersen iki ikili ve belge de yenilenir.
Bir modül eklediğinde adını yapım tarifinin ilk satırına ekle.
Derleyiciyi değiştirdiğinde veya eski tarihli kaynakları geri
koyduğunda alıcının yaptığı gibi tüm ürünleri yeniden oluştur.
