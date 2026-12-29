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

## Desen neyi sınar?

Önce sınadığın değerin tipini belirle. Burada `r` hem başarı hem hata
yükü `tam32` olan bir sonuç. `rr` ise sayıya çift başvuru. Her satır
ayrı bir programdan alınmıştır. Son sütundan programı açabilirsin.

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| T024 | `N { x, x }` | Aynı ad iki alanı ayıramaz. Her alanı bir kez bağla. | [`N { x, y }`](../../tests/kural169/ornek/alan.kem) |
| M003 | `tamam =>` | Parantezsiz ad hata kolunu da yakalayabiliyordu. Başarı yükünü kullanmayacaksan alt çizgi koy. | [`tamam(_) =>`](../../tests/kural169/ornek/parantez.kem) |
| T001 | `hiç =>` | Bir tamsayıda yokluk durumu yoktur. Sınamak istediğin sayıyı yaz. | [`0 =>`](../../tests/kural169/ornek/hic.kem) |
| P220 | `40 + 2 =>` | Desenin içinde toplama yapılmaz. İşlemin sonucunu yaz. | [`42 =>`](../../tests/kural169/ornek/islem.kem) |
| T043 | `1e39 =>` | İlk değer tek duyarlığa sığmaz. Örnekte sınanan sayı bu aralıkta. | [`1e38 =>`](../../tests/kural169/ornek/kesir.kem) |
| T001 | `eşleş rr` | Desen bir kat açar. İkinci katı sınamadan önce kendin aç. | [`eşleş *rr`](../../tests/kural169/ornek/kat.kem) |
| T014 | `eşleş tamam(42)` | Başarı değeri, kullanılan hata yükünün tipini söylemez. İki tipi de bildiren değişkeni sına. | [`eşleş r`](../../tests/kural169/ornek/yuk.kem) |
| T014 | `eşleş &tamam(42)` | Başvuru almak da eksik hata tipini belirlemez. Tipi bilinen sonucun adresini al. | [`eşleş &r`](../../tests/kural169/ornek/ic_yuk.kem) |
| T014 | `p = &hiç` | Yokluğun hangi tipe ait olduğu belirsiz. Başvurunun hedefini belirt. | [`p: &seçimlik<tam32> = &hiç`](../../tests/kural169/ornek/belirsiz.kem) |
| T050 | `K<A<seçimlik<T>>>` | Her düzeyde bir seçimlik katmanı daha oluşuyor. Alt düğümler aynı tip parametresiyle ilerlesin. | [`K<A<T>>`](../../tests/kural169/ornek/agac.kem) |

### Hangi kol çalışır?

Sayıya, metne veya yüksüz bir çeşide başvuruyu sınadığında desen
gösterilen değerle karşılaştırılır. Tek başına yazılan ad ise başvuruyu
bağlar. Bütün değerleri alan bir kolun arkasındaki kollara sıra gelmez.
Vektörde de tümünü alan kol kullanabilir veya kolları boş bırakabilirsin.

`sabit A: tam32 = 1;` bildirilmişse 1 sayısını sınamak için `1 =>` yaz.
`A =>` ve `değer(A) =>` [görünür sabitin adını](../dil/KEMGU_Dil_Tanimi_1.0.md#desen-sabiti)
bağlamaya çalıştığı için T024 alır. Değeri bağlamak istiyorsan başka bir ad seç.

`boş` tipinin tek değerini aynı adlı desen karşılar. Bu yükü tip
parametresiyle taşısan da ikinci bir değer araman gerekmez. Başarı
değerinden doğrudan eşleştirmede hata yükünü hiç kullanmıyorsan
onun tipini belirtmen gerekmez.

<!-- örnek başvuru -->
<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n = 42;
    eşleş &n { 42 => { yazdir_tam(n); } _ => {} }
    eşleş &tamam(7) { tamam(x) => { yazdir_tam(x); } hata(_) => {} }
    ver 0;
}
```
```cikti
42
7
```

### Tanıyı kendin gör

<details>
<summary>T024 tanısını dene</summary>

<!-- örnek T024 -->
<!-- ret T024 -->
```kemgu
yapı N { x: tam32; y: tam32; }
işlev main() -> tam32 {
    değişken n = N { x: 42, y: 2 };
    eşleş n { N { x, x } => { yazdir_tam(x); } }
    ver 0;
}
```

</details>

<details>
<summary>M003 tanısını dene</summary>

<!-- örnek M003 -->
<!-- ret M003 -->
```kemgu
işlev main() -> tam32 {
    değişken r: sonuç<tam32, tam32> = hata(42);
    eşleş r {
        tamam => { yazdir_tam(0); }
        hata(e) => { yazdir_tam(e); }
    }
    ver 0;
}
```

</details>

<details>
<summary>T001 tanısını dene</summary>

<!-- örnek T001 -->
<!-- ret T001 -->
```kemgu
işlev main() -> tam32 {
    eşleş 42 { hiç => {} _ => { yazdir_tam(42); } }
    ver 0;
}
```

</details>

<details>
<summary>P220 tanısını dene</summary>

<!-- örnek P220 -->
<!-- ret P220 -->
```kemgu
işlev main() -> tam32 {
    eşleş 42 { 40 + 2 => { yazdir_tam(42); } _ => {} }
    ver 0;
}
```

</details>

<details>
<summary>T043 tanısını dene</summary>

<!-- örnek T043 -->
<!-- ret T043 -->
```kemgu
işlev main() -> tam32 {
    değişken x: kesirli32 = 1e38;
    eşleş x { 1e39 => { yazdir_tam(42); } _ => {} }
    ver 0;
}
```

</details>

<details>
<summary>T014 tanısını dene</summary>

<!-- örnek T014 -->
<!-- ret T014 -->
```kemgu
işlev main() -> tam32 {
    değişken r: sonuç<tam32, tam32> = tamam(42);
    eşleş tamam(42) { tamam(n) => { yazdir_tam(n); } hata(e) => { yazdir_tam(e + 1); } }
    ver 0;
}
```

</details>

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
