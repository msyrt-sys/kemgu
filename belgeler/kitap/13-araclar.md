# Derleme, tanılar ve dil sunucusu

<!-- kos cikis=0 -->
```kemgu
sabit KATSAYI: tam32 = 0x10;
işlev main() -> tam32 {
    // Sayılar farklı tabanlarda yazılabilir.
    değişken ölçü2: tam32 = 0b11;
    yazdir_tam(KATSAYI * ölçü2 + 1_000);
    ver 0;
}
```
```cikti
1048
```

Bunu `build/olcu.kem` adıyla UTF-8 kaydet. Ad bir harf veya alt çizgiyle
başlar. Devamında rakam da olabilir. Büyük ve küçük harfler ayrıdır.
`//` satırın kalanını örter. `/* … */` yorumlarını iç içe yazabilirsin.
`0x` on altılık, `0b` ikilik, `0o` sekizlik tabanı seçer. Alt çizgi basamakları
gruplar. Üst düzey `sabit` için tipi ve başlangıç değerini birlikte yaz.
Sonradan sabite atama yapamazsın.

```sh
build/kemgu --check build/olcu.kem
build/kemgu --llvm build/olcu.kem > build/olcu.ll
clang -O2 build/olcu.ll build/kdl_runtime.o -o build/olcu && build/olcu
```

İlk komut başarıda 0 döner. Kaynak hatasında 1 döner. İkinci komut
LLVM kodunu üretir. Son satırda bağlama başarılı olursa program çalışır.

## Çok dosyalı projeyi artımlı derle

Aşağıdaki iki dosyayı depo kökünden başlayarak `build/hesap/` altında
oluştur. Her `// dosya` satırı yeni bir dosyanın başlangıcını gösterir.

<!-- kos cikis=0 -->
```kemgu
// dosya: ana.kem
kullan fiyat;
işlev main() -> tam32 {
    yazdir_tam(fiyat::tutar(3) + fiyat::KARGO);
    ver 0;
}
// dosya: fiyat.kem
genel sabit KARGO: tam32 = 5;
genel işlev tutar(adet: tam32) -> tam32 { ver adet * 10; }
```
```cikti
35
```

Depo kökünde önce `make -j4 build/codegen build/kdl_runtime.o` çalıştır.
Ardından her değişiklikte şu iki komutu aynı önbellekle tekrarla.

```sh
python3 tools/kemgu_artimli.py --derleyici build/codegen --kemgu build/codegen \
  --runtime build/kdl_runtime.o --onbellek build/hesap/ob \
  --cikti build/hesap/program build/hesap/ana.kem
build/hesap/program
```

`DERLENDI` yeni nesne üretildiğini, `ATLANDI` eldeki nesnenin kullanıldığını
gösterir. `__giris__` ana dosyadır. Her başarılı yapım, iki nesne de
önbellekten gelse bile, programı bağlar ve `BAGLANDI` yazar.

| Sırayla yapılan değişiklik | Yeniden derlenen | Çıktı |
|---|---|---:|
| Boş önbellekle başla | fiyat ve giriş | 35 |
| Aynen tekrarla | hiçbiri | 35 |
| Gövdede `adet * 10` yerine `adet * 12` yaz | fiyat | 41 |
| `KARGO` değerini 7 yap | fiyat ve giriş | 43 |
| Ana dosyada `tutar(3)` çağrısını `tutar(4)` yap | giriş | 55 |

Her birim kendi kaynağına, derleyici ikilisine ve okuduğu bağımlılıklara
göre izlenir. İşlevin gövdesi `.kemi` arayüzüne girmez. Genel imzası ve
sabitin değeri girer. Jenerik gövde gerektiğinde derleyici kaynağı okur.
O durumda gövde değişikliği çağıranı da etkileyebilir. Okuma biçimini
`build/codegen --bagimliliklar --arayuz-dizini build/hesap/ob/arayuz build/hesap/ana.kem`
ile görebilirsin. Kesilen bir yapımdan sonra doğrulama için yeni, boş bir
önbellek dizini seç.

### Özellik sınırını kaynakta denetle

<!-- ret T030 -->
```kemgu
// dosya: ana.kem
kullan m;
özellik Boy { işlev boy(&kendin) -> tam32; }
işlev al<T: Boy>(x: T) -> tam32 { ver m::f(); }
işlev main() -> tam32 { ver al(1); }
// dosya: m.kem
genel işlev f() -> tam32 { ver 1; }
```

