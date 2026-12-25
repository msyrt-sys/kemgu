# İlk program

Önce [kurulumdaki](../kurulum/README.md) derleme adımını tamamla.
Depo kökünde kal. Bu derste ekrana tek satır yazacak, sonra bir
sayacın neden negatif olabildiğini göreceksin.

## Bir satır yaz

Aşağıdaki programı UTF-8 olarak `build/merhaba.kem` dosyasına kaydet.
Yalnız ilk kutuyu kopyala. İkinci kutu beklenen çıktıdır.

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

Kurulumda kullandığın terminalde şu satırları sırayla çalıştır.
İlk satır hata verirse orada dur. İletideki satırı düzeltip yeniden dene.

```bash
build/kemgu --check build/merhaba.kem
build/kemgu --llvm build/merhaba.kem > build/merhaba.ll
clang -O2 build/merhaba.ll build/kdl_runtime.o -o build/merhaba.exe
build/merhaba.exe
```

Son komut `Merhaba` yazar. İlk komut tipleri denetledi. İkincisi
LLVM ara kodunu yazdı. Clang bu kodu çalışma zamanıyla birleştirdi.

Program `main` işlevinde başlar. `yazdir_metin` bir satır yazar.
`ver 0;` işletim sistemine başarı bildirir. Tırnakların içindeki
sözcüğü değiştir. Dört satırı tekrarla ve yeni çıktıya bak.

Sonraki örneklerde aynı dosyanın içeriğini değiştir. Her örnek ayrı
bir programdır. Bölümler arasında bir kuralı bulmak için
[kural dizinini](dizin/kurallar.md) kullan.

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

## Toplamadan önce genişlet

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

İlk sonuçta toplama bittiğinde değer zaten `-128` olmuştu. Sonradan
genişletmek bu kaybı geri almaz. İkinci satırda iki sayı da önce
`tam32` olduğu için sonuç `128` olur.

## İlk hatanı oku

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

Bu kez yalnız tip denetimini çalıştır. Tırnak içindeki `"127"` bir
metindir. Tırnakları kaldırıp tekrar denetle.

## Alıştırma 1

Bir kutuda 12 kalem var. Üç kutudan beş kalem çıkarınca kaç kalem kalır?

[Çözümü aç](cozumler.md#ders-01-1)

## Alıştırma 2

İki 200 değerini işaretsiz baytta tut. Toplamı kayıpsız yazdır.

[Çözümü aç](cozumler.md#ders-01-2)

## Alıştırma 3

Her birinde `0x10` bilye olan dört kutuda toplam kaç bilye var?

[Çözümü aç](cozumler.md#ders-01-3)

[Sonraki bölüm · Denetim akışı](02-akis.md)
