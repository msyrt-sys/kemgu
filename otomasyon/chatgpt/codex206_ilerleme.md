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
