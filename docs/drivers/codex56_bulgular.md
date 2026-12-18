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

## Son iki yerel takım

Her iki koşumda 264 kapı, çıkış 0. ARM ağ (330,346 ve 333,487 sn),
x86 boru (259,055 ve 257,930 sn) ve çekirdek önbellek kapıları
süre bütçesini aştı. APIC ve çok süreç çocuk birleşik süreleri
de bütçenin üstünde. İlk raporda x86 SMP sağlamlık 1,51 kat,
ikincide UART 16550 testi 1,55 kat geçmiş medyan uyarısı verdi.
Süre ve bellek tavanları değiştirilmedi. Her bir koşumdaki 18
ATLANDI satırının 12'si artımlı derleme sayacı, biri Lean açıklaması,
beşi RAM en çok 1 GiB iken üst bellek deneyi.

[Öz derleme deneyi](dalga56_oz_barindirma.md) tam birimde ön uç
tahsis sınırına takıldı. Ayrı olarak, konakta üretilen tam IR giriş
sınırını aştı. İki yolda da yarım ELF oluşmadı. Bu sonuçların
ayrıntıları ve bir işlevin başarılı çalışması aynı notta kayıtlıdır.

## C56-003 · Konuk ön ucunda büyük kaynak (Dalga 57)

`tools/codex/dalga56_oz.py` içindeki `kaynak(w,d)` ile kurulan birimi
`/ev/veri/tam.kem`, `drivers/ag/bayt.kem` dosyasını aynı dizinin
`drivers/ag` altına yerleştirin. Konukta tek komut yeterli.

```sh
calistir /ev/bin/kemgu.elf --llvm /ev/veri/tam.kem
```

Bölüm 4'te C ve self-host paketleriyle 134.696 ve 134.695 bayt
kaynakta sonuç aynıydı. Çekirdek iki işlemi de kullanıcı sayfa
hatasıyla durdurdu. Hata adresi kullanıcı yığınının başlangıcından
8 bayt aşağıda. Konakta her iki derleyici de IR üretti (çıkış 0).
Denetim nesnesinde boyut optimizasyonu da sonucu değiştirmedi.

Yalnız başlı başına yorum olan satırlar çıkarıldığında iki konak
derleyicisinin her biri kendi eski IR'ını bayt bayt üretti. Konukların
ön ucu bu kez `PANIK: dizi buyutulemedi (tahsis basarisiz)` verdi.
Daha küçük bir tahsis örneği için `işlev main() -> tam32 { değişken x:
tam32=0;` sonrasına 8.000 kez `x=1;` ve sona `ver x; }` koymak yetti.
Bu ikinci sonuç tek başına sayfa hatasının nedenini açıklamıyor.
Derleyici, bellek tavanları ve koruma sayfası değiştirilmedi.

9. bölümde üretici büyüdükten sonra, yalnız yorumları çıkarılmış
114.637 baytlık C paketi tahsis paniği, 114.636 baytlık self paketi
yalnız satır sonu verdi (3/3). Girintisiz 101.913 baytlık C biriminde
`T001 1820 9` gözlendi. İki ayrı paketin farklı adres sabitleri var.
İki ön uca da aynı 101.912 baytlık girintisiz self birimi verildiğinde
ikisi de tahsis paniği verdi. Bu ortak kaynakta konak C ve self,
kendi yorumlu sürümleriyle bayt eşit IR üretti. Ön uçtaki büyük girdi
sorunu açık. Arka uç deneyinde her paketin kendi tam IR'ı kullanıldı.

## Dalga 57 tekrarları · 18 Aralık

C56-001 ve C56-002 yukarıdaki en küçük kaynaklarla tekrarlandı.
İki araç da ilkinde baştaki ve sondaki ters eğik çizgiyi korudu,
ikincisinde IR yazmadan P010 konum 1:39 ile çıktı. Düz "a"
metniyle kontrol iki araçta 0 döndü ve bir a satırı yazdı.
F5 örneklerinde `kod_metin(34)` yolu geçerli. C56-003 açık.

Altı ACPI açılışında sağlam, eksik ve bozuk tablo ayrımı doğrulandı.
İki araçta da 800 ve 2500 MHz görüldü, monitor açıkken de
MWAIT görülmedi. C53-002 ve fiziksel doğrulama bekleyenler açık.
`dalga54-olcum` beşer çiftte model tanıma payını C için medyan
%0,00717 (en çok %0,00777), self için %0,00721 (en çok %0,00876)
ölçtü. Toplam açılış medyan farkları +%11,68 ve −%5,15.
Toplam sürede %1 sınırı bu ölçümden çıkarılamaz.

### C56-003 için ek havuz sonrası tekrar

Tam birimler C ve self paketlerinde 139.716 ve 139.715 bayt oldu.
Ortak girintisiz 104.678 baytlık kaynakta iki konukta da tahsis reddi
tekrarlandı. Her iki konak derleyicisinde özgün ve sadeleştirilmiş
kaynağın IR eşitliği sınandı. Arka uç deneyi kendi tam IR'ını ayrı
aldı. [Son ölçümler](dalga57_olcum.md).
