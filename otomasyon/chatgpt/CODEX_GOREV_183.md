# CODEX GÖREVİ 183 — Kural korumasını tamamlamak: ulaşılmayan ve gizli tanı noktaları

**1.0 ölçütü: H3.2** (her garantiye karşı örnek, sabotaj ve olumlu örnek).

**Neden:** `calistir_kural_sabotaj` (`tests/drivers/mk/95-kural.mk`, `tools/kural/olc.py`) paket 113'ten beri kırmızı: `tests/kural/noktalar.tsv` 505 satırda bayat. Çoğu ad değişikliği (`parse_tip` → `parse_tip_ic`). Ama paket 116'da ölçülen tablo (`~/kemgu_benim/kural/yeni116.tsv`, yalnız okunur) gerçek kayıplar da gösteriyor:
- Hiçbir örneğin ulaşmadığı, gerekçesi de olmayan dört nokta: `P072 ayr_derin`, `P073 ifade_derin`, `T043 tekli_kontrol`, `T006 kontrol_dugum_ic`.
- Eskiden "yakalandı" olup şimdi "gizli" olanlar: `CT003 arite_arg_kontrol`, `LR002 kontrol_dugum_ic`, `LR002 metot_arg_kontrol`, `MUAF drf_arg_tipi`.
- Yeni ve "gizli" olanlar: `L013 sayi_ekle`, `LC001 kontrol_dugum_ic`, `LC001 lin_bagli_kapanis`, `LR002 lin_tip_argumani`, `P010 parse_blok_ic`, `P124`/`P318b`/`P354 parse_tip_ic`, `P212`/`P214 parse_desen_ic`, `L010 karakter_emit`.
- `tests/kural/izsiz.tsv` içinde artık ulaşılan bir nokta (`122412169`) duruyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, ölçüm aracının işçi sayısı en çok 4; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga183` dalının ilk commit'i (taban `entegre/paket117`; derleyici 116'dan farklı, sayıları kendi tabanında yeniden ölç).
**KAPSAM:** `test/kural_korpus/**`, `tests/kural/**`, `tools/kural/**`, `tests/drivers/mk/95-kural.mk`, `tests/drivers/mk/183-*.mk`, `docs/drivers/codex183*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/183-*.tsv`, üretilen haritalar.

1. Tabloyu önce ölç, `noktalar.tsv`yi hemen yenileme. Eski ve yeni tabloyu (kod, işlev, tür) anahtarıyla karşılaştıran küçük bir araç yaz: "yakalandı → gizli/izsiz" olan her nokta adıyla çıksın ve kapı bunu ad değişikliğinden ayrı, okunur bir iletiyle söylesin.
2. Yukarıdaki her nokta için o tanıyı TEK neden yapan en küçük örnek ve kabul edilen ikizi: nokta susturulunca hüküm değişmeli ("yakalandı"). Bir noktaya ulaşılamıyorsa en az üç ayrı deneme ve koddan gerekçe `izsiz.tsv`ye; önündeki hangi denetimin onu kapattığını satırıyla yaz. Gerekçe uydurma.
3. Tablodaki öteki "gizli" noktalar için de aynı iş, süre yettiğince; yapılamayanlar nedeniyle listelensin.
4. En son `noktalar.tsv`, `ciftler.tsv`, `tekil.tsv` ve `izsiz.tsv` aracın kendisiyle yenilensin.
5. Aracın süresini ölç; sonucu değiştirmeden kısaltılabiliyorsa kısalt.

Derleyicide hata görürsen düzeltme: en küçük örnekle C183-NNN olarak yaz.

Kapanış: `docs/drivers/codex183_bulgular.md` (nokta başına önce/sonra), `otomasyon/chatgpt/codex183_ilerleme.md`, envanter `docs/drivers/codex183_belgeler.tsv`. Yeşil: `calistir_kural_sabotaj calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
