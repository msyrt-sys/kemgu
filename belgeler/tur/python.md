# Python biliyorsan

Bir listenin belirli bir sınırdan küçük öğelerini say.
`for puan in liste:` satırında adla liste arasına iki nokta gelir.
Bloğun sınırını süslü ayraçlar belirler. Komutlar noktalı virgülle biter.

```kem
işlev main() -> tam32 {
    değişken liste = [7, 3, 5, 2];
    değişken adet = 0;
    için puan: liste {
        eğer puan < 5 { adet = adet + 1; }
    }
    yazdir_tam(adet);
    ver 0;
}
```

Çıktı `2`

- `print` yerine sayı için yazdir_tam, metin için yazdir_metin kullan.
- Derleyici adedin tipini 0'dan çıkarır. Sonra ona metin atayamazsın.
- `len("Çay")` üç verir. metin_uzunluk aynı yazıda dört bayt sayar.
- Pozitif tam sayılarda `//` ile aldığın bölümü burada `/` verir.

Sınırı 6 yap. Bu kez 5 de sayılır ve sonuç 3 olur.
[Bayt sayısı](10.md) · [Döngü](22.md) · [Dizin](README.md)
