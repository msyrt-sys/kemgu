# Dalga 56 bulguları

## C56-001 · Kaynak üreten programda tırnaklar

[Lexer belirtimi](../../belgeler/KEMGU_Lexer_Spesifikasyonu.md#L172)
`\"` kaçışı için çift tırnak tanımlar. Spark'ta iki derleyici de
ters eğik çizgileri çıktıda korudu. Tekrar için aşağıdaki kaynağı
`build/tirnak.kem` olarak kaydedin.

```kem
işlev main() -> tam32 {
    yazdir_metin("\"a\"");
    ver 0;
}
```

```sh
make build/kdl_runtime.o
for d in kemgu codegen; do
    build/$d --llvm build/tirnak.kem > build/$d.ll
    clang -O0 -x ir build/$d.ll -x none build/kdl_runtime.o -o build/$d-tirnak
    build/$d-tirnak
done
```

C ve self-host çıkışı 0, her iki stdout `\"a\"` ve satır sonu.
Beklenen `"a"` ve satır sonu. Konukta üretilen ulke.kem dosyasında
bu yüzden 3. satır 35. sütunda P010 ve P150 görüldü. Örnek kurucusu
tırnağı `kod_metin(34)` ile üretiyor.

## C56-002 · Ham metin ifadesi

`işlev main() -> tam32 { yazdir_metin(r#"a"#); ver 0; }` kaynağı
`build/ham.kem` içindeyken `build/kemgu --llvm build/ham.kem`
ve `build/codegen --llvm build/ham.kem` çıkışı 1. C ilk tanısı
`hata[P010]: ifade bekleniyor` konumu 1:39, self-host ilk tanısı
`P010 1 39`. Belirtimdeki ham metin örneği genel ifade konumunda
kabul edilmiyor. Satıriçi asm şablonları ayrı yoldan geçiyor.
Bu iki kayıtta da derleyiciye müdahale edilmedi.

## Dalga 55'ten devredenler

[Önceki bulgular](codex55_bulgular.md) için Spark'ta
`make -f tests/drivers/Makefile.drivers dalga51-acpi dalga54-olcum`
çalıştı. Altı ACPI açılışında iki araç da eksik, bozuk ve sağlam
tabloları ayırdı. Sağlam SSDT'de iki C durumu ve 800, 2500 MHz
görüldü. `max,monitor=on` altında da AP'ler HLT seçti. MWAIT
sayacı sıfır kaldığından **C53-002 açık**. CPUID koşulu korunuyor.

Beşer çiftte tanıma açık ve kapalı çekirdeklerin sırası değiştirildi.
İç sayaçlarla ölçülen model tanıma payı her çiftte %1'in altında.
Toplam açılış için %1 sınırı gösterilemedi. Değişimin yönü iki
araçta farklı ve gözlenen fark başka açılış maliyetlerini de içeriyor.

| Araç | Toplam süre farkı medyanı | Tanıma payı medyanı | En büyük pay |
|---|---:|---:|---:|
| C | +%1,79 | %0,00755 | %0,00812 |
| Self-host | −%2,14 | %0,00776 | %0,00812 |

I219-LM PHY ve flash, AMT SOL, G6 DSP ürün yazılımı, xHCI BIOS
devri ve gerçek port gücü fiziksel doğrulama bekliyor. Bu koşum
yalnız sanal makineleri kapsıyor. C55-001 imza reddi ve doğru
imzayla 42 sonucu 9. bölümde iki araçta da tekrar geçti.
