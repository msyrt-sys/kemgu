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
- [x] C · 06.10–06.18 · 3 paket testi geçti. VSIX 21.100 bayt, iki bağımsız
  üretimde aynı. ZIP sonu kesme ve CRC bozma reddedildi.
  `make -j2 -f Makefile -f tests/drivers/mk/143-surum.mk SURUM143_YALNIZ_KONAK=1 calistir_surum143`
  320,69 sn, rc 0. 34 kurtarma testi, dil (89 üye) ve sistem (8 üye)
  arşivlerinde ikişer eş üretim, yalıtılmış evde 14 kurulum komutu,
  iki düzenleyici komutu ve üç LSP oturumu geçti. Bir açık atlama
  QEMU yasağından kaynaklandı. Normal kapıda her iki konuk korunuyor.
  `calistir_belge_baglari` eksik envanterle rc 2, 153 kaydıyla rc 0
  (140 belge). Seçim tam takım. VS Code, Vim, Emacs ve Helix açılmadı.
- [x] D · 06.18–06.25 · `make -j2 -f Makefile -f tests/drivers/mk/153-editor.mk calistir_editor153`
  son koşum 14,06 sn. 9 Python ve 8 Node testi, 0 atlama. İlk ölçüm 10,95 sn,
  ek denemede VSIX giriş noktası, on komşu kaydı ve iki görev de kapıya
  alındı. Son 500/500 eşleşmede 250 tanı ve p95 6,493 ms. C153-001 için
  kaydetme sonrasında açık tüketici yeniden denetleniyor. Derleyiciye
  dokunulmadı. `python3 -B tests/lsp153/sabotaj.py` 13/13 kırmızı, 23,75 sn.
  Eksik eşleş sözcüğü 0 → 1 → 0, iki bozuk paket de reddedildi.
  `calistir_chatgpt_kopru` 173,35 sn, kart + 322 test ve ayrı biçim testi,
  324 doğrulama satırı, 0 atlama.
  Seçici yine tam takımı gösterdi. `calistir_uretilenler` ilk turda eski
  kapı haritasından rc 2 verdi. Son aşamada yalnız harita üretildi.
  `make -j2 --output-sync=target calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari lint`
  17,64 sn, rc 0, 0 atlama. 958 kayıt, 631/631 çağrı kalıbı,
  65 güncel türev ve 140 belge. Harita ayrı commit'te.

Toplam yaklaşık 24 dakika. Görevde ayrı bir ek havuz listelenmemişti.
Ek olarak 3000 tuşluk oturum ve paketli istemciyle komşu kaydetme
döngüsü sınandı. QEMU, tam takım ve gerçek düzenleyici arayüzleri
çalıştırılmadı. Birleştirme, dal değişimi, push ve PR yapılmadı.
