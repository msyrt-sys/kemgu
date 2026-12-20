# Dalga 70 ilerleme kaydı

Başlangıç 20.12.2026 05.19 TRT, görev 62248610, kod tabanı 93e31631.
Ayrı kapı `make -f tests/drivers/Makefile.drivers test-dalga70 BOLUM=<ad>`.
Seçim her bölümün önceki commit'ine göre `make test_secili TABAN=…` ile yapılır.
Sonuçlar izleyen kayıtta tamamlanır. Ara takım güncel talimata göre 10'dan sonra.

## 1. Keccak

`keccak` geçti. Boş, abc, 200 × A3 ve 200 sözde rastgele ileti,
dört işlevde hashlib, ayrıca SHA3-256 için 200 JDK 25 karşılaştırması.
C ve self aynı. Alan ayırıcı 6 → 7 değişince çalıştırma rc 1.
Köprüde ayrı abc testi var. JDK tek dosya kipinde, javac yok.

## 2. X25519

`x25519` geçti. RFC 7748 §5.2 iki örnek, 1 ve 1000 yineleme,
32 ek JDK girdisi, kısa ve sıfır girdi reddi. 121665 → 121666 rc 1.
Merdiven maske ile değiştiriyor. Bu ölçüm işlemci düzeyinde sabit süre kanıtı vermez.
