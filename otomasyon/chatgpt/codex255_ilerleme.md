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

## Teslim · 30 Aralık 2026, 19.36

- Son arşiv ve yerleşik ikili aynı çekirdekte beş açışla ölçüldü.
  40 bin satırda en az ms 58,777 / 43,003 / 15,180 / 15,572 →
  68,185 / 43,116 / 0,937 / 0,149. Açılış maliyeti kaldı. C255-001
  belgesindeki komutla yerleşik 3, kurulu katman 2 başvuru ve yama verdi.
- İlk kapanışta calistir_chatgpt_kopru kart + 323 test geçti. İki bayat
  tablo nedeniyle toplu hedef komutu 2 döndü. tools/sabotaj/denetle.py --yaz
  dört aday satırı ekledi. Bunlar bellekteki metin değişimleri. make
  uretilenler_yenile yalnız KAPI_YUZEY_HARITASI.md içindeki sayıyı 479 → 480 yaptı.
- Aşağıdaki son koşum 23,98 sn, çıkış 0. İki kapanış günlüğünde açık
  atlama satırı yok. Geniş koşum kaydı olmadığı uyarısı kaldı. Sabotaj158
  1.143 kayıt, 414 çözülemeyen, 0 hata. 1.278 canlı harita satırı, 1.058
  kapı, 631/631 çağrı, 65 türev güncel. LSP168 eğim 0,00 B/adım.
  LSP255 2 dizin, 8 özellik, VSIX, IR tanığı, üç boy, iki çoklu başvuru
  örneği ve 20.000 düzenleme geçti. Belge envanteri yalnız kök ve belgeler
  dizinini saydığı için bu dalganın TSV dosyası yalnız başlık içeriyor.
- Tam, geniş ve dayanıklılık takımları koşulmadı. Derleyiciye ve görev
  commit'ine dokunulmadı. Push, PR, dal değişimi ve birleştirme yapılmadı.

```bash
/home/msyrt/sinirli.sh make -j2 -f Makefile -f tests/drivers/mk/255-lsp.mk \
  -f tests/drivers/mk/244-kurulum.mk -f tests/drivers/mk/178-kapi.mk \
  --output-sync=target -k calistir_lsp255 calistir_lsp168 calistir_kurulum244 \
  calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam \
  calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint calistir_kapi_secici
```
