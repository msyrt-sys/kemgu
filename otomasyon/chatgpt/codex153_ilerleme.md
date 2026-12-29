# Dalga 153 • H8

Taban `83a33e93`, dal `codex/dalga153`. Yerel koşum, saatler İstanbul.
Son paralel koşum eki ve görev gereği en çok -j2, ağ, indirme, QEMU ve tam takım yok.
Seçici `python3 -B tools/kapi/kapi_secici.py --taban 83a33e93` ile
önceden denetleniyor. Eşlenmeyen yollar `test_tumu` seçtiğinde
`test_secili` çalıştırılmıyor, bölüm kapıları doğrudan koşuluyor.

- [x] A · 06.01–06.05 · 4 ham oturum testi geçti. 500/500 tuş, p95 5,485 ms,
  RSS açıklığı 1172 KiB. Ek 3000 tuşta 0 fark. İlk denemede geri alma
  işlev sözcüğünün ş harfini sildi, son metin denetimi yakaladı. Son eşleşmeyi
  seçerek düzeltildi. UTF-16 yerine karakter sayma sabotajı hover sonucunu
  null yaptı (rc 1). Seçim tam takım. Ayrıntılar [bulgularda](../../docs/drivers/codex153_bulgular.md).
