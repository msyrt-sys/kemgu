# Hızlı program yazmak

Bir programın en sık tekrarladığı işi bul. Aşağıdaki iki değişiklikte aynı
girdiyi aynı çekirdekte beş kez işledik. Her seferinde çıktıları karşılaştırdık.
Süreler ortanca CPU süresidir. [Ölçüm notları](../../docs/drivers/codex112_bulgular.md)
girdileri ve bellek sonuçlarını da gösteriyor.

## Döngü boyunca değişmeyen kararı başta ver

Zamanlayıcı her adayın puanını bulurken aynı kip adını karşılaştırıyordu.
Puanların alınacağı diziyi taramadan önce seçince 10.000 işte süre
3,998 saniyeden 2,572 saniyeye indi. Kip tarama sırasında değişebiliyorsa
kararı başa taşıyamazsın.

Burada en küçük puanı arıyoruz. Öncelik kipinde ikinci adayın puanı 2.
Süre kipinde ise birinci adayın puanı 3.

<!-- kos cikis=0 -->
```kemgu
işlev en_az(kip: metin) -> tam32 {
    değişken süre: Dizi<tam32> = [3, 8, 5];
    değişken önem: Dizi<tam32> = [7, 2, 4];
    değişken puanlar = süre;
    eğer metin_esit(kip, "öncelik") { puanlar = önem; }
    değişken en = puanlar[0];
    için p: puanlar {
        eğer p < en { en = p; }
    }
    ver en;
}

işlev main() -> tam32 {
    yazdir_tam(en_az("öncelik"));
    yazdir_tam(en_az("süre"));
    ver 0;
}
```
```cikti
2
3
```

## Rakamları okurken değeri de hesapla

İfade okuyucusu önce rakamların sonuna kadar gidiyor, sonra aradaki metni
kopyalayıp sayıya çeviriyordu. Kısa sayıları ilk geçişte hesaplayınca süre
5,035 saniyeden 4,242 saniyeye indi. Tepe bellek de 2.122.628 KiB'den
1.641.508 KiB'ye düştü.

Aşağıdaki işlev, baştaki en çok dokuz ASCII rakamını okur. Dokuz rakamın
en büyük değeri 999.999.999 olduğu için sonuç `tam32` içine sığar.
Hiç rakam yoksa veya onuncu rakam gelirse −1 döner. İfade okuyucusu
uzun sayıları kendi taşma denetimli dönüştürücüsüne bırakır.

<!-- kos cikis=0 -->
```kemgu
işlev kısa(s: metin) -> tam32 {
    değişken i = 0;
    değişken x = 0;
    değişken n = metin_uzunluk(s);
    iken i < n {
        değişken b = metin_bayt(s, i) olarak tam32;
        eğer b < 48 veya b > 57 {
            eğer i == 0 { ver -1; }
            ver x;
        }
        eğer i == 9 { ver -1; }
        x = x * 10 + (b - 48);
        i = i + 1;
    }
    eğer i == 0 { ver -1; }
    ver x;
}

işlev main() -> tam32 {
    yazdir_tam(kısa("307+2"));
    yazdir_tam(kısa("999999999"));
    yazdir_tam(kısa("1000000000"));
    yazdir_tam(kısa("çay"));
    ver 0;
}
```
```cikti
307
999999999
-1
-1
```

## Dört ölçümü birlikte karşılaştır

Bir şerit, vektördeki tek bir değerdir. Dört değeri birden eşikle
karşılaştırınca her şerit için doğru veya yanlış elde edersin.
`vektor_bit_say` doğru olanları sayar. Son grupta dört öğeden
az kalırsa kalanları tek tek işle. Sınırı aşan yükleme panik üretir.

<!-- kos cikis=0 -->
```kemgu
işlev say(d: Dizi<tam32>) -> tam32 {
    değişken n = dizi_boyut(d);
    değişken i = 0;
    değişken adet = 0;
    değişken eşik: vektör<tam32, 4> = vektor_doldur(10);
    iken n - i >= 4 {
        değişken grup: vektör<tam32, 4> = vektor_yukle(d, i);
        adet = adet + vektor_bit_say(vektor_buyuk(grup, eşik));
        i = i + 4;
    }
    iken i < n {
        eğer d[i] > 10 { adet = adet + 1; }
        i = i + 1;
    }
    ver adet;
}
işlev main() -> tam32 {
    değişken d: Dizi<tam32> = [11, 10, 9, 12, 13];
    değişken boş_dizi: Dizi<tam32> = [];
    yazdir_tam(say(d));
    yazdir_tam(say(boş_dizi));
    ver 0;
}
```
```cikti
3
0
```

İlk gruptan 11 ve 12, son adımdan 13 geçti. Eşiğe eşit olan 10 geçmedi.
Sayaç gövdede başka bir çağrıyla da değişiyorsa adımın sabit olduğunu
varsayma. Tamsayı toplamı taşınca sarar. Kesirli sayıları farklı sırada
toplamak yuvarlamayı değiştirebilir. Bu yüzden sonuçları karşılaştırırken
eşik çevresini, boş girdiyi ve eksik grubu da dene.

Aynı girdiyi ve derleme seçeneklerini koru. Mümkünse yürütülen komutları
say. Süre ölçüyorsan işlemciyi sabitle ve birkaç kez çalıştır.
Yük altında yüzde üçün altındaki farkı kazanç sayma.

## Alıştırma 1

Puanları 7, 2 ve 2 olan adaylardan ilk en küçük puana sahip olanın
dizinini bul. Dizinler sıfırdan başlıyor. Eşitlikte seçimin değişmemesi
için hangi karşılaştırmayı kullanırsın?

[Çözümü aç](cozumler.md#ders-17-1)

## Alıştırma 2

`000000042` ve `0000000042` aynı sayıyı gösteriyor. Dokuz basamaklık
kısa yoldan hangisi geçer? Rakam sayısını sayının değerinden ayrı izle.

[Çözümü aç](cozumler.md#ders-17-2)

## Alıştırma 3

Beş koşum 4242, 4280, 4191, 4310 ve 4230 milisaniye sürdü.
Ortanca değeri bul. En yavaş koşum 9000 milisaniye sürseydi
ortanca değişir miydi?

[Çözümü aç](cozumler.md#ders-17-3)

[Sonraki bölüm · Bir rota bul](18-rota.md)
