# C biliyorsan

İlk denemede iki pakete birer etiket ekle. C'deki `int etiket(int n)`
yerine adı öne al. Parametre tipi addan sonra, dönüş tipi oktan sonra
gelir. `return` için `ver` yaz. main yine çıkış kodu verir.

```kem
işlev etiket(n: tam32) -> tam32 { ver n + 1; }
işlev main() -> tam32 {
    değişken paket: Dizi<tam32> = [3, 8];
    için adet: paket { yazdir_tam(etiket(adet)); }
    ver 0;
}
```

Çıktı `4 / 9`

- `printf` biçim dizgisi gerekmez. yazdir_tam bir sayı ve satır sonu yazar.
- `i++` yerine `i = i + 1;` yaz. Yalnız değer gerekiyorsa için yeterli.
- Sıfırdan başlayan konum tanıdık gelecek. Boy için dizi_boyut kullan.
- Koşulda sayı kullanamazsın. Örneğin `eğer 0 < n` ile pozitifliği sına.

İlk paketi 0 yap. İlk satırda 1 görmelisin.
[İşlev](17.md) · [Dizi boyu](21.md) · [Dizin](README.md)
