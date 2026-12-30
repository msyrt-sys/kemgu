# Dalga 206 · Yerel koşum

30 Aralık, 02.58 TSİ. Başlangıç ve karşılaştırma tabanı görev commit'i
`522b410ae` (ebeveyn `8247d2023`). Dal `codex/dalga206`. ARM64, Clang 18,
en çok iki yapım işi, lig süreçlerinde 2 GiB sanal bellek sınırı.
Bölüm seçimi `python3 -B tools/kapi/kapi_secici.py --taban 522b410ae`
ile yapıldı. `test_secili` bu betiği `--calistir` ile çağırıyor.
Eşlenmeyen kitaplık kaynağı tam takıma genişlediğinde paralel koşum
kuralı gereği yalnız bölüm kapılarını doğrudan çalıştırdım.

## 1. JSON

03.04 · Seçici tam takım önerdi. 100000 rastgele tur ve 1 MiB,
metin ve iç içe nesne, geçersiz baytlar, en küçük tam64, sonlu olmayan
ondalıklar eşit. Üç derlenebilir bozma kod 3 ile yakalandı. Son blok,
rakam ve kontrol maskesi sırasıyla tur 64, 0 ve 18'de farklı çıktı verdi.
İlk kaçış denemesi hiz195'te 954855 komutla 920000 sınırını aştı.
Temiz soneki yeniden kullanınca 796475 oldu. hiz187 ve hiz175 geçti.
İlk beş süreçte 64 B, 8 KiB, 1 MiB hızlanması 3,73×, 1,36×, 1,37×.
Tekil sayıda sonuç zaten metin. İç sayıların tam kısmı doğrudan yazılıyor.
Genel ondalık biçimi için 32 bayt üst sınır ve eski yuvarlama korunuyor.
hiz195 de 502500 girdi ve dokuz bozmayla geçti.

## 2. Birleştirme, öbek ve iki uçlu arama

03.07 · Seçici tam takım önerdi. hiz175 ve lig202 (30 sınır, 20 bozma)
geçti. Dizi ve metin gruplarında 100000'er tur, 1 MiB ve dört panik
karşılaştırması geçti. Sonuç yuvasını, öbek kökünü ve orta baytı
bozan üç ayrı ikili kod 3 verdi. Birleştirmede ön doldurma büyük boyda
0,93× oldu, atıldı. İki adayın geçerli olduğu turlarda seçim yapan tek
ekleme döngüsü 8 KiB'de 2,51×, 1 MiB'de 1,73× oldu. Öbek zaten aşağıdan
yukarı kuruluyordu. Tek adımlık son düzeyi ayırmak 1,12× kazandırdı.
Z31 için 8 KiB'de 34696 komut 11701'e indi. Yalnız kısa desen dalı
0,77× idi, ilk bayt elemesiyle 1,47× oldu. Tek baytlı indeks süresi
aynı ölçümde uzadı, üçüncü bölümde yeniden ölçülecek. G004 örneği
ve iki derleyici girişinin sonucu C206-001'de.
