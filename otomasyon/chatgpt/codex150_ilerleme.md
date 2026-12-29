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

## B · 05.30

- `python3 -B -X utf8 tests/belge/gramer150.py --uzun` 8 dk 33 sn.
  5.248 izlenen dosyanın 4.885'i sözdizimi kabulü, 363'ü ret, iki
  yönde de 0 dosya farkı. 19 girişte bozuk bağımlılığın tanısı ayrıldı.
  `selfhost/codegen.kem` dahil. İlk taramanın kaçırdığı tek geçerli
  kaynak D-802'nin son virgül testiydi. Belge düzeltildi.
- 406 dal ve 209 ayrı tanık iki tarafta geçti. Altı ağaç deneyi,
  bloktan sonra noktalı virgül ve diğer sınırlar geçti. Tohum 150,
  4 × 750 değişik, beş farkın hepsi C150-008. Üç karar önerisi açık.
  Kısa koşum 17 sn, 200 değişik, sekiz dosya. Seçici yine tam takımdı.
- `calistir_chatgpt_kopru` 341,4 sn, kart ve 322 test geçti. 324
  doğrulama satırına kart ve önkoşuldaki biçim testi de dahil.
