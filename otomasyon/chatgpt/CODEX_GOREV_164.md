# CODEX GÖREVİ 164 — Geniş takımı yeşile döndür: bayat ekran beklentileri ve kırık test araçları

**1.0 ölçütü: H4, H1.6** (masaüstü sınamaları ve bütün takımlar birlikte yeşil).

**Neden:** 158. dalga geniş takımda 16 kırmızı ölçtü. 13'ü masaüstünün yeni pencere yerleşimine geçmemiş ekran beklentisi, biri eksik alanlı model çağrısı, biri belirsiz işaretleme noktası. 160. dalga aynı sınıftan iki kusur daha buldu. Kırmızı kalan sınama, gerçek bir gerilemeyi gizler.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga164` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU (yalnız C158-001 altındaki DHCP deneyinde iki), tam ve geniş takım yok; yalnız ilgili hedefler.
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `tools/sabotaj/**`, `tools/kural/isaretle.py`, `tests/drivers/mk/164-*.mk`, `tests/dilkural134*/**` ve S13 beklentisini taşıyan dosya, `tools/kosucu/bellek.tsv`, `docs/drivers/codex164*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/164-*.tsv`, üretilen haritalar.

1. C158-003: 13 masaüstü sınaması (`docs/drivers/codex158_bulgular.md` tablosu). Önce kanıtla: ürün mü yanlış, beklenti mi eski? Yerleşimin değiştiği commit'i ve bunun bilinçli olduğunu gösteren kaydı bul. Beklentiyi karedeki değerden KOPYALAMA: konumu `gorunum139` modelinden hesapla. Her sınamanın sonraki adımları ilk kez koşacak, onları da onar. Karede gerçek bir çizim kusuru görürsen beklentiyi uydurma, bulgu yaz.
2. C158-004 ve C160-001 (aynı kök): beş alanlı pencere; bütün çağrı yerlerini tara, eski üç alanlı biçim açık iletiyle reddedilsin.
3. C160-002: `SeriKabuk` kurucusu; bütün çağrı yerleri.
4. C158-002: `tools/kural/isaretle.py` alanı yapı adıyla birlikte arasın; sıfır ya da birden çok eşleşme sert hata. `calistir_kural_sabotaj` yeşil.
5. C158-001: `dalga36_kripto_kahin.py` içindeki iki eski negatif vektör sınamasının okuduğu gövde taşınmış. Yalnız test tarafını güncel yere bağla, iki sınama yine beklenen nedenle düşsün. DHCP deneyini (`calistir_dalga30_x86`) iki konukla koş ve sonucu yaz.
6. C157-008: S13 örneği `-2147483648` için T001 bekliyor, derleyici kabul ediyor. `belgeler/dil/` kuralına bak: kural kabul diyorsa beklentiyi düzelt, demiyorsa bulgu yaz.
7. Aynı sınıfı kapat: `tests/` altında sabit yazılmış pencere konumlarını tara, modelden türetilebilenleri türet, kalanları nedeniyle listele. Hızlı bir denetim (QEMU'suz, 20 saniyeden az, `test_tumu`na bağlı) modelle çelişen sabit konumu kırmızı yapsın.
8. Bozma: yanlış konum, üç alanlı pencere, eksik kurucu argümanı, belirsiz işaretleme noktası beklenen iletiyle kırmızı; ayrıca en az üç onarılmış sınamada gerçek bir çizim bozması (derlenen kopyada) hâlâ yakalanıyor.
9. Yeni belge sayfası eklersen envanter satırını (`docs/drivers/codexN_belgeler.tsv`) da ekle. `codex164_ilerleme.md`, `docs/drivers/codex164_bulgular.md` (onarılan her hedefin önce/sonra rc'si ve süresi). `calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 lint` yeşil (`git fetch` yapma).
