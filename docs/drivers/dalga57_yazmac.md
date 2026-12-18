# Blok içi yazmaç kullanımı ve kısa sabitler

Tek kullanımlı i32 ve i64 sonuç, ardışık komutun ilk işleneni olduğunda
x86-64'te RAX, AArch64'te X0 içinde kalabilir. Kabul edilen ardıllar
add, sub, mul, and, or, xor ve store. Kullanım sayımı işlevin tamamını
kapsar. Blok değişimi, phi, iki kullanım veya araya giren başka bir
komut bu yolu kapatır. İki sabitli and, or ve xor da katlanır. Panik
üretebilen bölme, kalan ve kaydırma komutları korunur.

Kısa sabitli toplama ve çıkarma sağ işleneni doğrudan komuta gömer.
x86-64 için aralık −128…127, AArch64 için 0…4095. Kapsam dışındaki
sabitler eski yoldan geçer.

## Aynı konukta karşılaştırma

9. bölüm, hata ayıklama desteğinden önce. Spark, QEMU TCG. `make -f tests/drivers/Makefile.drivers dalga56-yazmac`.
Sırayı değiştirerek her sürümü beş kez çalıştırır. Yığın için IR_YAZMAC,
RAX için yalnız IR_KISA kapalıdır. Aynı kaynak 2 milyon turda 32 milyon
toplama yapar. Her ELF 42 döndürür, çıktı ve IR konakla aynıdır.
Bağımsız koşuda 10 ms çözünürlüklü konuk sayacından alınan süreler
derlemeyi dışarıda bırakır.

| Araç | Yığın ms | RAX ms | Kısa sabit ms | RAX'a göre medyan azalma |
|---|---|---|---|---:|
| C | 650,650,650,660,650 | 440,440,430,440,440 | 210,210,210,210,220 | %52,27 |
| self | 620,610,610,610,610 | 400,390,400,400,390 | 170,160,170,170,160 | %57,50 |

ELF boyları sırasıyla C'de 21.184, 20.946, 20.722 bayt, self'te
20.400, 20.162, 19.938 bayt. [Dalga 56](dalga56_yazmac.md) RAX
medyanları 390 ve 400 ms idi. Bu değerlere göre azalma %46,15 ve
%57,50. İki dalganın çalışma zamanı paketleri farklıdır. Bu sonuçlar
yalnız bu döngüyü ölçer. ARM64'te süre karşılaştırması yapılmadı.

## Ek havuzdan sonraki tekrar

Aynı beş tur, hata ayıklama seçeneği kapalı. Tüm çıktılar ve 42
dönüş kodu korundu. Karşılaştırma aynı çalışma zamanı içinde yapıldı.

| Araç | Yığın ms | RAX ms | Kısa sabit ms | RAX'a göre medyan azalma |
|---|---|---|---|---:|
| C | 640,610,610,610,610 | 390,400,400,390,390 | 170,160,170,170,170 | %56,41 |
| self | 630,640,630,630,640 | 400,400,390,400,400 | 170,160,160,170,170 | %57,50 |

ELF boyları C'de 22.160, 21.922, 21.698 bayt ve self'te 20.688,
20.450, 20.226 bayt. İlk iki sütunun medyanları son sürümde farklı
olsa da kısa sabitlerle iki aracın medyanı da 170 ms.
