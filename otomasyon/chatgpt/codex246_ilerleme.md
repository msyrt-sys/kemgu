# Dalga 246 ilerleme kaydı

Başlangıç 17.41 TSİ. İlk commit `4c318fac4`, kitaplık tabanı `3043b446a`. Her bölümde `python3 -B tools/kapi/kapi_secici.py --taban 4c318fac4` ile önce hedefleri denetledim. Yalnız `test_tumu` seçildiğinde paralel koşum eki gereği onu çağıracak `make test_secili` komutunu başlatmadım.

1. 17.43 · Dalga 237 son tablosunda 35 satır ve 14 iş var. ARM64 ikililerini Lig215 ile kurup objdump ile inceledim. Arama 8, ayırma ve kopya 8, ayırma ve yazma 6, dönüşüm 10, üyelik 3. Seçim yalnız tam takım.
2. 17.45 · CPU 18, iki bağlantı sırası ve sıra başına 25 süreç. İki rakamı birlikte okuma 3 baytta 6,34 → 6,08 ns, işaretsiz kesir denetimi 16 baytta 19,20 → 18,27 ns. Dört basamaklı bölme 19 bayt tam yazımda 23,55 → 21,84 ns, dörder sayma 16 bayt kesir yazımında 44,64 → 36,23 ns. Kit232, Lig202 ve sinama246 geçti. Yanlış basamak, yanlış çift, yanlış çarpan, kesri sıfırlama ve iki noktayı rakam sayma kırmızı. Seçim yalnız tam takım.
