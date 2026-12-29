# Dalga 159 · Tanılar ve açık belgeler

## C159-001 · Bir yazım hatasından sonra dört örnekte ikinci tanı geliyor

[Ölçüm](codex159_olcum.tsv) satır numaralarıyla 23 ve 25 (`x++;` ve
`++x;`) iki P010, 45 (`else`) P130 ve P001, 48 (`için i in d`) P201
ve P070 verdi. Diğer 76 programın her birinde tek tanı var. Toplam
84 tanı, ilk tanıdan sonra 4 artık. Örneğin aşağıdaki kaynağı
`build/ornek.kem` olarak yazıp `build/kemgu --checkdump build/ornek.kem`
çalıştırınca her iki sürümde de P010 (1,53) ve P010 (1,54) çıkar.

```kem
işlev main() -> tam32 { değişken x: tam32 = 4; x++; ver x; }
```

Kurtarma akışı ve tanı sayısı korundu. Dört artık tanı da kapının
karşılaştırdığı dökümde kalır.

## C159-002 · Bazı yazımlar sözcükleyiciden ve ayrıştırıcıdan geçiyor

Örneğin aşağıdaki kaynakta `--checkdump` iki sürümde de T028 (1,62)
verir. `--token` iki ayrı VE_BIT gösterir. Türkçe bağlaç `ve`.

```kem
işlev f(a: mantıksal, b: mantıksal) -> mantıksal { ver a && b; }
```

Ayrıca `true`, `false`, `True`, `False`, `None`, `Some` için T002,
`int`, `bool`, `string` için T011 ve `"a" + 1` için T003 ölçüldü.
11 örnekte tip tanısına dokunulmadı. Bu adlar kullanıcı tanımlı
olabilir. Tablodaki doğru yazım yalnız gösterilen program içindir.
`--x;` ise iki eksi ile geçerli bir ifade deyimi, eksiltme yapmaz.
Bu nedenle 80 ret örneğine katılmadı.
