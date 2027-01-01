# Rust biliyorsan

Boş koltuğu numarasıyla bildir. `Option<i32>` için seçimlik kullan.
`Some` karşılığı değer, `None` karşılığı hiç. Bir kolun taşıdığı
numaraya yalnız o kolda ad ver.

```kem
işlev main() -> tam32 {
    değişken boşta: seçimlik<tam32> = değer(4);
    eşleş boşta {
        değer(no) => { yazdir_tam(no); }
        hiç => { yazdir_metin("Yer yok"); }
    }
    ver 0;
}
```

Çıktı `4`

- `fn` yerine işlev, `let mut` yerine değişken yaz. Dönüşte ver kullan.
- `match` kollarında ok aynı kalır. Bu bloklar arasına virgül koyma.
- `Result<T, E>` için sonuç kullan. Başarıyı tamam, nedeni hata taşır.

İlk atamada değer(4) yerine hiç yaz. Yer yok iletisini görmelisin.
[Eşleme](23.md) · [Seçimlik](24.md) · [Sonuç](25.md) · [Dizin](README.md)
