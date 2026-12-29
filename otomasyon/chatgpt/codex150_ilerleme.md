# Dalga 150 · dilbilgisi ölçümü

29 Aralık 2026, İstanbul. Taban `c8d933c8`, dal `codex/dalga150`,
aarch64. Başlangıç 05.10. Paylaşımlı koşumda en çok iki make işi.
`python3 -B tools/kapi/kapi_secici.py --taban c8d933c8` ile seçim önce
yürütmeden okunur. Tam takım ve QEMU engeli seçimden önceliklidir.

## A · 05.15

- Yedi kontrol ile gerçek `--checkdump` çıktısı doğrulandı. Sınırlar
  `sinirli.kos` ile uygulanıyor. Üretilen programlar çalıştırılmıyor.
- EBNF'den türetme ve `--tablo` geçti. Tabanın boş sayı ve eksik
  assembly kurallarıyla 25 kırmızı, düzeltmeden sonra 404/404 dal,
  208/208 kaynak geçti. Ayrıntılar [bulgularda](../../docs/drivers/codex150_bulgular.md).
- Seçici `test_tumu` verdi. Doğrudan `make -j2 calistir_dil_tanimi`
  geçti. 8 araç testi, 137 çift, 278 hüküm, 40 kural, 117 doğrulama.
