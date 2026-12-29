# Dalga 165 · Yazma yolları, bağlam ve değerlendirme sırası

## Tanımın yanıtlaması gereken sorular

[1.0 tanımı](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md) sustuğunda
derleyicinin yanıtını beklenen değere çevirmedim. Dalga 163'teki 424
satırın 306'sı kabul, 118'i ret. Aşağıdaki her örnek
`python3 -B tools/matris163/kapi.py --kaynak <birleşim>` ile üretilebilir.
`--gozlem` her birini ayrı denetleyip kabul edilenleri iki kipte
çalıştırır. Sonuçlar `build/gozlem163-*/gozlem.tsv` içinde kalır.
Sayılar iki kipi bir kez sayar.

| Soru | Örnek birleşim | Adet | ARM64 gözlemi |
|---|---|---:|---|
| Değer parametresine yeniden atanabilir mi? | `parametre/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Tek ve iç içe desende yük adı yazılabilir mi? | `iç_yük/tam64/ata` | 68 | Hepsi kabul, örnekte 9 |
| Tur adı ya da alanı yazılabilir mi? | `tur/üçlü/alan_yaz` | 34 | Hepsi kabul, örnekte alan ölçüsü 257 |
| Yakalanan ada yeniden atanabilir mi? | `yakalama/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Lambda parametresi yazılabilir mi? | `lambda/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Generic değer parametresine atama serbest mi? | `generic/tam64/ata` | 32 | Hepsi kabul, örnekte 9 |
| Değer alıcısı kendine atama yapabilir mi? | `alıcı/tam64/ata` | 34 | Hepsi kabul, örnekte 9 |
| Dizi öğesinin alanına ve alt alanına yazılabilir mi? | `öğe/üçlü/alan_yaz` | 36 | Hepsi kabul, örnekte alan ölçüsü 257 |
| Sınırsız T üzerinde alan yazma somut tipe ertelenir mi? | `generic/üçlü/alan_yaz` | 16 | Hepsi T007 |
| Sınırsız T dönüşümünde somut tip yeterli mi? | `generic/tam8/olarak` | 16 | Hepsi E002 |
| T dizi olduğunda gövdede büyütülebilir mi? | `generic/dizi/büyüt` | 16 | Hepsi T001 |
| T mantıksal olduğunda ve, veya kullanılabilir mi? | `generic/mantıksal/ve` | 32 | Hepsi T004 |
| Karakter sıralamaya ve bölmeye katılır mı? | `yerel/karakter/sırala` | 38 | Hepsi T003 |

Yeni 51 belirsiz birleşim için iki soru daha var.

- DT-BEL-001 açık `&değişken d[i]` almayı yasaklıyor. Öğede yöntem
  çağrısının örtük alıcısı da bu kapsama girer mi?
  `alıcı_öğe/tam64/değiştir` dahil üçü T022.
- `bir()` hangi tiplerde hangi değeri üretir, beklenen tip `&` altına
  geçer mi? DT-YER-001 adı ve sonucu burada tanımlamıyor. 48 kaynağın
  34'ü kabul edildi. Üç tamsayı tipinde sekizer konum 1 verdi.
  `bağlam_başvuru/kesirli32/bir` iki kipte de dörtle ölçeklenince 0,
  diğer yedi konum 4 verdi. Yapı ve iç içe seçimlikte yalnız başvuru
  kabul edildi. Yapı komşuları ve iç desen tutmadı (−701 ve −702).
  Diğer 14 kaynak T001, T020 veya T013 aldı.
