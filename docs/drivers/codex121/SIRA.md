# Dalga 121 · uygulama sırası

88c401bf üzerinde yalnız deney kopyası. Satırlar eklenen/silinen sayıları.
A satırlarında kazanç aynı PCM zincirinde tabana göre birikimlidir.
A2, A3 ve A4 önceki satırlar üzerine uygulanır. Yüzdeler toplanmaz.

| Sıra | Yama | +/− | Ölçülen azalma | Başlıca risk |
|---|---|---|---|---|
| 1 | [A1](A1.md) | 69/3 | %6,99 süre | Sınır kanıtı eksikse eski yola dönülmeli |
| 2 | [A2](A2.md) | 3/0 | %39,95 süre | Aynı tampon için LLVM adres denetimi |
| 3 | [A3](A3.md) | 6/0 | %56,50 süre | Aynı indeks koşulu korunmalı |
| 4 | [A4](A4.md) | 24/0 | %87,91 süre | Çağrı hedefinin gölgelenmesi |
| 5 | [B](B.md) | 57/1 | PGM %97,18 süre | Eski metni gören adlar |
| 6 | [C6](C6.md) | 2/1 | Kabuk %8,04 RSS | Kapasite sınırı başka girdide aşılabilir |
| 7 | [D](D.md) | 34/0 | Masa %9,21 ve ARM %7,88 IR | Dış simgeler ve asm |

B ve C6 tek başlarına da uygulanabilir. D bağımsız bir son işlemdir.
Yalnız başka nesneden sürücü çağrısı gelmeyen kapalı IR'da kullanılmalı.
[C7](C7.md) +42/−36 satır, %4,82 ile eşik altında. Çok sayıda konum
okumasını değiştiriyor. Yalnız uyum deneyi için C6'dan sonra eklendi.

Birleşik kopyada ikinci ve üçüncü kuşak aynı 8.895.455 bayt.
3.531 denetimde fark yok. PCM en az/ortanca 111,356/112,397 →
12,634/13,482 ms. D'nin üç büyük girdideki boyları değişmedi.
[Ölçüm adımları](OLCUM.md) ve [bulgular](../codex121_bulgular.md).

Yalnız önerilen sırada (C7 hariç) IR2=IR3 8.894.019 bayt, 3.531
denetim eşit. PCM 114,254/114,884 → 13,351/13,864 ms (%87,93).
D üç büyük birimde aynı boyları verdi. ASan altında panik turu aynı.
