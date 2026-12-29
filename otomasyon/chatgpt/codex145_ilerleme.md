# Dalga 145 · yerel çalışma
Başlangıç 29 Aralık 03.21 (+03), taban 6774e379. AArch64, QEMU yok.
Kitap 06, 09, 16, 17 ve kılavuzla başladım. Kaynak aramasından önceki notlarım
- C145-001 · 16. ders araçlara argüman veriyor. main içinden nasıl alınır?
- C145-002 · Depo örneğinde dosyanın açma, okuma ve yazma çağrıları görünmüyor.
- C145-003 · 09. derste metin_kes hep sıfırdan başlıyor. Son parametrenin boy mu bitiş mi olduğunu ölç.
- [x] A · tablo · 16 vaka · çarpma → toplama, #0 9 ≠ 10, geri alındı · 19+10 tanı (C145-004–007) · 03:26:03
- [x] A · markdown · 12 vaka · & kaçışını kaldırınca #0 kırmızı, geri alındı · 0 tanı · 03:27:33
- [x] A · satranc · 13 vaka · terfiden atı çıkarınca #10 kırmızı, geri alındı · 0 tanı · 03:29:16
- [x] A · defter · 16 vaka · bakiyede çıkarma → toplama, #4 kırmızı, geri alındı · 1 tanı C145-008 · 03:31:06
- [x] A · yorum · 18 vaka · döngü son turu kaldırılınca #0 kırmızı, geri alındı · 0 tanı · 03:33:11
- [x] A · rota · 14 vaka · eşit yolların toplamını bozunca #1 kırmızı, geri alındı · 0 tanı · 03:34:45
- [x] A · duzen · 14 vaka · geri → ileri, #0 kırmızı, geri alındı · 2 tanı C145-009 · 03:36:18
- [x] A · ders · 13 vaka · kapasite eşitliğini reddedince #0 kırmızı, geri alındı · 4 tanı C145-010 · 03:37:53

## A · Toplu doğrulama

Sekiz ayrı program commit'i, 116 vaka, sekiz derlenen bozma ve her geri yükleme sonrası yeni dizinde yeşil sonuç. İlk ortak kapı 12,287 sn. Derleme öncesi MemAvailable en az 10 GiB, uygulamalar ve kapılar systemd kullanıcı kapsamı içinde MemoryMax=2G. Dalga 1'in çift derleyici tarifi yerine depodaki güncel dogrula.sh ile aynı --check ve --llvm zinciri ve bağımsız Python kullanıldı. Köprü kartı ve 322 testi geçti, 324 CHATGPT_DOGRULA OK satırı (kart ve ek biçim testi dahil), atlama yok.

Seçicinin 6774e379 tabanlı önizlemesi ilerleme notunun *.md kuralı nedeniyle calistir_bm_x86_belge15 seçti. Hedef x86 QEMU süreç betiğine gidiyor. Görevin QEMU yasağı ve son paralel ek uyarınca A, B ve C için test_secili yerine doğrudan ilgili kapılar kullanıldı. Takım, ağ, fetch, push ve PR yok.

Kayıt denetimi 949 kapı, 94 gerekçeli istisna. İlk üretim kontrolü iç içe glob nedeniyle 30 kaynağı kapsamsız saydı. Gerçekte denetlenen dizinler tek tek belirtildi. İkinci denetimde yalnız yüzey haritası bayattı. Yenileme son commit'e bırakıldı.
