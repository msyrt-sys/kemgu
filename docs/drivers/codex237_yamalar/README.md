# Dalga 237 için kod üretimi önerileri

Dört örnek de `build/kemgu --check` ve `build/kemgu --llvm` ile doğrulandı.
Her kod bloğunu ayrı bir `.kem` dosyasına koyup iki komuta da dosya yolunu verin.
Bulgular kalan maliyetleri gösteriyor. Yanlış derleme gözlemedim.
Önerilerin hız etkisi henüz ölçülmedi. Dil ve genel imzalar aynı kalıyor.

## C237-001 · İlk görülme sırasıyla küme

```kem
kullan stdlib::dizi::{ benzersiz };
işlev tek(xs: Dizi<tam32>) -> Dizi<tam32> {
    ver benzersiz(xs);
}
```

Somutlaştırma sonrasında `benzersiz$i32` ve `dizi_kume_alti$i32` var. 32 KiB için 53048 ns, C’de 6904 ns. Altılı tarama öneğin okunmasını paylaştırıyor. Genel gövde yalnız eşitlik bildiği için her yeni aday aynı önekle karşılaştırılıyor.

Somutlaştırma sonrasında yalnız eşitliği yerleşik tamsayı eşitliği olan, yan etkisiz üyelik ve ilk ekleme döngülerinde ayrı bir geçici konum tablosu dene. Çakışmada tam anahtarı karşılaştır. Sırayı sonuç dizisinde koru. Kısa girdide, kapasite taşmasında ve eşitlik için kullanıcı kodu gerektiğinde mevcut döngü kalsın. Fark sınamasında aynı kovaya düşen negatif değerler, tümü aynı ve tümü farklı diziler kullan.

## C237-002 · Sabit parçanın tekrarı

```kem
işlev kopya(s: metin, adet: tam32) -> metin {
    değişken r = "";
    değişken i = 0;
    iken i < adet {
        r = metin_birlestir(r, s);
        i = i + 1;
    }
    ver r;
}
```

Döngü içinde her turda bir `kdl_metin_biriktir` çağrısı kalıyor. Uzun parçayı dörtlü gruplarla kopyalamak iki bağlantı sırasıyla ölçümde yavaşladı.

Döngüden kaçmayan birikimde parça ve tur sayısı değişmiyorsa toplam boyu geniş tamsayıyla bir kez hesapla. Sığan sonuç için tek tampon ayırıp sayılı kopya üret. Aynı dönüşüm ayraçlı listede boy geçişiyle birleştirilebilir. Boş metin, sıfır tur, başarısız tahsis ve taşmada bugünkü sonuç ve hata sırasını koru. Ara değer görünürse dönüşümü uygulama.

## C237-003 · İşaretli bayt kopyası

```kem
işlev parca(d: Dizi<dtam8>) -> metin {
    değişken n = dizi_boyut(d);
    değişken t: Dizi<tam8> = dizi_olustur(n);
    değişken i = 0;
    iken i < n {
        dizi_ekle(t, d[i] olarak tam8);
        i = i + 1;
    }
    ver metin_baytlardan(t, 0, n);
}
```

Dosya okuması işaretsiz bayt veriyor. Metin kurucusu işaretli bayt alıyor. Arada `kdl_dizi_olustur` ve sonunda `kdl_metin_baytlardan_r` var. Kısa dosyada ayrıca boy sorgusu ve açma maliyeti bulunuyor.

Yeni dizinin yalnız bitleri değiştirmeyen bayt dönüşümleriyle doldurulduğu ve yalnız okunan bir kurucuya gittiği durumda kaynak aralığını doğrudan kopyala. Kaynak değişebiliyorsa veya ara dizi kaçıyorsa eski yol kalsın. NUL, CRLF, 128–255 aralığı ve boş girdiyi ayrı sına. Aynı yöntem Türkçe i genişletmesindeki son kopya için ancak tamponun tek sahipliği ve sonlandırıcı alanı kanıtlandığında değerlendirilebilir.

## C237-004 · Ardışık tablo yazmaları

```kem
işlev yaz(t: Dizi<tam32>, k: tam32, i: tam32, a: tam32, b: tam32) {
    t[1 + i] = a;
    t[1 + k + i] = b;
    t[1 + 2*k + i] = 1;
}
```

Üç yazma için üç `kdl.yaz.i32` çağrısı oluşuyor. Kütüphane tabloyu dışarıdan da okunabilen üç tam32 alanıyla saklıyor. C işaretler için tek bayt kullanıyor.

Aynı dizi üzerinde araya gözlenebilir çağrı girmeyen yazmalarda yalnız bir kez tür genişliği ve aralık denetimi yapan bir hızlı yol dene. Üç indis de işaretsiz olarak uzunluktan küçük olmalı. Doğrulanamazsa özgün yazmaları sırayla yürüt. Böylece sınır hatasının yeri ve önceki yazmalar korunur. Eksi indis, aritmetik sarma ve ikinci yazmada sınır hatasını ölç.

## C237-005 · Belge154 örnekler dizini ve seçenek kaynağı

`python3 -B tools/belge/denetle154.py` ile hem 983d47997 arşivinde hem Dalga 237’de aynı yedi hata oluştu. `belgeler/ornekler/README.md` dizinde yok. Kılavuzdaki `build/atolye ara --dosya -` örneği 25. satırda reddediliyor. Aynı seçenek 14, 47 ve 95. satırlarda da geçiyor. `ornekler/atolye/ana.kem` seçeneği 67. satırda okuyor.

Önerilen iki değişiklik görev kapsamının dışında. `belgeler/README.md` dosyasının Programcı bölümüne şu satırı ekle.

```md
- [On küçük KEMGU projesi](ornekler/README.md)
```

`tools/belge/iddia154.py` içindeki `diger_bayraklar` işlevinde yalnız bu belgenin kaynağını bildir. Aynı adlı başka kılavuzlara seçenek ekleme.

```python
if yol == Path("belgeler/ornekler/README.md"):
    adlar.add("ornekler/atolye/ana.kem")
```

İki değişikliği bellekteki dizin metnine ve seçenek kümesine uyguladığımda yedi hata kalktı. İlk seçeneği `--dosya237` yaptığımda denetçi 14. satırda tek hata verdi. İzlenen dosyalara bu öneriyi uygulamadım.
