# C232-001 · Lig 198 envanterinde eksik 20 işlev

`calistir_lig198` eşlik, LLVM tavanları ve bozmaları geçtikten sonra
`kayit()` içinde duruyor. Görev tabanı `6f1a5b87f` de aynı 20 işlevi
içeriyor ve bunların hiçbiri o sürümün Lig 198 tablosunda yok.

## En küçük örnek

Depo kökünde yalnız envanter denetimini çalıştırmak yeterli.

```sh
PYTHONPATH=tests/lig198 python3 -B -c 'import denetle; denetle.kayit()'
```

Beklenen sonuç her genel işlevin tabloda yer alması. Gözlenen sonuç
`ValueError` içinde örneğin `('fft.fft_gercek', 'genel', '-')`.
Eksikler Dalga 228’de gelen `buyuk_sayi` (5), `fft` (2), `goruntu` (4),
`ses` (3) ve `seyrek` (6) modüllerinde.

## Öneri ve doğrulama

[C232-001.patch](C232-001.patch) bu işlevleri Lig 198’de henüz ölçüm
karşılığı bulunmadığı bilgisiyle ekler. Süre alanları boş ölçüm işareti
olarak `-` kalır. Var olan ölçümler ve denetim kodu değişmez.
`docs/drivers/codex198_lig.tsv` Dalga 232 kapsamı dışında olduğu için
yamayı uygulamadım. `git apply --check` geçti. Önerilen tabloyu
`build/` altında ayrı bir kopyada aynı `kayit()` işlevine verdim.
451 genel işlev ve 196 ölçüm işi doğrulandı. Entegrasyonda envanter
güncellendikten sonra `calistir_lig198` yeniden çalıştırılmalı.
