# Sözdizimi ve öncelik

[DT-SOZDIZIM-001](KEMGU_Dil_Tanimi_1.0.md#dt-sozdizim-001) ve
[DT-SOZDIZIM-002](KEMGU_Dil_Tanimi_1.0.md#dt-sozdizim-002) için
ayrıştırma kuralları. Çift tırnak terminali, köşeli ayraç seçimi,
küme ayracı sıfır ya da daha çok yinelemeyi gösterir. Soru işaretleri
arasındaki açıklama tarayıcıya veya bağlama başvurur. Önce sözcükler
ayrılır. Tip kapanışında `>>` iki kez `>` olabilir.

[Tree-sitter taslağındaki farklar](editor.md)

## Dosya ve bildirim

```ebnf
dosya = { öğe } ;
öğe = açık | "genel" ( açık | yeniden ) | "dışa" açık | alım | özellik | uygulama
    | "modül" ad "{" { öğe } "}" | "küresel" "değişken" ad ":" tip "=" ifade ";" ;
açık = işlev | yapı | çeşit | "sabit" ad ":" tip "=" ifade ";" ;
alım = "kullan" yol [ seçim ] [ "olarak" ad ] ";" ;
yeniden = "kullan" yol seçim [ "olarak" ad ] ";" ;
seçim = "::" ( "*" | "{" ad { "," ad } "}" ) ;
yol = ad { "::" ad } ;
işlev = imza blok ;
imza = [ niteleme ] "işlev" ad [ değiştirgenler ] "(" [ parametreler ] ")" [ "->" tip ] ;
niteleme = "çıplak" [ "gerçekzamanlı" ] | "gerçekzamanlı" [ "çıplak" ] ;
parametreler = parametre { "," parametre } ;
parametre = ad ":" tip | [ "&" [ "değişken" ] ] "kendin" ;
değiştirgenler = "<" değiştirgen { "," değiştirgen } [ "," ] ">" ;
değiştirgen = ad [ ":" tip { "+" tip } ] ;
yapı = "yapı" [ "tekkez" ] [ "opak" ] ad [ değiştirgenler ] "{" { alan } "}" ;
alan = [ "genel" ] ad ":" tip ";" ;
çeşit = "çeşit" ad [ değiştirgenler ] "{" [ varyant { "," varyant } [ "," ] ] "}" ;
varyant = ad [ "(" [ tipler ] ")" ] ;
özellik = "özellik" ad [ değiştirgenler ] "{" { imza ( ";" | blok ) } "}" ;
uygulama = "uygula" [ değiştirgenler ] tip [ "için" tip ] "{" { işlev } "}" ;
tipler = tip { "," tip } [ "," ] ;
uyarlama = "<" tipler ">" ;
tip = yol [ uyarlama ] | "boş" | "&" [ "değişken" ] tip | "*" tip
    | ( "tekkez" | "sabitsüre" | "görev" | "kanal" | "yetki" | "seçimlik" ) "<" tip ">"
    | "vektör" "<" tip "," tam ">" | "sonuç" "<" tip "," tip ">"
    | "işlev" "(" [ tipler ] ")" "->" tip ;
```

`opak` ancak arkasında bir ad daha varsa niteleyicidir.
`Dizi`, `gönderen` ve `alan` birer tip argümanı alır. Niteliksiz
`Dizi` uygulamasında ikinci tip ayrıştırma sırasında P318b verir.
Adla başlayan tipte `::` ve `<` önce tipe bağlanır. Örneğin
`(x olarak T) < y` yazımında ayraçlar karşılaştırmayı belirginleştirir.
Özellikte noktalı virgül imzayı bitirir. Uygulamada gövde gerekir.

`değiştirgenler` yazılırsa ilk tip parametresi zorunludur.
Parametresiz bildirim `işlev f()`, tek parametreli bildirim
`işlev f<T>()` biçimindedir. `çeşit` üretiminde iki varyantın arasına
virgül girer. Son virgül isteğe bağlıdır. Örneğin `çeşit C { A, B }`
ve `çeşit C { A, B, }` aynı iki varyantı bildirir.

Bugünkü ayrıştırıcı `işlev f<>()` ve `çeşit C { A B }` yazımlarını da
kabul eder. Bu iki yazım yukarıdaki dilbilgisinin dışındadır.
[Ret denetimi bekleniyor](KEMGU_Dil_Tanimi_1.0.md#bekleyen-kurallar).

## Blok ve desen

```ebnf
blok = "{" { deyim } "}" ;
deyim = blok | "değişken" ad [ ":" tip ] "=" ifade ";" | "ver" [ ifade ] ";"
      | ifade [ "=" ifade ] ";" | koşullu | "iken" koşul blok
      | "için" ad ":" koşul blok | "eşleş" koşul "{" { kol } "}"
      | "güvensiz" [ "[" ad ":" normal "]" ] blok | asm ;
koşullu = "eğer" koşul blok [ "değilse" ( blok | koşullu ) ] ;
koşul = ? yapı oluşturma soneki kapatılmış ifade; ayraç içinde yeniden açılır ? ;
kol = desen "=>" ( blok | ifade ";" ) ;
desen = "_" | ad { "::" ad } "{" [ ad { "," ad } [ "," ] ] "}"
      | ( ad { "::" ad } | "hiç" | "değer" | "tamam" | "hata" )
        [ "(" [ desen { "," desen } [ "," ] ] ")" ]
      | literal ;
asm = "satıriçi_asm" "{" { ek }
      ( mimari { mimari | ek } şablon | şablon { şablon | ek } mimari )
      { mimari | şablon | ek } "}" ;
mimari = "mimari" ":" ad ;
şablon = "şablon" ":" yazı ;
ek = "çevrim" ":" sayaç
      | "girdi" "(" yazı "," ifade ")" | "bozulan" "(" yazı ")"
      | "çıktı" "(" yazı "," "&" [ "değişken" ] ad { "." ad } ")" ;
sayaç = tam | "(" sayaç ")" ;
```

Koşulun ardından gelen ilk blok gövdedir. `eşleş` bir deyimdir.
Kolların arasına virgül konmaz. Desen yolunun son parçası varyant,
ondan önceki çeşit, kalanı modüldür. Assembly mimari etiketi hedefle
uyuşur. Mimari ve şablon her iki sırada da yazılabilir. Son şablonun
içeriği boş olamaz. Şablon ve kısıtlar normal ya da ham metin olabilir.
Çevrim sayısı ayrıştırıldığında negatif olmayan bir tam sayı olmalıdır.
Desenin başındaki `_` tek başına jokerdir, yük veya alan almaz.

Desende `::` ile süren yol bir adla başlar. `hiç` bir anahtar sözcüktür.
Seçimlik için `hiç`, çeşidin varyantı için `C::V` yazılır.
`hiç::V` dilbilgisine uymaz. Bugünkü ayrıştırıcı bu yazımı tip
denetimine bırakır. Ayrıştırma sırasında ret bekleniyor.

## İfade

```ebnf
ifade = veya ;
veya = ve { "veya" ve } ;
ve = bitveya { "ve" bitveya } ;
bitveya = özelveya { "|" özelveya } ;
özelveya = bitve { "^" bitve } ;
bitve = eşitlik { "&" eşitlik } ;
eşitlik = sıra { ( "==" | "!=" ) sıra } ;
sıra = kaydır { ( "<" | ">" | "<=" | ">=" ) kaydır } ;
kaydır = toplam { ( "<<" | ">>" ) toplam } ;
toplam = çarpım { ( "+" | "-" ) çarpım } ;
çarpım = önek { ( "*" | "/" | "%" ) önek } ;
önek = ( "-" | "değil" | "~" | "*" | "&" [ "değişken" ] ) önek | atom { sonek } ;
sonek = "." ad | "[" ifade "]" | çağrı | "olarak" tip | "::" uyarlama çağrı
      | "::" ad [ kurulum ] ;
çağrı = "(" [ ifadeler ] ")" ;
ifadeler = ifade { "," ifade } [ "," ] ;
atom = literal | "(" ifade ")" | "[" [ ifadeler ] "]" | lambda
     | ( ad | "kendin" | "hiç" | "değer" | "tamam" | "hata" ) [ kurulum ]
     | ( "kullan" | "imha" ) "(" ifade ")"
     | ( "delege" | "geri_al" ) "(" [ ifade { "," ifade } ] ")" ;
kurulum = "{" [ atama { "," atama } [ "," ] ] "}" ;
atama = ad ":" ifade ;
lambda = "|" [ parametreler ] "|" ( blok | ifade ) ;
literal = tam | kesir | yazı | karakter | "doğru" | "yanlış" | "boş" ;
yazı = normal | ham ;
normal = ? çift tırnaklı metin, DT-SOZ-003 ? ;
ham = ? r, N adet #, çift tırnak, içerik, çift tırnak, N adet # ? ;
karakter = ? tek tırnaklı karakter, DT-SOZ-003 ? ;
ad = ? DT-SOZ-001 kapsamındaki anahtar olmayan ad ? ;
tam = onluk | ( "0x" | "0X" ) hex | ( "0o" | "0O" ) sekiz | ( "0b" | "0B" ) iki ;
kesir = onluk ( "." { rakam | "_" } [ üs ] | üs ) ;
üs = ( "e" | "E" ) [ "+" | "-" ] { "_" } onluk ;
onluk = rakam { rakam | "_" } ;
rakam = ? ASCII 0…9 ? ;
hex = { "_" } hextane { hextane | "_" } ;
hextane = rakam | ? ASCII a…f veya A…F ? ;
sekiz = { "_" } ? ASCII 0…7 ? { ? ASCII 0…7 ? | "_" } ;
iki = { "_" } ( "0" | "1" ) { "0" | "1" | "_" } ;
```

Taban öneki ve üs en az bir rakam gerektirir. `delege` ve `geri_al`
çağrılarında son argümandan sonra virgül gelmez.
Tarayıcının sayıyı tek simgeye toplaması değerinin geçerli olduğunu
garantilemez. Örneğin taşan bir tamsayı tip denetiminde reddedilir.
`+=`, `-=`, `*=`, `/=`, `%=` taranır. Atama deyimi yalnız `=` alır.
`..` ve `...` ile `bölge` de taranır. Bunların burada bir ifade
üretimi yoktur.

| Öncelik (yüksekten düşüğe) | İşleçler | Birleşme |
|---|---|---|
| 12 | `.` `[]` `()` `::` `olarak` | soldan |
| 11 | `-` `değil` `~` `*` `&` `&değişken` | sağdan |
| 10 | `*` `/` `%` | soldan |
| 9 | `+` `-` | soldan |
| 8 | `<<` `>>` | soldan |
| 7 | `<` `>` `<=` `>=` | soldan |
| 6 | `==` `!=` | soldan |
| 5 | `&` | soldan |
| 4 | `^` | soldan |
| 3 | `\|` | soldan |
| 2 | `ve` | soldan |
| 1 | `veya` | soldan |
