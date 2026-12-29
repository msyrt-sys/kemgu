# Veriyi modelleme

[Önceki derste](02-akis.md) elimizde hep ölçüm vardı. Peki sensör
bağlantısı kesilirse ne yazdıracağız? Sıfır geçerli bir sıcaklık
olabilir. Eksik ölçümü ayrı bir durumla gösterelim.

## Bir ölçümü ve bir kesintiyi göster

[İlk dersteki](01-baslangic.md) gibi programı kaydet ve çalıştır.
İki `goster` çağrısının çıktısını karşılaştır.

<!-- kos cikis=0 -->
```kemgu
yapı Olcum { ad: metin; sicaklik: tam32; }
çeşit Bildirim { Oku(Olcum), Kesik }
işlev goster(b: Bildirim) {
    eşleş b {
        Bildirim::Oku(o) => { yazdir_metin(o.ad); yazdir_tam(o.sicaklik); }
        Bildirim::Kesik => { yazdir_metin("bağlantı yok"); }
    }
}
işlev main() -> tam32 {
    değişken oda: Olcum = Olcum { ad: "mutfak", sicaklik: 19 };
    goster(Bildirim::Oku(oda));
    goster(Bildirim::Kesik);
    ver 0;
}
```
```cikti
mutfak
19
bağlantı yok
```

İlk çağrı oda adını ve sıcaklığı ayrı satırlara yazdı. İkinci çağrı
yalnız bağlantı durumunu bildirdi. `yapı` ad ve sıcaklığı bir araya
getirir. `çeşit` iki seçenek sunar. `Oku` bir ölçüm taşır, `Kesik`
taşımaz. `eşleş` hangi alanlara erişebileceğini belirler.

## Bir harf kaç bayt?

Dizgide kaçış yoktur. `\n` iki karakterdir. Satır sonu
üretmek için `kod_metin(10)` kullan. `metin_uzunluk` UTF-8 baytlarını
sayar. `ç` tek harftir ama iki bayt tutar.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin("a\nb");
    yazdir_tam(metin_uzunluk("ç"));
    ver 0;
}
```
```cikti
a\nb
2
```

## Yokluk ve hata

Boş bir diziden ilk ölçümü iste. Ardından diziye 18 ekle ve yeniden
oku. Hangi çağrı hata metnini yazdırır?

<!-- kos cikis=0 -->
```kemgu
işlev ilk(d: Dizi<tam32>) -> seçimlik<tam32> {
    eğer dizi_boyut(d) == 0 { ver hiç; }
    ver değer(dizi_al(d, 0));
}
işlev oku(d: Dizi<tam32>) -> sonuç<tam32, metin> {
    eşleş ilk(d) {
        değer(n) => { ver tamam(n); }
        hiç => { ver hata("ölçüm yok"); }
    }
}
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = dizi_olustur(0);
    eşleş oku(d) {
        tamam(n) => { yazdir_tam(n); }
        hata(m) => { yazdir_metin(m); }
    }
    dizi_ekle(d, 18);
    eşleş oku(d) {
        tamam(n) => { yazdir_tam(n); }
        hata(m) => { yazdir_metin(m); }
    }
    ver 0;
}
```
```cikti
ölçüm yok
18
```

İlk okumada dizi boştur. `ilk` işlevi `hiç` verir. `oku` bunu
bir açıklamayla birlikte `hata` dalına taşır. İkinci okumada
`değer(18)` gelir ve çağıran `tamam` dalında sayıyı yazdırır.

Yalnız varlığı bilmek için `seçimlik<T>`, yokluğun nedenini de
taşımak için `sonuç<T, H>` kullan. Burada `T` sayı, `H` metindir.

## Kendini içeren veri

Bir toplama işleminin terimleri yine toplama olabilir. Böyle bir çeşit
kendini `Dizi<T>` üzerinden içerir.

<!-- kos cikis=0 -->
```kemgu
çeşit Ifade { Sayi(tam32), Topla(Dizi<Ifade>) }

işlev hesapla(e: Ifade) -> tam32 {
    eşleş e {
        Ifade::Sayi(n) => { ver n; }
        Ifade::Topla(terimler) => {
            değişken toplam: tam32 = 0;
            için t: terimler { toplam = toplam + hesapla(t); }
            ver toplam;
        }
    }
}

işlev main() -> tam32 {
    değişken ic = Ifade::Topla([Ifade::Sayi(2), Ifade::Sayi(3)]);
    yazdir_tam(hesapla(Ifade::Topla([ic, Ifade::Sayi(4)])));
    ver 0;
}
```
```cikti
9
```

Dizi elemanlarını ayrı bir yerde tutar, bu yüzden `Ifade` değerinin boyu
sonludur. Varyantın içine doğrudan `Ifade` yazarsan boy sonsuz olur ve
derleyici T050 verir.

Bir metnin sonuna diğerini eklemek için `metin_birlestir("su", "!")`
yaz. Sonuç `su!` olur. İki sayının tamsayı bölümünü `a / b` ile al.
Önce `b == 0` ise `hata` döndür. [10. ders](10-hata.md) iki yolu gösterir.

## Alıştırma 1

`ağ` sözcüğünün UTF-8 uzunluğunu ve sonuna `!` eklenmiş biçimini yaz.

[Çözümü aç](cozumler.md#ders-03-1)

## Alıştırma 2

Sıfıra bölmeyi denemeden hata döndür. Çağıran işlevde hatayı yazdır.

[Çözümü aç](cozumler.md#ders-03-2)

## Alıştırma 3

İki kenarı 6 ve 7 olan bir dikdörtgeni yapıda tut. Alanını yaz.

[Çözümü aç](cozumler.md#ders-03-3)

[Sonraki bölüm · Bellek](04-bellek.md)