`al(1)` çağrısında `tam32` için `Boy` uygulaması eksik. Gövde `x` değerini
okumasa bile sınır geçerlidir. Kaynakları aynı dizine kaydet ve
`build/codegen --check` komutuna giriş dosyasının yolunu ver. Beklenen
tanı T030'dur.

## Tanıyı oku

<!-- ret T001 -->
```kemgu
işlev main() -> tam32 {
    değişken adet: tam32 = "3";
    ver adet;
}
```

İlk tanının dosya, satır ve sütununa git. T001 burada bir metnin tamsayıya
atanmasını gösterir. Tırnakları kaldırınca sayı elde edersin.
[Çözümlü tanı örneklerine](15-hatalar.md) kodla ulaşabilirsin.

## Derleyicinin seçenekleri

Bütün seçenekleri derleyicinin kendisi listeler.

```sh
build/kemgu --help
```

Günlük işte `--check` ile `--llvm` yeter. Seçenek yazmazsan derleyici
`--check` gibi davranır. Dosya adı yerine `-` yazarsan kaynağı standart
girdiden okur.

| Seçenek | Ne zaman işine yarar? |
|---|---|
| `--token`, `--parse`, `--ast` | Derleyicinin kaynağı nasıl okuduğunu adım adım görmek için. |
| `--arayuz` | Bir modülün dışarıya açtığı imzaları listelemek için. |
| `--bagimliliklar` | Programın okuduğu bütün modül dosyalarını görmek için. |
| `--checkdump` | Tanıları bir betikle okumak için. Her satırda kod, satır ve sütun vardır. |
| `--lsp` | Editör bağlamak için. |
| `--birim`, `--birim-modul`, `--arayuz-dizini` | Dosyaları ayrı ayrı derlemek için. Artımlı derleme aracı bunları senin yerine verir. |
| `--mimari` | Başka bir işlemci için kod üretmek için. Değerler `arm64`, `x86_64` ve `x86_64-none`. |
| `--tahliye`, `--tahliye-yok` | Bitmeyen döngülerde bellek boşaltmayı açar veya kapatır. Bilgisayarında varsayılan açıktır. |
| `--tip-atla` | Tip hatasına karşın kod üretir. Yalnız derleyiciyi geliştirirken kullan. |
| `--no-verify` | Eski betikler bozulmasın diye kabul edilir, etkisi yoktur. |

Derleyicinin tanımadığı seçenek hata verir ve çıkış kodu 2 olur.
Depoda kurduğun derleyicinin sürüm seçeneği yoktur. Kurulu pakette sürümü
`kemgu surum` yazar.

## Editöre bağla

Dil sunucusu istemcisinde program olarak `build/kemgu` dosyasının mutlak
yolunu, tek argüman olarak `--lsp` seç. Proje kökünü çalışma dizini yap.
İstemci standart girdi ve çıktı üzerinden sunucuyla konuşur. Dosyayı aç,
yukarıdaki tip hatasını ekle ve tanıyı denetle. Aynı dosyayı kaydedip
`--check` ile karşılaştır. `--checkdump` kullanan betiklerde ayrıca `OK`
satırını ara. Bu kip tanı yazarken de başarı kodu döndürebilir.

## Yerleşik işlemleri tanı

<!-- kos cikis=0 -->
```kemgu
işlev agirlik(s: metin) -> tam32 { ver metin_uzunluk(s); }
işlev main() -> tam32 { yazdir_tam(agirlik("kuş")); ver 0; }
```
```cikti
4
```

`metin_uzunluk` tek bir `metin` ister ve `tam32` verir.
Argüman sayısı ve tiplerini [yerleşik imzalarından](../dil/yerlesik.md)
denetle. Ayrılmış bir işlem adını yeniden tanımlama. Kendi sarmalayıcına
`agirlik` gibi başka bir ad seç.

## Alıştırma 1

Sekizlik 10 ile ikilik 10 değerlerini topla.

[Çözümü aç](cozumler.md#ders-13-1)

## Alıştırma 2

Bir üst düzey sabitin değerini iki kez kullanarak karesini yaz.

[Çözümü aç](cozumler.md#ders-13-2)

## Alıştırma 3

`metin_uzunluk` çağrısına `"İz"` ver. Dönen bayt sayısını yaz.

[Çözümü aç](cozumler.md#ders-13-3)

[Sonraki bölüm · Çok dosyalı proje](14-proje.md)
