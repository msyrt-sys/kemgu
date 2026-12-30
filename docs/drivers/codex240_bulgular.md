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
