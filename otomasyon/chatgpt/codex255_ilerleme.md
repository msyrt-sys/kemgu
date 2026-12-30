# Dalga 255 · H6

Taban h0/k120 (973a9b0c1), başlangıç 00d92c40a. Son paralel koşum eki geçerli.
Yalnız yerel commit. Ölçümler Linux'ta, elle çalıştırılan ikililer sinirli.sh kapsamında.

- [x] 1 · 19.19–19.22 · taskset -c 8, üç açış, her açışta T002 üret ve düzelt.
  40.000 satırda en az ms sırasıyla 60,282 / 43,729 / 15,767 / 16,093.
  Beklenen T002 → T003 kopyasında gerçek T002 ile çıkış 1. Asıl ölçüm 0.
  LSP168 eğim 0,00 B/adım, kapi_secici geçti. h0/k120 seçimi calistir_surucu_konak
  üzerinden G6_157 dahil ortak gruba uzanıyor. Paralel ek gereği test_secili
  yerine seçim listesini denetleyip bölüm kapılarını doğrudan çalıştırıyorum.
- [x] 2 · 19.22 · artimli.py 2/2. 40.000 satırda tek satır düzenlemesi 2 tarama.
  İlk PYTHONPATH deneyi özgün modülü yükledi, üçü de sessiz kaldı. Kopyayı
  önce yükleyip __file__ doğrulayınca erken kesme, UTF-16 genişliği ve
  koşulsuz tarama ayrı ayrı 1 verdi (sonuncuda 39.930 satır).
- [x] 3 · 19.23–19.26 · Açık belgelerde 5/5 oturum, paket içindeki gerçek
  istemcide iki sağlayıcı, kurulum244 ve eski LSP kâhini 58/58 geçti.
  İlk 40 bin en az ms 74,728 / 45,171 / 0,985 / 0,268. Açılış pahalılaştı.
  Ayrı kopyalarda yerel adayı atla, aktif parametreyi değiştir, bildirimi hep
  ekle, eski adı yaz, anahtar sözcüğü kabul et, yerel çözümü kaldır, modülü
  yok say ve tanım konumunu sıfırla bozmalarının her biri 1 (anahtar
  sözcükte beklenen hata alanı yoktu).
- [x] 4 · 19.26–19.28 · bicim_eslik.py --depo, 5.750 girdi, 2.262
  değişiklik, 3.456 IR, 2.294 ret, sıfır fark. Var olan bicim_test.py 3/3.
  Her geçişte satır eklemek üç sabit nokta, a + a → a + 3 hem modül hem
  tüketicisinde iki LLVM karşılaştırmasını düşürdü (1). Ürün değişmedi.
- [x] 5 · 19.27–19.28 · duzenle.py 6,96 sn, 20.000 düzenleme, 19.746
  tanılı sürüm, 4.000 sorgu, 206 tam metin eşliği. 100 adımda kesme, tam
  karşılaştırmada tanıyı silme ve taze metni bozma sırasıyla 100, 97 ve
  1. adımda çıkış 1. Son geçerli metinde tanı yok, tanım doğru.
- [x] 6 · 19.28 · make -j2 -f Makefile -f tests/drivers/mk/255-lsp.mk calistir_lsp255
  8,42 sn, LSP255 OK. İlk denemede araç dizinindeki adaş paket.py yüklendi,
  arama sırası düzeltildi. Birinci argüman yerine ikinci beklenince imza
  sınaması 0 != 1, make çıkış 2. Özgün kaynak geri kondu.
  Bozma sonrası aynı kapı 8,97 sn, 0.
- [x] Ek 2 · 19.28–19.30 · En yavaş üç işlem yeniden adlandırma, başvurular,
  açılış. Aynı çekirdekte 1.002 konum 2.052,538 → 4,263 ve 1.050,255 → 4,137 ms.
  800 işlevde 176,400 → 47,946 ve 133,805 → 48,069 ms. Açılış 74,728 → 69,748 ms.
  Kısa kapı 9,91 sn. Ad dizini geçersizleştirmesini ve başvuru dolaşımını
  bozmak 1 verdi. Gövde çakışması bozması ilkinde sessizdi, diğer denetim
  de adı görüyordu. Son kullanımdan sonra aynı adı tanımlayan örnekte 1,
  özgün 6/6.
- [x] Ek 3 · 19.30–19.32 · 800 işlevde başvurular 17,256, adlandırma 17,065 ms.
  Tek gövdede 4,190 / 4,268 ms, yüzde 3 altında fark. Açılış deneyi, satır
  dizisini baştan ayırma 6,551 → 6,663 ms (on turda üçer dizin, en az süre).
  Kazanç yok, kopyada bırakıldı. Alan etiketi, eksik bildirimden sonraki
  satır ve aranan adı taşıyan satır denetimleri tek tek bozulunca 1, özgün 7/7.
- [x] Bağların başlangıcı · 19.33 · Aynı adlı parametre ve işlev, ayrıca
  kendi ilk değerinde dış sabiti okuyan değişken örnekleri önce kırmızı,
  düzeltmeyle paket 8/8. Derleyicinin IR çıktısında ilk değer 7. Parametre
  kaydını silme ve yerel adı erkenden bağlama kopyaları 1.
