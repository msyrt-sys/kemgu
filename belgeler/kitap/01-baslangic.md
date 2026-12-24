# İlk program

Aşağıdaki metni UTF-8 olarak `build/merhaba.kem` dosyasına kaydet.
`main` programın giriş noktasıdır. `yazdir_metin` bir satır yazar.
`ver 0;` işletim sistemine başarı bildirir.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    yazdir_metin("Merhaba");
    ver 0;
}
```
```cikti
Merhaba
```

[Kurulum](../KURULUM.md) adımlarından sonra depo kökünde şu komutları
çalıştır. İlk komut tipleri denetler. İkincisi LLVM ara kodunu yazar.
Clang bu kodu çalışma zamanı ile bağlar. Windows'ta `kemgu.exe` kullan.

```bash
build/kemgu --check build/merhaba.kem
build/kemgu --llvm build/merhaba.kem > build/merhaba.ll
clang build/merhaba.ll build/kdl_runtime.o -o build/merhaba.exe
build/merhaba.exe
```

[37 kuralın bölüm dizini](dizin/kurallar.md) ile konudan örneğe geçebilirsin.

## Tipi ne zaman değiştirmeli?

Başlangıç değeri açıksa tipi derleyici çıkarabilir. Örneğin
`değişken sayac = 3;` içinde sayı varsayılan olarak `tam32` olur.
İki farklı genişliği birleştirmeden önce uygun tipe `olarak` ile geç.
Daraltma üst bitleri atabilir. `tam64` değerini doğrudan 8 veya 16 bite
indirmek E004 tanısı verir.

`tam8` işaretli sekiz bit, `dtam8` işaretsiz sekiz bit taşır. İki ailenin
16, 32 ve 64 bitlik üyeleri de vardır. Kesirli sayılar için `kesirli32`
ve `kesirli64`, doğruluk için `mantıksal`, yazı için `metin` kullan.
`değişken` ile bir ad tanımlarsın. İki noktanın sağında tipi bulunur.

Bir sayaç 127'ye ulaştı. Bir ekleyince ne olur? Tamsayı toplama,
çıkarma ve çarpma taşarsa sonuç aynı bit genişliğinde sarar.
İlk işlem sekiz bitte yapılır. İkinci işlemde `olarak` ile iki
işleneni de **toplamadan önce** genişletiyoruz.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken sayac: tam8 = 127;
    değişken adim: tam8 = 1;
    değişken dar: tam8 = sayac + adim;
    yazdir_tam(dar olarak tam32);
    yazdir_tam((sayac olarak tam32) + (adim olarak tam32));
    ver 0;
}
```
```cikti
-128
128
```

`olarak` daraltırken yüksek bitleri kaybedebilirsin. Önce aralığı
denetle. Yazıyı sayıya çevirmek içinse rakamları ayrıştırman gerekir.
Tipi uyuşmayan başlangıç değeri T001 verir.

<!-- ret T001 -->
```kemgu
işlev main() -> tam32 {
    değişken sayac: tam32 = "127";
    ver 0;
}
```

## Alıştırma 1

Bir kutuda 12 kalem var. Üç kutudan beş kalem çıkarınca kaç kalem kalır?

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken kalan: tam32 = 12 * 3;
    kalan = kalan - 5;
    yazdir_tam(kalan);
    ver 0;
}
```
```cikti
31
```

</details>

## Alıştırma 2

İki 200 değerini işaretsiz baytta tut. Toplamı kayıpsız yazdır.

<details>
<summary>Çözümü göster</summary>

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken a: dtam8 = 200;
    değişken b: dtam8 = 200;
    yazdir_tam((a olarak tam32) + (b olarak tam32));
    ver 0;
}
```
```cikti
400
```

</details>

[Sonraki bölüm · Denetim akışı](02-akis.md)
