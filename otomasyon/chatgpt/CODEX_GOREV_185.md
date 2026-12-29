# CODEX GÖREVİ 185 — Kitaplığı donanımın tavanına çıkarmak: vektör, önbellek, bütün çekirdekler

**1.0 ölçütü: H0 (hız)**. **Bu dalgada `stdlib/` değiştirmek SERBESTTİR** (genel imza ve anlam aynı kalır).

**Neden:** Kullanıcının kararı: hız olabilecek en üst seviyeye çıkacak, tek sınır güvenlik. C'ye yetişmek ara durak. Spark'ta ölçülen tavan (`~/kemgu_benim/tavan/t.c`, yalnız okunur): 1024×1024 matris çarpımı düz C'ye göre bloklu ve vektörlü 9–26 kat, on çekirdekle 39–42 kat; sütunlu düzende süzme 2–6 kat; bölgeden küçük ayırma `malloc`tan 11–18 kat hızlı. Dalga 175 ve 180 algoritmaları düzeltti ama tek çekirdekte ve çoğunlukla vektörsüz.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2; çok çekirdekli ölçüm en çok 10 iş parçacığı ve 5 saniyelik parçalar. Süre gürültülüdür: her sayıyı en az 7 koşumun en iyisiyle ver, yükü yaz.
**DALGA TABANI:** `codex/dalga185` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `stdlib/**`, `tests/hiz185/**`, `tests/drivers/mk/185-*.mk`, `docs/drivers/codex185*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `belgeler/` içinde yalnız kitaplık belgesi, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/185-*.tsv`, üretilen haritalar.

**DEĞİŞMEZ:** sınır denetimi, taşma anlamı, sabit süre kuralı ve sonuçlar aynı kalır; `güvensiz` ile denetim atlatarak hız kazanma YOK. Kesirli sayıda bit eşitliği korunur; toplama sırası değişecekse ayrı adla sun. Sıralamada kararlılık sözü aynı.

1. Dilin `vektor_*` yerleşikleri ve `görev`/`kanal` ile neyin yazılabildiğini ölç: hangi işlemler makinede gerçekten vektör komutuna iniyor (`llvm-objdump`)? Eksik yerleşikleri en küçük örnekle C185-NNN olarak yaz.
2. Matris çarpımı: önbellek bloklu, paketli, vektörlü çekirdek; sonra görevle satır bölüşümü. Küçük boylarda gerileme yok.
3. Sıralama: tamsayı anahtarda taban (radix) ya da dallanmasız bölme, vektörlü küçük parça ağı; büyük dizide görevle paralel birleştirme. Karşılaştırmalı genel yol da hızlansın.
4. Eşlem ve küme: denetim baytlarını vektörle tarayan açık adresli tablo (Swiss table düzeni); arama, ekleme, silme.
5. Metin ve dizi: arama, sayma, karşılaştırma, bölme, UTF-8 doğrulama, sayı ayrıştırma, toplama, en küçük/en büyük, süzme vektörlü.
6. `paralel` modülü: dizi üzerinde böl, eşle, indirge. Güvenli kodla kurulamıyorsa tasarımı ve eksik dil/çalışma zamanı parçasını yaz. Görev açma maliyetini ölç, eşik koy: küçük iş asla yavaşlamasın.
7. Tablo: her iş için dört sütun — düz C (`clang -O3`), eski KEMGU, yeni KEMGU tek çekirdek, yeni KEMGU çok çekirdek; yanında elle yazılmış en iyi C.

Kapanış: `calistir_hiz185` (60 sn'den kısa; süre yerine iş sayacı ve doğruluk; her iyileştirmenin geri alınması kırmızı), `docs/drivers/codex185_bulgular.md`, `otomasyon/chatgpt/codex185_ilerleme.md`, envanter `docs/drivers/codex185_belgeler.tsv`. Yeşil: `calistir_hiz185 calistir_hiz180 calistir_hiz175 calistir_hiz172 calistir_ct_bariyer calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen modüllerin kapıları (`git fetch` yapma).
