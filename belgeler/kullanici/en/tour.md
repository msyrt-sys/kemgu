# A five-line tour

Save this program as UTF-8 and [compile it](install.md).
The expected output appears after the source.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken adet = 6;
    yazdir_tam(adet * 7);
    ver 0;
}
```
```cikti
42
```

Execution starts in `main`. The keyword `işlev` introduces a function.
Its return type `tam32` is a signed 32-bit integer. The variable
`adet` holds the count. The call to `yazdir_tam` prints the product.
The last line of the body returns a successful exit status.

Change 6 to 3 and compile again. Expect 21. Then try the
[loop example](../../kitap/02-akis.md). In it, `için` visits each
measurement and `eğer` selects values above a threshold.
[Data types](../../kitap/03-veri.md) show how to represent a missing
reading without inventing a number.
