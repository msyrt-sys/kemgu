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
- [x] B · 06.05–06.10 · Node 18 ile 7/7 istemci testi. Gerçek sunucu ve
  sahte VS Code arayüzü kullanıldı. 13/13 istemci sabotajı hedef testi
  kırdı. Kaydetme sabotajı ilk turda önceki iletiler yüzünden sessizdi,
  olaydan sonra oluşan iletiler ve hedef URI denetlendi, tekrarında rc 1.
  `make -j2 calistir_editor_gramer` 20/20, 5248 kaynakta 2.986.485
  belirteçte sıfır fark, 98,75 sn. Seçim tam takım. VARSAYIM Linux paketi
  için varsayılan yol kurucunun oluşturduğu kalıcı kemgu bağıdır.
  `--lsp` ve `--check` başlatıcıya eklendi, kurulu kopya C'de sınanacak.
