# C220-005 · Sıralama sayacı iki işlevi topluyor

`~/sinirli.sh python3 -B tests/hiz185/kapi.py sirala` komutu
`tests/hiz185/kapi.py` içindeki 81 saklama koşulunda 83 ile duruyor.
Bu ölçüm aracı bulgusudur. Sıralama sonucu doğru.

## Tek başına iki saklama

`kapi.derle` ile aşağıdaki programı `build/kemgu` üzerinden sayaçlı
derle. `kapi.dene` ile çıktı olarak beş sayının küçükten büyüğe
sıralanmış halini iste.

```text
kullan stdlib::sirali::{ hizli_sirala };
işlev main() -> tam32 {
    değişken a: Dizi<tam32> = [17, -2147483647 - 1, 2147483647, 1018897798, 1020562323];
    hizli_sirala(a);
    için v: a { yazdir_tam(v); }
    ver 0;
}
```

ARM64 ölçümünde 2 yükleme, 2 saklama, 0 görev. Bu program
`sirala_tam` çağırmıyor. Asıl sınamada da beşli giriş var.

## Ayırma deneyi ve öneri

`OLAY` içindeki saklama deseni bütün işlevleri tarıyor. Geçici LLVM
kopyasında yalnız saklama sayacı adresini işlev gövdesine göre ayırdım.
Bu deneyde kullanılmayan iki sayacı kullandım. Çıktının 263246 sayısı da
özgün koşumla aynı kaldı. `sirala_tam` 81, genel
`stdlib.sirali.hizli_sirala` 2, diğer gövdeler 0 saklama yaptı.
Üç öğeli denetim 0, tek dört öğeli denetim 1 saklama verdi.

Öneri · Sınama aracında saklamaları işlev başına ayrı atomik sayaçlara
yaz. Dörtlü ağ için tam 81 koşulunu koru. Beşli girişi ayrı sına.
Toplamı 83'e sabitlemek ağdaki bir eksiği başka gövdenin fazlasıyla
gizleyebilir. Bozma için ağ sayacının tek artışını başka sayaca taşı.
Toplam değişmese bile ağ denetimi kırmızı olmalı.
