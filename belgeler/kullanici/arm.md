# ARM64 seri kabuğu

[ARM64 konuğunu aç](../kurulum/qemu.md#arm64). Masaüstüne geçmeden önce
`kemgu>` istemini bekle. Aşağıda yalnız `>` sonrasını yaz.

```oturum
> konsol listele
KONSOL 1 etkin
KONSOL 2
KONSOL 3
KONSOL 4
> echo elma | wc -w
1
> ayir /paylasim
HATA 9p bagli degil
```

Birinci konsol etkin. Boru, tek sözcüğü sayaca aktarır. Bu imajda
sayaç hazırdır. `ayir` bağlı bir 9P paylaşımını ayırır. Bu denemede
paylaşım olmadığı için son satır beklenen hatadır.
