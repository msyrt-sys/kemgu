# KEMGU

KEMGU, Türkçe sözdizimi olan bir sistem programlama dili. Derleyicisi
de KEMGU ile yazıldı. Aynı depoda bu dille geliştirilen araştırma işletim
sistemi KEMGU-OS var. İlk programın kendi bilgisayarında çalışır.
İşletim sistemini ayrıca QEMU'da açabilirsin.

<a id="ilk-program"></a>

## İlk program

Elinde Linux aday arşivi varsa [paket kurulumunu](belgeler/Kurulum_Paket.md)
izle. Aşağıdaki adımlar kaynak depodan derleme içindir.

1. [Kurulumdan](belgeler/kurulum/README.md) kendi sistemini seç.
   Paketleri hazırla ve depo kökünde derleyiciyle çalışma zamanını derle.
   İlk derleme depodaki hazır ara koddan başlar. Süre bilgisayarına bağlıdır.
2. Aynı dizinde boş bir `ilk.kem` dosyası aç. Şu beş satırı UTF-8 olarak kaydet.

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

3. Aynı terminalde aşağıdaki üç satırı sırayla çalıştır.

```bash
./build/kemgu --llvm ilk.kem > build/ilk.ll
clang -O2 build/ilk.ll build/kdl_runtime.o -o build/ilk.exe
./build/ilk.exe
```

Son satır ekrana `42` yazar. İlk komut LLVM ara kodunu üretir. Clang
bu kodu çalışma zamanıyla birleştirir. `ver 0;` programın başarıyla
bittiğini bildirir. Şimdi `6` yerine `3` yaz ve üç komutu yeniden çalıştır.
Bu kez `21` görmelisin.

## Sırada ne var?

[Belge dizininde](belgeler/README.md) amacına göre bir okuma yolu seçebilirsin.

- [İlk günün çalışma planında](belgeler/Ilk_Gun.md) terimleri ve eski programlarını etkileyen kararları bul.
- [Masaüstü turuyla](belgeler/kullanici/masa_turu.md) kabuğu ve altı uygulamayı dene.
- [Dil kitabı](belgeler/kitap/01-baslangic.md) ile örnekleri değiştir veya [dil tanımında](belgeler/dil/KEMGU_Dil_Tanimi_1.0.md) bir kuralı ara.
- [KEMGU-OS ile ilk gün](belgeler/kullanici/ilk_gun.md) kılavuzuyla USB belleği hazırla, masaüstünü aç ve ilk notunu kaydet.
- [Teknik başvuruda](belgeler/KEMGU_OS_Kullanici_Kilavuzu.md) komutları ve [sanal makine tarifini](belgeler/kurulum/qemu.md) bul.
- [KEMGU-OS için program yaz](belgeler/KEMGU_OS_Program_Yazma.md).
- [1.0 taslağında](belgeler/surum/1.0.md) uyumluluk sözünü ve [sürüm notlarında](belgeler/Surum_Notlari_1.0.md) sınanan özellikleri incele.
- [Katkı rehberini](CONTRIBUTING.md) oku.
