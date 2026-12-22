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

[Tanı kodları dizini](tani-dizini.md) · [Başa dön](01-baslangic.md)
