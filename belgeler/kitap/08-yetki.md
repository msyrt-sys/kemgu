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

## Alıştırma 1

İki farklı deneme baytının yalnız eşitlik sonucunu açıkla.

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken a: sabitsüre<dtam8> = sabitsüre_olustur(3 olarak dtam8);
    değişken b: sabitsüre<dtam8> = sabitsüre_olustur(5 olarak dtam8);
    eğer ifşa(a == b) { yazdir_metin("aynı"); }
    değilse { yazdir_metin("farklı"); }
    ver 0;
}
```
```cikti
farklı
```

</details>

## Alıştırma 2

CP005 örneğini düzelt. Ayırma yapmadan izni geri al.

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    // Ayırmadan vazgeçildiğinde bellek iznini geri vermek için.
    değişken y: yetki<Bellek> = yetki_olustur(3, 3);
    geri_al(y);
    yazdir_metin("izin kapandı");
    ver 0;
}
```
```cikti
izin kapandı
```

</details>

[Tanı kodları dizini](tani-dizini.md) · [Sonraki bölüm · Türkçe metin](09-metin.md)
