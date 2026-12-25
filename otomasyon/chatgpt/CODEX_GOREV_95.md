# CODEX GÖREVİ 95 — Kural başına sabotaj: her tanıyı kapat, hangi test fark ediyor?

**1.0 ölçütü: H3 ve H2** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex95_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 60 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/entegre/86-90`. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** depodaki `selfhost/`, `tohum/`, `runtime/`, `drivers/`, `stdlib/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `tools/altin/`,
`tools/derleme/`, `tools/tohum/`, `belgeler/dil/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Derleyicinin sabotajlı hâli yalnız `build/` altında
**geçici bir kopyadır**; commit edilmez. Derleyici kusuru bulursan düzeltme: **C95-xxx** kaydı (en küçük örnek, beklenen, gelen, dil tanımındaki kural).

**KAPSAM:** `tools/kural/**` (yeni), `test/kural_korpus/**` (yeni), `tests/kural/**` (yeni), `tests/drivers/mk/95-*.mk`, `docs/drivers/codex95_*`,
`test/kapi_haritasi.d/**`, `tools/{kapi,belge}/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

## Neden
H3'ün kabul koşulu "kural başına sabotaj". Bugün elle seçilmiş sabotajlar var; bir tanının üretildiği HER yer için, orayı kapatınca bir testin kızardığı ölçülmedi.
Hiçbir testin fark etmediği yer ya örneksiz bir kuraldır ya da ölü koddur.

## A. Tek derlemede bütün sabotajlar
1. `tools/kural/isaretle.py`: `selfhost/codegen.kem`'in geçici kopyasında tanı üreten her noktayı (`th_kod`, `ph_kod` eklemeleri, tanı yardımcılarının çağrıları) numaralar
   ve bir çevre değişkeni ya da bayrakla (`KURAL_KAPAT=<n>`) o tek noktayı susturan koşulla sarar. Dilde çevre değişkeni okuma yoksa bayrak ayrıştırıcısına kopyada ek yap.
   Numara, kaynaktaki işlev adı + tanı kodu + işlev içi sıradan türesin; satır kaymasında değişmesin.
2. İkinci sınıf: sıradan tanı dışındaki **koşul noktaları** — denetleyicide tanıyı erken döndürerek atlatan `ver` ve muafiyet koşulları. Burada sabotaj, muafiyeti KALDIRMAKTIR;
   geçerli bir programın haksız yere reddedildiğini gösteren testi ölçer.
3. Üçüncü sınıf: üretilen çalışma zamanı denetimleri (dizi sınırı, sıfıra bölme, kaydırma, şerit, geçersiz UTF-8 …). Sabotaj, denetimin üretilmemesidir.
4. Sabotaj sıfırken (`KURAL_KAPAT` yok) kopyanın çıktısı asıl derleyiciyle bütün korpusta bayt bayt aynı olmalı; bunu ölçmeden ilerleme.
## B. Ölçüm
5. Her nokta için, mevcut hızlı test yüzeyi (`tools/altin`, garanti tablosu, dil tanımı örnekleri, korpuslar) doğrudan derleyici çağrılarıyla koşulur; make kapısı çağırma, süreç başına
   maliyeti düşük tut. Yalnız o noktanın asıl koşuda ateşlendiği dosyaları yeniden derlemek yeter (önce bir izleme koşusu yap: hangi dosya hangi noktayı ateşliyor).
6. Tablo: nokta · kod · işlev · ateşleyen dosya sayısı · sabotajı yakalayan ilk test · sınıf. "Yakalandı" yalnız hüküm değişirse sayılır; aynı satırda başka tanı onu gizliyorsa
   "gizli" diye ayrı say.
## C. Boşlukları kapat
7. Yakalanmayan her nokta için `test/kural_korpus/<KOD>_<ad>.kem`: noktayı TEK BAŞINA ateşleyen en küçük program ve kabul edilen ikizi. İlk satırda beklenen hüküm.
8. Hiçbir programla ulaşılamayan nokta: neden ulaşılamadığını kısa gerekçeyle yaz (önceki denetim yakalıyor / ölü kod / savunma). Tahmin değil, denediğin en az üç şekille.
9. Reddedilmesi gerekirken geçen program görürsen o bir **sessiz kabuldür**: C95 kaydı, en üste.
## D. Kapı
10. `calistir_kural_korpus` (saniyeler): bütün örneklerin hükmü. `calistir_kural_sabotaj` (gece/genis takım): tam tarama, 20 dakikanın altında, 8 iş; yakalanmayan nokta listesi depodaki
    tabloyla aynı olmalı (ne fazla ne eksik).
11. Geçişli iki sabotaj: tabloyu ve tarayıcıyı bozunca kapı kızarır.
## E. Teslim
12. `docs/drivers/codex95_ilerleme.md`, `docs/drivers/codex95_bulgular.md` (sayılar: nokta, yakalanan, yeni örnekle kapanan, ulaşılamayan, C95); draft PR.

## Ek havuz (yalnız 1–11 bittiyse)
1. İki noktayı aynı anda kapatan 500 tohumlu çift: tekil sabotajda "gizli" kalanlar birlikteyken ne veriyor? 2. Tanı KONUMU sabotajı: satır/sütunu bir kaydır, hangi testler fark ediyor?
