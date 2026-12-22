# Veriyi modelleme

Bir `yapı` alanları bir araya getirir. `çeşit` olası durumlardan
birini seçer. Ölçüm varsa `Oku` içinde taşınır. Bağlantı kesilirse
`Kesik` için bir sayı uydurmaya gerek kalmaz.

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

## Metin ve dizi

Dizgide kaçış yoktur (D-400). `\n` iki karakterdir. Satır sonu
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

Null yoktur. `seçimlik<T>` ya `değer` ya `hiç` taşır. İlk öğenin
bulunmaması bazen olağandır. Nedenini bildirmek istediğinde
`sonuç<T, H>` kullan. Exception yoktur. Çağıran `tamam` ve `hata`
dallarını kendisi açar.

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

## Alıştırma 1

`ağ` sözcüğünün UTF-8 uzunluğunu ve sonuna `!` eklenmiş biçimini yaz.

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken ad: metin = "ağ";
    yazdir_tam(metin_uzunluk(ad));
    yazdir_metin(metin_birlestir(ad, "!"));
    ver 0;
}
```
```cikti
3
ağ!
```

</details>

## Alıştırma 2

Sıfıra bölmeyi denemeden hata döndür. Çağıran işlevde hatayı yazdır.

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev bol(a: tam32, b: tam32) -> sonuç<tam32, metin> {
    eğer b == 0 { ver hata("bölen sıfır"); }
    ver tamam(a / b);
}
işlev main() -> tam32 {
    eşleş bol(12, 0) {
        tamam(n) => { yazdir_tam(n); }
        hata(m) => { yazdir_metin(m); }
    }
    ver 0;
}
```
```cikti
bölen sıfır
```

</details>

[Sonraki bölüm · Bellek](04-bellek.md)
