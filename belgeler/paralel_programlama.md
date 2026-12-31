# KEMGU ile paralel programlama

Bir dizinin her öğesini bağımsız işliyorsanız tamsayılar için `esle`,
metin satırları için `satir_esle` kullanın. İkisi de giriş sırasını
koruyan yeni bir dizi döndürür. `sirala` ise kendisine verilen diziyi
değiştirir. Önce tek koşucuyla ölçün. Çok kısa işlemlerde veriyi
bölmek ve işçileri başlatmak işin kendisinden uzun sürebilir.

Son parametre olan pay, çağıran dahil en çok kaç koşucunun çalışacağını
belirtir. 1 ile 16 arasına kırpılır. İşçi açılamazsa kalan işi diğer
koşucular tamamlar. İşlem bitince açılmış tüm işçilere katılınır.

| İşlem | İkinci koşucunun açılabildiği en küçük girdi | Dağıtım |
|---|---:|---|
| `esle` | 8192 öğe | İşçiler sıradaki boşta kalan parçayı alır |
| `satir_esle` | 4096 satır | Koşucu başına en az 2048 satırlık bitişik dilimler |
| `sirala` | 16777216 öğe | Koşucu başına en az 8388608 öğe |

## Özgün diziyi saklayarak sırala

`parcala` başlangıcı içerir, bitişi dışarıda bırakır. Aşağıdaki küçük
dizi tek koşucuda sıralanır. İlk dört satır kopyayı, son sayı özgün dizinin
ilk öğesini gösterir.

```kemgu
kullan stdlib::paralel::{ parcala, sirala };
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [9, -3, 4, -3, 8];
    değişken kopya = parcala(a, 0, 4);
    için x: sirala(kopya, 4) { yazdir_tam(x); }
    yazdir_tam(a[0]);
    ver 0;
}
```
```cikti
-3
-3
4
9
9
```

## Her öğeyi dönüştür ve sonuçları topla

Geri çağrı yan etkisiz olmalı. Değişebilir bir diziyi kapanışa alıp
işçiler arasında paylaşmayın. `indirge` için birleşmeli bir işlem ve
iki tarafta da etkisiz bir başlangıç değeri seçin. Toplamada bu değer
sıfırdır. `tara` her öğeye kadarki toplamı, o öğe dahil, döndürür.

```kemgu
kullan stdlib::paralel::{ esle, indirge, tara };
işlev ekle(a: tam32, b: tam32) -> tam32 { ver a+b; }
işlev main() -> tam32 {
    değişken kareler = esle([2, -3, 4], |x: tam32| x*x, 4);
    yazdir_tam(tara(kareler, 0, ekle, 4)[1]);
    yazdir_tam(indirge(kareler, 0, ekle, 4));
    ver 0;
}
```
```cikti
13
29
```

## Satırlardaki sözcükleri say

`satir_esle` bir `Dizi<metin>` alır. Satır sonlarını çağıran ayırır.
Örnekte yalnız boşluk ve sekme ayraçtır. Her iki satırdan biri boş.
8192 satır ve dört koşucu isteğiyle her koşucuya 2048 satır düşer.
İlk iki sonuçtan sonra toplam sözcük sayısı yazılır.

```kemgu
kullan stdlib::paralel::{ satir_esle, indirge };
işlev say(s: metin) -> tam32 {
    değişken n = 0;
    değişken ara = doğru;
    için b: metin_baytlari(s) {
        eğer b == 32 veya b == 9 { ara = doğru; }
        değilse {
            eğer ara { n = n+1; }
            ara = yanlış;
        }
    }
    ver n;
}
işlev main() -> tam32 {
    değişken satırlar: Dizi<metin> = [];
    iken dizi_boyut(satırlar) < 8192 {
        dizi_ekle(satırlar, "  üç  küçük taş");
        dizi_ekle(satırlar, "");
    }
    değişken adet = satir_esle(satırlar, say, 4);
    yazdir_tam(adet[0]);
    yazdir_tam(adet[1]);
    yazdir_tam(indirge(adet, 0, |x: tam32, y: tam32| x+y, 1));
    ver 0;
}
```
```cikti
3
0
12288
```

## JSON satırlarında hatanın yerini koru

Her satır bağımsız bir JSON değeri olsun. Örnek bir dizinin öğe sayısını
döndürür. Geçersiz JSON için −1, geçerli ancak dizi olmayan değer için
−2 kullanır. İkisi de uzunluk olamaz. Çağıran hatanın hangi satırda
olduğunu sonuç indisinden bulur.

```kemgu
kullan stdlib::paralel::{ satir_esle };
kullan stdlib::json::{ JsonDeger, json_ayristir };
işlev adet(s: metin) -> tam32 {
    eşleş json_ayristir(s) {
        tamam(d) => {
            eşleş d {
                JsonDeger::Dizi(xs) => { ver dizi_boyut(xs); }
                _ => { ver -2; }
            }
        }
        hata(_) => { ver -1; }
    }
}
işlev main() -> tam32 {
    değişken a: Dizi<metin> = ["[3,4]", "[", "null", "[]"];
    için n: satir_esle(a, adet, 4) { yazdir_tam(n); }
    ver 0;
}
```
```cikti
2
-1
-2
0
```

## Uzun süre çalışan programlarda

Panik bütün süreci sonlandırır. Kurtarılabilir hataları değer olarak
döndürün. İşçi ve kanal belleğinin bir kısmı katılmadan sonra kalabilir.
Özellikle JSON ağacı gibi geçici veriler ayıran işlerde bellek kullanımını
ölçün. Tek koşucu işçi ve kanal tahsisini önler.
[Bellek ölçümleri ve sınırlar](../docs/drivers/codex226_yamalar/README.md)
ile [görev ve kanal kuralları](dil/KEMGU_Dil_Tanimi_1.0.md#dt-es-001)
ayrıntıları verir.

Dört örneği depo kökünde çalıştırmak için aşağıdaki komutu kullanın.

```sh
make -j2 -f Makefile -f tests/drivers/mk/216-paralel.mk calistir_paralel216
```
