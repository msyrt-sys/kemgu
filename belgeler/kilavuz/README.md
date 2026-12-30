# Bir siparişin yolculuğu

Bir çay ocağında siparişi alacak, tepsi sayısını bulacak ve mutfağa haber
göndereceksin. Her bölüm tek başına çalışır. Önce çıktıyı tahmin et.
Sonra [ilk programdaki](../kitap/01-baslangic.md) gibi kodu
`build/ana.kem` adıyla kaydet ve depo kökünde derle. Yedinci bölümde
aynı dizine bir dosya daha koyacaksın. Dokuzuncuda depo kökünden ayrılma.

[On iki uygulamayı](uygulamalar.md) kendi girdilerinle çalıştırabilirsin.
C, Rust veya Python biliyorsan [karşılık tablolarına](karsiliklar.md) bak.

| Siparişi al | Teslimata hazırlan |
|---|---|
| [01 · Değerler](#01--değerler) | [06 · Genel tipler](#06--genel-tipler) |
| [02 · İşlevler](#02--i̇şlevler) | [07 · Modüller](#07--modüller) |
| [03 · Yapılar ve çeşitler](#03--yapılar-ve-çeşitler) | [08 · Görev ve kanal](#08--görev-ve-kanal) |
| [04 · Seçimlik değer ve sonuç](#04--seçimlik-değer-ve-sonuç) | [09 · Dosya ve ağ](#09--dosya-ve-ağ) |
| [05 · Sahiplik ve bölge](#05--sahiplik-ve-bölge) | [10 · Sınama](#10--sınama) |

Her bölümün ikinci programında bir hata var. Onu ayrı kaydet ve
`build/kemgu --check build/ana.kem` ile tanıyı oku. Burada iletilerin
başlıklarını göreceksin. Derleyici ayrıca dosya adını, satır ve sütun
numaralarını gösterir. Düzeltmeyi yapıp aynı komutu yeniden çalıştır.

## 01 · Değerler

Masada 17 bardak var. Bir tepsi beş bardak taşıyor. Tam dolan tepsileri
ve son tepsiye kalan bardakları ayrı ayrı say. `tam32` işaretli bir
tamsayıdır. İkinci satırda derleyici tipi başlangıç değerinden bulur.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken bardak: tam32 = 17;
    değişken kapasite = 5;
    yazdir_tam(bardak / kapasite);
    yazdir_tam(bardak % kapasite);
    ver 0;
}
```
```cikti
3
2
```

İlk satır bölüm, ikincisi kalandır. Kapasiteyi 17 yapınca kalan sıfır
olur. Kapasite sıfır olursa iki işlem de tanımsız girdi alır ve program
ilkinde [panikle durur](../dil/panik.md). Son satırdaki sıfırı kabuk
çıkış kodu olarak alır.

### Sık hata · Sayıyı tırnak içine almak

<!-- ret T001 -->
```kemgu
işlev main() -> tam32 {
    değişken adet: tam32 = "17";
    ver 0;
}
```
```tani
hata[T001]: Tipler uyuşmuyor: beklenen tam32, bulunan metin. Değerin tipini düzeltin.
```

Tırnakları kaldır. Metin bir dosyadan geliyorsa önce sayı olarak
geçerli olduğunu denetle.

## 02 · İşlevler

Bu kez her tepsi dört bardak taşıyor. Yarım dolu tepsiyi de saymak
istiyoruz. Girdi sıfır veya pozitif olsun. Bölme işleminden önce üç
eklemek büyük girdilerde taşabilir. Kalanı sınarsak buna gerek kalmaz.

<!-- kos cikis=0 -->
```kemgu
işlev tepsi(n: tam32) -> tam32 {
    değişken adet = n / 4;
    eğer n % 4 == 0 { ver adet; }
    ver adet + 1;
}
işlev main() -> tam32 {
    yazdir_tam(tepsi(0));
    yazdir_tam(tepsi(9));
    ver 0;
}
```
```cikti
0
3
```

Okun sağındaki tip, çağıranın alacağı değeri gösterir. İlk `ver`
çalıştığında ikinciye geçilmez. Sekiz bardak için hangi satırdan
dönüleceğini bul.

### Sık hata · Bir argümanı unutmak

<!-- ret T010 -->
```kemgu
işlev tepsi(n: tam32) -> tam32 { ver n / 4; }
işlev main() -> tam32 {
    yazdir_tam(tepsi());
    ver 0;
}
```
```tani
hata[T010]: tepsi için argüman sayısı yanlış. 1 değer verin.
```

Çağrıda parantezlerin arasına bardak sayısını yaz.

## 03 · Yapılar ve çeşitler

Bir siparişin hem adedi hem birim fiyatı var. İptal haberi geldiğinde
ise ikisi de gereksiz. Birlikte gereken alanları `yapı` içinde tut.
Birbirinin yerine gelebilen haberleri `çeşit` ile ayır.

<!-- kos cikis=0 -->
```kemgu
yapı Kalem { adet: tam32; fiyat: tam32; }
çeşit Haber { Ekle(Kalem), Iptal }
işlev tutar(h: Haber) {
    eşleş h {
        Haber::Ekle(k) => { yazdir_tam(k.adet * k.fiyat); }
        Haber::Iptal => { yazdir_metin("iptal"); }
    }
}
işlev main() -> tam32 {
    değişken cay = Kalem { adet: 2, fiyat: 6 };
    tutar(Haber::Ekle(cay));
    tutar(Haber::Iptal);
    ver 0;
}
```
```cikti
12
iptal
```

`eşleş` ilk uyan kolu çalıştırır. Yalnız ilk kolda `k` adında bir
kalem var. İkinci kol sayesinde iptali bedava bir çayla karıştırmazsın.

### Sık hata · Alan adını karıştırmak

<!-- ret T009 -->
```kemgu
yapı Kalem { adet: tam32; }
işlev main() -> tam32 {
    değişken k = Kalem { adet: 2 };
    yazdir_tam(k.sayi);
    ver 0;
}
```
```tani
hata[T009]: Alan bulunamadı. Alan adını ve yapının tanımını denetleyin.
```

Alanı bildirildiği adla oku. Bu yapıda tek alan var, adı da `adet`.

## 04 · Seçimlik değer ve sonuç

Masadan hesap isteyen çıkmayabilir. Yokluğu `seçimlik` ile anlat.
Hesabı paylaşmak için kişi sayısı gerektiğinde çağırana neden
ilerleyemediğini de söyle. Bunun için `sonuç` kullan.

<!-- kos cikis=0 -->
```kemgu
işlev pay(kisi: seçimlik<tam32>) -> sonuç<tam32, metin> {
    eşleş kisi {
        hiç => { ver hata("masa boş"); }
        değer(n) => {
            eğer n <= 0 { ver hata("kişi sayısı geçersiz"); }
            ver tamam(48 / n);
        }
    }
}
işlev bildir(kisi: seçimlik<tam32>) {
    eşleş pay(kisi) {
        tamam(t) => { yazdir_tam(t); }
        hata(m) => { yazdir_metin(m); }
    }
}
işlev main() -> tam32 {
    bildir(değer(2));
    bildir(hiç);
    bildir(değer(0));
    ver 0;
}
```
```cikti
24
masa boş
kişi sayısı geçersiz
```

Son iki çağrı farklı bilgi taşıyor. Ölçülmeyen sayı ile yanlış girilen
sayıyı tek bir sıfıra indirirsen bu ayrımı kaybedersin. Bölme tam sayı
payını verir. Kalan paranın dağıtımı ayrı bir karardır.

### Sık hata · Yanlış kurucu seçmek

<!-- ret T020 -->
```kemgu
işlev kisi() -> seçimlik<tam32> {
    ver tamam(2);
}
işlev main() -> tam32 { ver 0; }
```
```tani
hata[T020]: Döndürülen değer işlevin dönüş tipine uymuyor. 'ver' ile bildirilen tipte bir değer döndürün.
```

Seçimlik değer için `değer` kurucusunu kullan. `tamam` başarı taşıyan
sonuç içindir.

## 05 · Sahiplik ve bölge

Bir fişle aynı siparişi iki kez teslim etme. Fişi yalnız bir kez
açabilirsin. İçinden çıkan sayıyı ise birden çok kez kullanabilirsin.

<!-- kos cikis=0 -->
```kemgu
işlev toplam() -> tam32 {
    değişken masa: Dizi<tam32> = [3, 5];
    değişken n = 0;
    için adet: masa { n = n + adet; }
    ver n;
}
işlev main() -> tam32 {
    // Fişi yalnız bir teslimat tüketebilir.
    değişken fis: tekkez<tam32> = tekkez_olustur(toplam());
    değişken adet = kullan(fis);
    yazdir_tam(adet);
    ver 0;
}
```
```cikti
8
```

`masa` işlevin içinde kalır. Çağırana yalnız toplam gider. Derleyici
dizi için ayırdığı belleği yerel bir bölgede tutabilir ve bölge kapanınca
topluca bırakabilir. Diziyi döndürseydin belleğin çağıranda da yaşaması
gerekirdi. [Bölgenin ömrü](../kitap/04-bellek.md) ile fişi bir kez
tüketme kuralı ayrı konulardır. İptalde fişi açmadan `imha` ile bırak.

### Sık hata · Fişi ikinci kez açmak

<!-- ret L002 -->
```kemgu
işlev main() -> tam32 {
    değişken fis = tekkez_olustur(8);
    yazdir_tam(kullan(fis));
    yazdir_tam(kullan(fis));
    ver 0;
}
```
```tani
hata[L002]: Taşınmış değer yeniden kullanıldı. Son kullanımdan sonra taşıyın.
```

İlk tüketimin sonucuna bir ad ver. İki satırda da o sayıyı yazdır.

## 06 · Genel tipler

Bazı masaların numarası, bazılarının adı var. Aynı seçim işini iki kez
yazmak yerine tipi çağrıya bırak. `T` her çağrıda tek bir tipi gösterir.

<!-- kos cikis=0 -->
```kemgu
işlev sec<T>(dolu: mantıksal, ilk: T, yedek: T) -> T {
    eğer dolu { ver yedek; }
    ver ilk;
}
işlev main() -> tam32 {
    değişken no: tam64 = 8589934592;
    yazdir_tam64(sec(yanlış, no, no + 1));
    yazdir_metin(sec(doğru, "cam", "bahçe"));
    ver 0;
}
```
```cikti
8589934592
bahçe
```

İlk çağrı 32 bite sığmayan bir sayıyı korur. İkincisi metin döndürür.
Gövde iki değeri karşılaştırmadan birini seçebilir. Her tipin bir
`fiyat` alanı olduğunu varsayamazsın. Ortak davranış gerekiyorsa
[özellik sınırına](../kitap/11-generic.md) bak.

### Sık hata · Bilinmeyen alanı okumak

<!-- ret T007 -->
```kemgu
işlev fiyat<T>(x: T) -> tam32 {
    ver x.fiyat;
}
işlev main() -> tam32 { ver 0; }
```
```tani
hata[T007]: T için 'fiyat' bulunamadı. Alıcının özellik sınırını denetleyin.
```

Yalnız sipariş kalemleriyle çalışacaksan parametreyi doğrudan
üçüncü bölümdeki `Kalem` tipiyle tanımla.

## 07 · Modüller

Üç tedarikçiden fiyat aldın. En küçük fiyatı bulma işini kasadan ayır.
Aşağıdaki dosya başlıklarından sonra gelen satırları aynı dizindeki
iki dosyaya böl. Yalnız `ana.kem` dosyasını derle.

<!-- kos cikis=0 -->
```kemgu
// dosya: ana.kem
kullan pazar::{teklif};
işlev main() -> tam32 {
    yazdir_tam(teklif(18, 11, 14));
    ver 0;
}
// dosya: pazar.kem
kullan stdlib::temel::karsilastir::{en_kucuk_uc};
genel işlev teklif(a: tam32, b: tam32, c: tam32) -> tam32 {
    ver en_kucuk_uc(a, b, c);
}
```
```cikti
11
```

`genel` adı dışarı açar. Süslü ayraç çağıranın hangi adı alacağını
gösterir. Fiyat seçme yöntemi değişirse yalnız ikinci dosyayı düzenle.
[Karşılaştırma modülü](../../stdlib/temel/karsilastir.kem) aynı çağrının
en büyük değeri veren karşılığını da içerir.

### Sık hata · Özel adı içe aktarmak

<!-- ret T041 -->
```kemgu
// dosya: ana.kem
kullan pazar::{teklif};
işlev main() -> tam32 { yazdir_tam(teklif()); ver 0; }
// dosya: pazar.kem
işlev teklif() -> tam32 { ver 11; }
```
```tani
hata[T041]: Bu ad modül dışına kapalı. Modülün 'genel' olarak sunduğu bir ad kullanın.
hata[T002]: teklif bu kapsamda tanımlı değil. Yazımı ve içe aktarmaları denetleyin.
```

İkinci dosyadaki işlevin başına `genel` ekle. İçe aktarma tek başına
görünürlüğü değiştirmez.

## 08 · Görev ve kanal

Mutfak yedi masanın her birine yedişer bardak ayırsın. Ana görev
mutfaktan bir sayı bekliyor. Sonucu yazdırma işi yalnız ana görevde
kalsın ki satır sırası görevlerin hızına bağlı olmasın.

<!-- kos cikis=0 -->
```kemgu
işlev hazirla(k: kanal<tam32>, masa: tam32) -> tam32 {
    kanal_gönder(k, masa * 7);
    ver 0;
}
işlev main() -> tam32 {
    değişken haber: kanal<tam32> = kanal_oluştur(1);
    eşleş görev_başlat(|| hazirla(haber, 7)) {
        tamam(g) => {
            yazdir_tam(kanal_al(haber));
            ver görev_birleştir(g);
        }
        hata(m) => { yazdir_metin(m); ver 1; }
    }
}
```
```cikti
49
```

Kanal bir öğe tutabilir. Kanal boşsa alıcı bekler. Görev başlamadıysa
mesaj beklemek programı kilitler. Bu yüzden alıcı yalnız başarı kolunda
çalışır. Mesaj bardak sayısını, birleştirme ise görevin dönüş kodunu verir.

### Sık hata · Alıcı ucundan göndermek

<!-- ret DRF007 -->
```kemgu
işlev main() -> tam32 {
    değişken k: kanal<tam32> = kanal_oluştur(1);
    kanal_gönder(alan(k), 7);
    ver 0;
}
```
```tani
hata[DRF007]: Alan ucundan gönderim yapılamaz. Gönderen ucunu veya kanalı kullanın.
```

Gönderirken `gönderen(k)` ucunu kullan veya kanalı doğrudan ver.

## 09 · Dosya ve ağ

Kasaya gelen bildirimin biçimi bir ASCII basamağı, iki nokta ve metin
olsun. Basamak yükün UTF-8 bayt sayısını verir. [Örnek dosyada](duyuru.txt)
sonda satır sonu yok. Yük 1 ile 9 bayt arasında tek satırdır. Sabit
bir dosya kullan. Metin ilk sıfır baytında kesildiği için ayrıca dosya
boyutuna bak. Bu iki ölçüm arasında dosyanın değişmediğini varsayıyoruz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken yol = "belgeler/kilavuz/duyuru.txt";
    eğer arg_sayi() == 2 { yol = arg_al(1); }
    değişken s = dosya_oku(yol);
    eğer değil metin_gecerli(s) { yazdir_metin("okunamadı"); ver 1; }
    değişken n = metin_uzunluk(s);
    eğer n < 2 veya metin_kes(s, 1, 1) != ":" {
        yazdir_metin("başlık"); ver 1;
    }
    değişken boy = metin_kes(s, 0, 1);
    eğer n == 2 veya dosya_boyut(yol) != (n olarak tam64)
        veya metin_icerir(s, kod_metin(10)) veya metin_icerir(s, kod_metin(13))
        veya boy != tam_metin((n - 2) olarak tam64) {
        yazdir_metin("uzunluk"); ver 1;
    }
    yazdir_metin(metin_kes(s, 2, n - 2));
    ver 0;
}
```
```cikti
çay
```

İlk harf olan `ç` iki bayt tutar. Bu yüzden üç harfin önünde dört
yazıyor. TCP de bayt taşır. Gönderici bildirimi iki parçaya bölebilir,
alıcı tek okumada ikisini birden görebilir. Kapıdaki yerel taşıyıcı tek
bildirim için bağlantı kapanana kadar okur ve aldığı dosyanın yolunu
programa verir. Sürekli açık bir bağlantıda önce iki baytlık başlığı,
ardından bildirilen kadar yükü biriktir. [Ağ modülünde](../../stdlib/ag.kem)
`al` tek çağrıda istenenden az veri döndürebilir.

### Sık hata · Dosya yolunu tutamaç sanmak

<!-- ret T001 -->
```kemgu
işlev main() -> tam32 {
    dosya_kapat("duyuru.txt");
    ver 0;
}
```
```tani
hata[T001]: Tipler uyuşmuyor: beklenen DosyaTutamacı, bulunan metin. Değerin tipini düzeltin.
```

Tek çağrıda okuma yapan `dosya_oku` kullanıyorsan kapanış çağrısını
kaldır. Kendin açtığın dosyada ise açma işleminden gelen tutamacı ver.

## 10 · Sınama

Beş gözlü bir rafta hangi gözleri kullanabiliriz? İlk ve son geçerli
indisin yanına iki komşu geçersiz indisi ekle. Beklentileri işlevin
formülüyle yeniden hesaplarsan aynı hatayı iki yerde yapabilirsin.

<!-- kos cikis=0 -->
```kemgu
işlev uygun(i: tam32) -> mantıksal { ver i >= 0 ve i < 5; }
işlev main() -> tam32 {
    değişken giris: Dizi<tam32> = [-1, 0, 4, 5];
    değişken beklenen: Dizi<mantıksal> = [yanlış, doğru, doğru, yanlış];
    değişken i = 0;
    için goz: giris {
        eğer uygun(goz) != beklenen[i] {
            yazdir_tam(goz);
            ver 1;
        }
        i = i + 1;
    }
    yazdir_tam(i);
    ver 0;
}
```
```cikti
4
```

Üst sınırı da içeri alacak şekilde karşılaştırmayı değiştir. Program
ilk uyuşmazlıkta 5 yazar ve 1 ile çıkar. Eski koşulu geri koyunca
çıktı yine geçen örnek sayısı olur. Sınamanın hatayı gerçekten
yakaladığını böyle görebilirsin.

### Sık hata · Sayacı koşul olarak kullanmak

<!-- ret T021 -->
```kemgu
işlev main() -> tam32 {
    değişken hatalar = 1;
    eğer hatalar { ver 1; }
    ver 0;
}
```
```tani
hata[T021]: Koşul mantıksal değil. Doğru ya da yanlış üreten bir karşılaştırma yazın.
```

Sıfırdan farklı olup olmadığını açıkça karşılaştır. `eğer` bir
mantıksal değer bekler.
