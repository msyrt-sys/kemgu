# Sabit süre ve yetki

## Gizli veriye göre dal seçme

`sabitsüre` ile işaretli bir değere bağlı dal, hangi yolun
çalıştığını açığa çıkarabilir. Karşılaştırma sonucu da gizlidir.
Bu nedenle aşağıdaki `eğer` CT001 verir.

<!-- ret CT001 -->
```kemgu
işlev sec(a: sabitsüre<dtam8>, b: sabitsüre<dtam8>) -> tam32 {
    eğer a == b { ver 1; }
    ver 0;
}
işlev main() -> tam32 { ver 0; }
```

`ifşa` bilgiyi açık hâle getirir. Yalnız yayımlanması amaçlanan
sonuca uygula. Bu örnekte iki deneme değerinin eşitliğini açıklıyoruz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken a: sabitsüre<dtam8> = sabitsüre_olustur(4 olarak dtam8);
    değişken b: sabitsüre<dtam8> = sabitsüre_olustur(4 olarak dtam8);
    eğer ifşa(a == b) { yazdir_metin("eşit"); }
    ver 0;
}
```
```cikti
eşit
```

## Yetkinin ömrü

Bir kaynak üzerinde işlem yapma iznini `yetki` temsil eder.
`yetki_olustur` çağrısında ikinci değer sabitse 0 ile 65535 arasında
olmalı. İki uç da geçerlidir.
[Bellek bölümünde](04-bellek.md) ayırmadan sonra `geri_al` çağırdık.
Burada izin kullanılmadan kapsam bitiyor. Derleyici CP005 verir.

<!-- ret CP005 -->
```kemgu
işlev main() -> tam32 {
    // Bellek izninin kapsam sonunda açık kaldığını göstermek için.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    ver 0;
}
```

## Gerçek zamanlı çağrı zinciri

<!-- kos cikis=0 -->
```kemgu
gerçekzamanlı işlev iki_kat(n: tam32) -> tam32 { ver n * 2; }
gerçekzamanlı işlev olcek(n: tam32) -> tam32 { ver iki_kat(n) + 1; }
işlev main() -> tam32 { yazdir_tam(olcek(6)); ver 0; }
```
```cikti
13
```

`gerçekzamanlı` derleyiciden hedefe göre en kötü durum maliyeti
hesabını ister. Döngü, özyineleme ve dinamik ayırma bu hesapta kabul
edilmez. Çağrılan yardımcıya da aynı koşul uygulanır.

<!-- ret RT004 -->
```kemgu
işlev yardim(n: tam32) -> tam32 { ver n + 1; }
gerçekzamanlı işlev olcek(n: tam32) -> tam32 { ver yardim(n); }
işlev main() -> tam32 { ver 0; }
```

## Gizli değerin genişliği

Dönüşümde iç tipleri karşılaştır. 64 bitten doğrudan 8 ya da 16 bite
geçemezsin. Üst bitlere ihtiyacın varsa genişliği koru. Burada yalnız
alt baytı istiyoruz. 32 bit üzerinden geçerken de gizlilik etiketini
koruyoruz. Örnekler açıklanmasına izin verilmiş deneme verisi kullanır.

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| E004 | `x olarak sabitsüre<dtam8>` | Üst bitler kaybolur. Yalnız alt bayt isteniyorsa iki adımda daralt. | [`x olarak sabitsüre<dtam32> olarak sabitsüre<dtam8>`](../../tests/kural169/ornek/daralt.kem) |
| E002 | `"42" olarak sabitsüre<tam32>` | Metin adresi sayı değildir. Sayısal değeri sar veya önce metni ayrıştır. | [`42 olarak sabitsüre<tam32>`](../../tests/kural169/ornek/metin.kem) |
| CT001 | `sabit K: tam32 = 1 / 0` | Gizli koşulun sağındaki sabit paniğe yol açabilir. Hesabı koşuldan bağımsız ve geçerli kıl. | [`sabit K: tam32 = 1`](../../tests/kural169/ornek/sabit.kem) |
| CT001 | `değer(42) => { yazdir_tam(42); }` | Kol seçimi gizli sayıyı ele verir. Yalnız yükü bağla ve sonucu izinli yerde açıkla. | [`değer(p) => { yazdir_tam(ifşa(*p)); }`](../../tests/kural169/ornek/gizli.kem) |
| CP004 | `yetki_olustur(3, -1)` | Eksi izin maskesi geçersiz. Örnekte yalnız gerekli iki izin bitini aç. | [`yetki_olustur(3, 3)`](../../tests/kural169/ornek/izin.kem) |

### Alt baytı al

İlk programda gizlilik etiketi korunsa bile doğrudan daraltma E004
verir. İkinci programda 298 sayısının alt sekiz biti 42 eder.

<!-- örnek E004 -->
<!-- ret E004 -->
```kemgu
işlev main() -> tam32 {
    değişken x: sabitsüre<dtam64> = sabitsüre_olustur(298);
    değişken alt = x olarak sabitsüre<dtam8>;
    yazdir_tam(ifşa(alt) olarak tam32);
    ver 0;
}
```

<!-- örnek bayt -->
<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken x: sabitsüre<dtam64> = sabitsüre_olustur(298);
    değişken alt = x olarak sabitsüre<dtam32> olarak sabitsüre<dtam8>;
    yazdir_tam(ifşa(alt) olarak tam32);
    ver 0;
}
```
```cikti
42
```

Açık bir koşul sonucu zaten belirliyorsa kısa devre sayesinde sağdaki
işlem çalışmaz. Gizli bir koşulun sağında ise paniğe yol açabilen bir
hesabı sabit adıyla gizleyemezsin. İçe aktarılan sabitin değeri de
denetlenir.

### Tanıyı kendin gör

<details>
<summary>E002 tanısını dene</summary>

<!-- örnek E002 -->
<!-- ret E002 -->
```kemgu
işlev main() -> tam32 {
    değişken n = "42" olarak sabitsüre<tam32>;
    yazdir_tam(ifşa(n));
    ver 0;
}
```

</details>

<details>
<summary>CP004 tanısını dene</summary>

<!-- örnek CP004 -->
<!-- ret CP004 -->
```kemgu
işlev main() -> tam32 {
    // Bu yetki yalnız bu işlemin bellek bölgesi için alınır.
    değişken y: yetki<Bellek> = yetki_olustur(3, -1);
    geri_al(y);
    yazdir("bırakıldı");
    ver 0;
}
```

</details>

## Alıştırma 1

İki farklı deneme baytının yalnız eşitlik sonucunu açıkla.

[Çözümü aç](cozumler.md#ders-08-1)

## Alıştırma 2

CP005 örneğini düzelt. Ayırma yapmadan izni geri al.

[Çözümü aç](cozumler.md#ders-08-2)

## Alıştırma 3

Gerçek zamanlı bir işlevle 7 sayısının karesini bul.

[Çözümü aç](cozumler.md#ders-08-3)

[Tanı kodları dizini](tani-dizini.md) · [Sonraki bölüm · Türkçe metin](09-metin.md)
