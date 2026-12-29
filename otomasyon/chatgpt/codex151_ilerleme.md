# Dalga 151 · kullanıcı programlarının ömrü

Başlangıç 29 Aralık 2026 05.34 TSİ. Taban ve görev 5aea6e8d, dal codex/dalga151. Tek QEMU, make en çok iki iş. Son paralel koşum ekine göre tam takım entegrasyona ait.

- [x] A1 · 05.38 · ARM64 çekirdeği ve x86 nesneleri hazır. omur140/devir.py dosyalar --pencere iki mimaride de 256+1.000 turda 258,5629 B/iş, +294.336 B ve sıfır devir verdi. Panel IR'sinde zaten bir devir çağrısı var. Yeni gerçek pencere kapısı ARM64'te düzeltme öncesi kırmızı, 256+256 işte +143.456 B (662,85 B/iş). Bu yük glifleri de üretiyor. İlk piksel denemesinde seri çıktının da yazıldığı sol alan karıştı. Seçim rengini satırın sağında denetledim.
