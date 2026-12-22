# KEMGU Dil Tanımı 1.0

Bu taslak, C önyükleyicisinin ve KEMGU derleyicisinin ortak davranışını
tanımlar. Kuralların kimlikleri baskılar arasında değişmez. Bir kural
kalkarsa numarası yeniden kullanılmaz. SOZ sözcük yapısını, SOZDIZIM
dilbilgisini, TIP türleri, MOD adları ve modülleri, BEL belleği,
ES eşzamanlılık ve zaman kısıtlarını, CAL çalışma zamanını, YER
yerleşikleri gösterir.

Her kuralın altında önce çalışan program ve çıktısı, sonra reddedilen
program bulunur. Tanı satırı örneğin ilk satırından başlayarak sayılır.
Boş çıktı bloğu sessiz sonlanma demektir.

## Önceki belgelerin durumu

| Belge | 1.0 için işlevi |
|---|---|
| [Lexer](../KEMGU_Lexer_Spesifikasyonu.md), [EBNF](../KEMGU_Grammar_EBNF.md) | Dil yüzeyinde bu tanım geçer. Eski metinler tarihçedir. |
| [Lineer tipler](../KEMGU_Linear_Types_Spec_V1.md), [yetki](../KEMGU_Capability_Spec_V1.md), [SIMD](../KEMGU_SIMD_Spec_V1.md) | Kullanım kurallarını bu tanım devralır. Tasarım gerekçeleri korunur. |
| [Sabit süre](../KEMGU_Sabitsure_Spec_V1.md), [gerçek zaman](../KEMGU_Realtime_Spec_V1.md) | Kaynak kabulünde bu tanım geçer. Analiz gerekçeleri eski belgelerde kalır. |
| [Bellek modeli](../KEMGU_Bellek_Modeli.md), [işlemsel anlam](../KEMGU_Operasyonel_Semantik.md), [DRF](../KEMGU_DRF_Teoremi.md) | Biçimsel modeller ve varsayımlar için başvuru kaynağıdır. |
| [Kitap](../kitap/01-baslangic.md) | Öğretici örnekler sunar. |

## Tipler

### DT-TIP-001 Başlangıç değeri

`değişken ad: T = ifade;` yerel bir ad bağlar. Başlangıç değeri
bildirilen tiple uyumlu olmalıdır. Rakam içeren bir metin tamsayıya
kendiliğinden dönüşmez.

<!-- kos cikis=0 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = 3;
    yazdir_tam(n);
    ver 0;
}
```
```cikti
3
```

<!-- ret T001 satir=2 -->
```kemgu
işlev main() -> tam32 {
    değişken n: tam32 = "3";
    ver 0;
}
```
