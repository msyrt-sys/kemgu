# Tek kullanımlık değerler

Bir bileti bir kez okutmak istiyorsun. `tekkez_olustur` ile sarılan
numarayı `kullan` ile alırsın. Okutmadan iptal etmek için `imha`
kullan. İki işlem de bağlamayı tüketir. Birden çok alanı birlikte
izlemek için yapıyı `tekkez` olarak bildir.

<!-- kos cikis=0 -->
```kemgu
// İptal edilen bilet yeniden dolaşıma girmesin.
yapı tekkez Bilet { sira: tam32; }
işlev main() -> tam32 {
    // Numarayı yalnız bir çağrı alabilir.
    değişken no: tekkez<tam32> = tekkez_olustur(17);
    yazdir_tam(kullan(no));
    değişken iptal: Bilet = Bilet { sira: 18 };
    imha(iptal);
    ver 0;
}
```
```cikti
17
```

## L001 · Sahipsiz bırakma

İşlev bitiyor ama bilet hâlâ elde. İptal edeceksen çıkıştan önce
`imha(b)` çağır.

<!-- ret L001 -->
```kemgu
işlev main() -> tam32 {
    değişken b = tekkez_olustur(17);
    ver 0;
}
```

## L002 · İkinci tüketim

İkinci çağrının alabileceği bir değer kalmadı. Numarayı yeniden
yazdırman gerekiyorsa ilk `kullan` sonucunu sakla.

<!-- ret L002 -->
```kemgu
işlev main() -> tam32 {
    değişken b = tekkez_olustur(17);
    değişken ilk = kullan(b);
    değişken tekrar = kullan(b);
    ver 0;
}
```

## L005 · Dalların uyuşmaması

İptal yoksa bilet tüketilmeden kalıyor. `değilse` dalında numarayı
alıp işleyerek iki yolu da tamamla.

<!-- ret L005 -->
```kemgu
işlev bitir(iptal: mantıksal) {
    değişken b = tekkez_olustur(17);
    eğer iptal { imha(b); }
}
işlev main() -> tam32 { bitir(doğru); ver 0; }
```

## LR002 · Yapıda doğrusal alan

<!-- ret LR002 -->
```kemgu
// Alanın sahibinin de doğrusal olması gerekiyor.
yapı K { r: tekkez<tam32>; }
işlev main() -> tam32 {
    ver 0;
}
```

Alan tek tüketim istiyorsa taşıyıcıyı da tek kullanımlık bildir.
`paket` böyle bir yapıysa `kullan(paket.r)` yalnız alanı tüketir.
Çıkmadan önce `imha(paket);` ile yapıyı da bırak. Yoksa L001 iletisi
`paket` adını verir ve alanı tüketmenin yetmediğini söyler.

<!-- kos cikis=0 -->
```kemgu
// Tek kullanımlık alan yalnız doğrusal yapıda taşınır.
yapı tekkez K { r: tekkez<tam32>; }
işlev main() -> tam32 {
    yazdir_metin("tip hazır");
    ver 0;
}
```
```cikti
tip hazır
```

## Varyant yükünü tüket

Yük lineerse yalnız varyantın adını yazmak kaynağı sahipsiz bırakır.
Yükü ada bağla ve türüne göre işlem yap. Yapı deseninden aldığın
alan da kendi tüketim kuralını korur.

| Tanı | Reddedilen yazım | Neden | Çalışan örnek |
|---|---|---|---|
| L001 | `Bilet::Var => { ver 1; }` | Biletin numarasını tek kullanımlık sarıcıdan bir kez al. | [`Bilet::Var(b) => { yazdir_tam(kullan(b)); }`](../../tests/kural169/ornek/varyant.kem) |
| CP005 | `K::Var => {}` | Bellek yetkisini atmak yerine aynı kolda geri al. | [`K::Var(y) => { geri_al(y); }`](../../tests/kural169/ornek/yetki.kem) |
| L007 | `yazdir_tam(kullan(b));` | Lineer yapı bir sarıcı değildir. Numarayı oku ve yapıyı tüket. | [`yazdir_tam(b.no); imha(b);`](../../tests/kural169/ornek/tuketim.kem) |

Tip parametresi taşıyan bir varyantta da sarıcının içindeki değer
kendi genişliğini korur. Örneğin 64 bitlik bir bilet numarasını
taşımak için onu iki alana bölmen gerekmez.

### Tanıyı kendin gör

<details>
<summary>CP005 tanısını dene</summary>

<!-- örnek CP005 -->
<!-- ret CP005 -->
```kemgu
// Bellek yetkisi varyantla taşınır ve aynı kolda geri alınır.
çeşit K { Var(yetki<Bellek>), Yok }
işlev main() -> tam32 {
    değişken k = K::Var(yetki_olustur(3, 3));
    eşleş k { K::Var => {} K::Yok => {} }
    yazdir("bitti");
    ver 0;
}
```

</details>

<details>
<summary>L007 tanısını dene</summary>

<!-- örnek L007 -->
<!-- ret L007 -->
```kemgu
yapı tekkez Bilet { no: tam32; }
yapı tekkez Zarf { b: Bilet; }
işlev main() -> tam32 {
    değişken z = Zarf { b: Bilet { no: 42 } };
    eşleş z { Zarf { b } => { yazdir_tam(kullan(b)); } }
    ver 0;
}
```

</details>

## Alıştırma 1

L002 örneğindeki bileti bir kez tüketip numarasını iki kez yaz.

[Çözümü aç](cozumler.md#ders-05-1)

## Alıştırma 2

L005 örneğini düzelt. Hem iptal hem de geçiş yolunu çağır.

[Çözümü aç](cozumler.md#ders-05-2)

## Alıştırma 3

İki biletten ilkini iptal et. Yalnız ikincinin numarasını yaz.

[Çözümü aç](cozumler.md#ders-05-3)

[Sonraki bölüm · Genel işlevler ve modüller](06-moduller.md)
