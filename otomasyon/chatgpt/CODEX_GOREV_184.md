# CODEX GÖREVİ 184 — Kabukta ve masaüstünde gerçek kullanım: günlük işlerin eksikleri

**1.0 ölçütü: H6.4 / H6.2** (önerilen uygulamalar ve pencere yönetimi QEMU'da kâhinle eşleşir; aynı betikler sonra G6'da kullanılacak).

**Neden:** Uygulamaların çizimleri tek tek sınanıyor, ama birinin oturup bir saatlik gerçek iş yaptığı uzun akışlar az. Hız dalgaları (173, 176, 179) ekran, disk ve ağ yolunu değiştirdi; kullanıcı düzeyindeki bozulmayı en iyi bu akışlar gösterir.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga184` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `test/kullanici/**`, `drivers/ekran/**`, `tests/qemu/**`, `tests/drivers/**`, `tests/drivers/mk/184-*.mk`, `docs/drivers/codex184*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `belgeler/` içinde yalnız kullanıcı kılavuzu, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/184-*.tsv`, üretilen haritalar. Dalga 182 sınama koşucularının bekleme ve ağırlıklarını değiştiriyor: ortak yardımcılarda dar kal.

1. Altı uçtan uca akış yaz, her biri x86_64 ve ARM64'te, ikili dosya karması ve piksel kâhiniyle: (a) dosya yöneticisinde klasör aç, dosya kopyala, taşı, adını değiştir, sil, geri al; (b) düzenleyicide Türkçe belge yaz, bul ve değiştir, kaydet, kapat, yeniden aç, içerik bayt bayt aynı; (c) terminalde program yaz, konuk içi derleyiciyle derle, çalıştır, hata alıp düzelt; (d) resim ve müzik aç, pencereleri döşe, büyüt, çalışma alanı değiştir; (e) ağdan dosya indir, sağlamasını doğrula, aç; (f) ayarları değiştir, oturumu kapat, yeniden aç, ayarlar duruyor.
2. Her akışta: hiçbir adım sessizce başarısız olmasın; dolu disk, salt okunur bölüm, kopan ağ ve var olan dosya için anlaşılır Türkçe ileti. Akış sonunda pencere, süreç, dosya tutamacı ve boş çerçeve sayısı başa dönsün; dönmüyorsa hangi adımın bıraktığını bul.
3. Klavye: her akış yalnız klavyeyle de tamamlanabilsin; odak sırası ve kısayollar kılavuzla aynı.
4. Bulunan kusurları kapsam içinde düzelt; önce kusuru gösteren sınama kırmızı olsun. Çekirdek ya da kitaplık gerektirenleri en küçük örnekle C184-NNN olarak yaz.

Kapanış: `calistir_akis184` (3 dakikadan kısa), `docs/drivers/codex184_bulgular.md`, `otomasyon/chatgpt/codex184_ilerleme.md`, envanter `docs/drivers/codex184_belgeler.tsv`. Yeşil: `calistir_akis184 calistir_hiz179 calistir_gunluk_masa127 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen uygulamaların kapıları (`git fetch` yapma).
