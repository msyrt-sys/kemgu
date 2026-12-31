# CODEX GÖREVİ 162 — Kullanıcı gözüyle 40 gerçek program

**1.0 ölçütü: H2, H3** (H2.1 dil tanımı, H3.1 geçerli programlar beklenen sonucu verir).

**Neden:** Dil sınamalarının çoğu tek kuralı deneyen 10-30 satırlık örnekler. Kurallar gerçek boyutta bir programda bir araya gelince ne olduğunu ölçmüyoruz: geçerli kod haksız reddediliyor mu, sonuç doğru mu, ileti yol gösteriyor mu? 1.0'ı ilk deneyen kişi tam bunu yapacak.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga162` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam takım ve geniş takım yok. Üretilen her program bellek (2 GB) ve süre (10 sn) sınırıyla koşar.
**KAPSAM:** `ornekler/gercek/**`, `tests/gercek162/**`, `tests/drivers/mk/162-gercek.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `belgeler/README.md` (tek satır), `tools/kosucu/bellek.tsv`, `docs/drivers/codex162*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/162-*.tsv`, üretilen haritalar.

1. 40 program, her biri 100-300 satır, en az 10'u iki ya da daha çok dosyalı. Dili yalnız `belgeler/dil/` ve `belgeler/kitap/`tan öğren, derleyici kaynağına bakma. Konular farklı olsun: metin işleme, hesap defteri, takvim, matris, çizge arama, öncelik kuyruğu, ifade hesaplayıcı, ayrıştırıcı, sanal makine, CSV/JSON dönüştürme, sıkıştırma, oyun kuralları, benzetim, küçük veritabanı, metin sarma, sıralama ailesi, büyük sayı, kesirli hesap, generic kapsayıcı, özellikle çok biçimlilik, kapanışlarla boru hattı, `sonuç` ile hata taşıma, `görev` ve `kanal` ile iş bölme, dosya okuma/yazma, `tekkez` ile kaynak yönetimi.
2. Her programı ÖNCE belgeye göre yaz, sonra derle. İlk denemede reddedilen her satırı kaydet: ileti, neden, düzeltme ve sınıf (benim hatam / belge eksik ya da yanıltıcı / ileti yol göstermiyor / belgeye göre geçerliydi). Derleyiciye uysun diye programı sessizce değiştirme. Kayıt `docs/drivers/codex162_ilk_deneme.tsv`.
3. Beklenen çıktı programdan kopyalanmaz: aynı işi yapan bağımsız Python kâhini ya da elle hesaplanmış sabit değer. En az üç girdi: olağan, sınır, bozuk girdi.
4. Her program -O0 ve -O2'de aynı çıktıyı verir. Bir alt kümede iki dosyaya bölünmüş hâl tek dosyalı hâliyle aynı çıktıyı verir.
5. "Belgeye göre geçerliydi" ve yanlış sonuç bulguları: en küçük örnek, kural kimliği (DT-…), beklenen, gelen. C162-xxx. Derleyiciyi düzeltme, programda dolanma yolu kullan ve satırda bulgu numarasını an.
6. Belge eksikleri: hangi sayfada hangi cümle eksikti, önerilen cümle. Belgeyi değiştirme, listele.
7. Kapı `calistir_gercek162` (60 saniyeden az, `test_tumu`na bağlı) bütün programları derler, koşar, kâhinle karşılaştırır. Bozma: yanlış beklenen çıktı, eksik program, sıfır program, zaman aşımı beklenen iletiyle kırmızı.
8. `ornekler/gercek/README.md`: her programın bir satırlık tanıtımı ve gösterdiği dil özellikleri.
9. `codex162_ilerleme.md`, `docs/drivers/codex162_bulgular.md`. `calistir_gercek162 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari lint` yeşil (`git fetch` yapma).
