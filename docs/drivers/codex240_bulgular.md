# Dalga 240 · PC masaüstü kapıları

- Profil denetimi artık satır içine alınmış piksel yazımını da doğruluyor.
- x86 terminali, bit eşleminde ayrılmış duran 3594 sayfalık temiz bloğu hesaba katıyor.
- ARM64 glif sayacı, hücre önbelleğini ve hizalı menü çizimini kapsıyor.
- Üç hata da sınama aracındaydı. Ürün kaynakları ve bütçe sınırları değişmedi.
- Kısa kapı `make calistir_masa240` ile çalışır.

## Kök ve kanıt

| Kayıt | Kapı | Tür | Önce ve onarım |
|---|---|---|---|
| C240-001 | calistir_x86_akicilik89 | Sınama | IR'da `@masa_piksel` tanımlı. Son ELF'de bağımsız simge yok. `pnc_satir` içinde BGRX için dört bayt adımlı yazma var. Bağımsız yaprak varsa önce o denetleniyor. Her iki biçimde de bölge çağrısı yasak. |
| C240-002 | calistir_x86_masa100 | Sınama | `839b3ee3f` sonrasında çocuk çıkınca `ks_birak` temiz bloğu saklıyor. QMP'de boş çerçeve 36099, çocukların CR3 değeri 115052544. Etkin çocuk, ayrı kök, hazır blok ve iade birlikte denetleniyor. |
| C240-003 | calistir_masa139 | Sınama | `d968eaf7c` ve `50c9b9317` ile iki çizim yolu eski sayacı atlıyordu. Terminalde 256, menü açılışında 63600 piksel sunulurken ikisi de 0 glif bildiriyordu. Yeni sayaçlar her boş olmayan glifi bir kez sayıyor. |

## Yeniden üretme

- C240-001 için `make calistir_x86_akicilik89` profil denetimine kadar yeterli. `llvm-objdump -d` çıktısında bağımsız simge yokken `drivers.ekran.pencere.pnc_satir` gövdesi incelenir.
- C240-002 için `make calistir_x86_masa100` içinde tarih programının ardından tek bir yük çalıştırıp Ctrl+C ile kapatın. `uefi_hazir_al` tabanı sıfırlar, adet alanı kalır. Yalnız sıfır olmayan hizalı taban için on tablo ve (0x55000000 − 0x54200000) / 4096 sayfa geri kullanılabilir. İzleyicide kabuk sayısı ile ham bit eşlemi karşılaştırması korunur.
- C240-003 için `make -f Makefile -f tests/drivers/Makefile.drivers calistir_masa139` içinde `butce139.py` ilk tuş olayını ölçer. Görüntü özeti ile iş sayacı ayrı kanıtlardır. Hücrede ilk tarama satırı, menüde 16 satırı çizen tek çağrı sayılır.

## Sonuçlar

| Kapı | İlk tur (sn) | İkinci tur (sn) | Üçüncü tur (sn) | Kanıt |
|---|---:|---:|---:|---|
| calistir_x86_akicilik89 | 94 | 79 | 79 | Her seferinde dört sürükleme, klasör, belge ve kaydırma örneği. Boşta 6081, 6080 ve 6081 zamanlayıcı kesmesi. |
| calistir_x86_masa100 | 70 | 68 | 66 | Terminalde 39693 → 36099 → 39693. İzleyicide 41185 → 37591 → 41185. Son ham değer 37591, yeniden kullanılabilir blok 3594. |
| calistir_masa139 | 75 | 67 | 60 | Terminal 13, menü açılışı 129, menü seçimi 16 glif. Her koşumda 144 GOP görüntüsü, 68 tek piksel bozması. |
| calistir_kilavuz | 207 | 70 | 70 | Yük altında iki imaj ve 36 komut geçti. İşlemci süreleri 50,1 / 37,9 / 37,0 sn. Süre bütçesi korundu. |
| calistir_akis184 | 564 | 84 | 84 | Her koşumda x86 ve ARM üzerinde yedişer oturum, tek pencereye dönüş ve kaynak iadesi geçti. |
| calistir_masa_eslik117 | 149 | — | — | İki mimaride klavye ve fare ile 18 pencere geçti. |
| calistir_gunluk_masa127 | 179 | 61 | 56 | Her koşumda iki mimarinin her birinde 30 iş, 806 olay ve FAT karşılaştırması geçti. |

Bütçe tabanı 5.725.382 piksel ve 1.657 glif. Üç ölçümün her birinde 2.904.310 piksel ve 1.454 glif çıktı.
Aradaki fark geçmiş ürün değişikliklerini de içerir. Bu yamanın kazancı eskiden sıfır görünen dokuz olayın ölçülebilmesi.
Kalan 13 olay da eski sıfır / pozitif ayrımını koruyor. Toplamlarda eski yüzde 5 üst sınırı geçerli.

## Kalanlar

HP kaynaklı dört hata bu ARM64 konakta 12 düşük öncelikli işçiyle tekrarlanmadı.
Bu dört betikte doğrudan sabit uyku yoktu. Olay denetimleri ve süre sınırları değişmedi.
İlk turdaki en uzun üç kapı ek havuzda yeniden çalıştırıldı. Önbellek, ARM hazırlığı
ve eşzamanlı iş yükü değiştiği için duvar sürelerinden hızlanma sonucu çıkarılmadı.
Derleyici kusuru gözlenmedi.

## Ek denetimler

20 örnekte p95 sürükleme 19,3497 ms, klasör 27,9911 ms, belge 43,9416 ms ve kaydırma 13,3294 ms.
Belge açılışı 200 ms sınırını geçtiği takdirde kapı hâlâ başarısız olur.
Dalga 231 iki mimaride de 12 ekranı tam çizim ve taban RGB ile karşılaştırdı.
ARM64 EL0 terminali eski boş çerçeve ölçümünü koruyor. [Küçük örnekler](codex240_yamalar/README.md)
ve [koşum notları](../../otomasyon/chatgpt/codex240_ilerleme.md) ayrıca kayıtlı.
