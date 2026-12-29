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

## B · Günlük ve ek havuz

İlk başarılı derlemelere kadar toplam 36 tanı (19+10+1+2+4). C145-001–011, küçük örnekler, ilk iletiler, etki × kolaylık sırası ve ölçüm tablosu [bulgu raporunda](../../docs/drivers/codex145_bulgular.md). İlk ölçüm 16,033 sn. Ek sınır karşılaştırmalarında tablonun çıplak tırnak, tek CR, eksik adres, küçük harfli ifade, başında sıfır olan aralık ve 4.400 basamaklı sayı ile defterin fazla alanlı ay komutunda Python ayrıştı. Bağımsız karşılıkları düzelttim, yedi sabit beklenti ekledim. 123 vakayla --olc 17,206 sn, sekiz yükte beşer tekrarın tümü eşit. Seçici önizlemesi yine x86 belge hedefini içerdi.

Görev dosyasında adlandırılmış ek havuz yoktu. Her programa 32 deterministik girdi üreten ayrı havuz ekledim. İlk ve son koşumda 256/256 geçti. Tekrar komutu `systemd-run --user --scope -p MemoryMax=2G python3 -B tests/orta145/ek.py`. Defterde her çağrıdan sonra kalıcı dosyaların baytları da eşit.

## C · Teslim

- Son kapı `make -j1 -f Makefile -f tests/drivers/mk/145-orta.mk calistir_orta145` ile 13,070 sn, 123/123 vaka. Kök Makefile'a include eklenmedi. Sürücü alt yapımında konak kapısına bağlı. Kök kart denetimine tek satır eklendi.
- `calistir_kitap calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_secici calistir_uretilenler lint` geçti, rc=0, atlama yok. Kitap 109 koşum, 32 beklenen ret. Kapsam 631/631, kayıt 949 kapı. Köprü sonucu A'da. Python kaynakları uyarılar hata sayılarak derlendi. Üç yeni belgenin 15 yerel bağlantısı ayrıca doğrulandı.
- Make çağrılarında mevcut makine dosyasını yeniden yazmamak için `-o selfhost/konak.kem` kullanıldı. Ölçüm ve testler kullanıcı kapsamındaydı. Üretim sonunda yalnız yüzey haritası yenilendi, ayrı commit. 65 türev güncel. Haritadaki 161 tüketici statik üst sınırdır. Bu oturumda kartın koşullu denetimi ve uygulama kapısı çalıştı.
- Kapsam tabanı 6774e379. Dalga farkındaki 48 yol izinli. Yerel origin/main ile görev tabanı arasında zaten 441 farklı yol var. Son fark 488 yol, ortak yol üretilen yüzey haritası. Dışarıdan güncelleme yapılmadı.
- 29 Aralık 03.21–03.54 (+03), yaklaşık 33 dakika. A/B/C, 8/8 program, 8/8 bozma, 123 sabit ve karşılaştırmalı vaka ile 256 ek girdi. Tam takımlar, QEMU ve uzaktan işlemler kullanıcı talimatıyla çalıştırılmadı.
