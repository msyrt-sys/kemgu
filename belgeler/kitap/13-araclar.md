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
