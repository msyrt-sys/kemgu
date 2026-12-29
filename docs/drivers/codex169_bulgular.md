# Derleyici geçişinde ölçülen sınırlar

## Özellik sınırında G006

[Alıcı örneğinde](../../tests/kural169/ornek/temkin.kem) alanı
`Dizi<&tam32>` yapınca eski denetim kabul ediyor, güncel denetim G006
veriyor. Yöntem yalnız `*x` okuyor. Alan `Dizi<tam32>` olunca çağrı geçiyor
ve program 42 yazıyor. [Saklayan örnekte](../../tests/kural169/ornek/sinir.kem)
ise yerel adres gerçekten dizide kalabiliyor. Bu iki durumun
[kitaptaki ayrımı](../../belgeler/kitap/11-generic.md) yalnız bu şekiller
için ölçüldü.
