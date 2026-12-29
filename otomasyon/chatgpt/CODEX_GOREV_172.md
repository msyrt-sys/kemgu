# CODEX GÖREVİ 172 — KEMGU programı C'ye göre ne kadar hızlı: düzenli ölçüm

**1.0 ölçütü: H0** (hız, projenin üç kurucu ilkesinden biri).

**Neden:** Derleyicinin kendi hızı ölçülüyor, ÜRETTİĞİ programın C'ye göre hızı düzenli ölçülmüyor. Claude'un ilk altı denemesinde (`~/kemgu_benim/hiz/`, yalnız okunur): özyinelemeli çağrı 8,5×, matris 5,7×, yapı dizisi 4,7×, elek ve sıralama 1,5× C süresi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/dil/`, `test/kullanici/**`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga172` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam ve geniş takım yok. Ölçüm tek çekirdekte, en hızlı çekirdek türünde; CPU süresinin en azı.
**KAPSAM:** `tests/hiz172/**`, `tools/hiz/**`, `tests/drivers/mk/172-*.mk`, `docs/drivers/codex172*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/172-*.tsv`, üretilen haritalar.

1. En az 20 iş, her biri KEMGU ve eşdeğer C (aynı algoritma, aynı veri yapısı, aynı çıktı; C tarafında ucuz hile yok): çağrı/özyineleme, tamsayı döngüsü, bit işlemleri, elek, matris, sıralama, ikili arama, yapı dizisi, iç içe yapı, bağlı yapı/ağaç, hash tablosu, metin birleştirme, metin tarama/ayrıştırma, sayı↔metin, JSON benzeri ayrıştırıcı, `seçimlik`/`sonuç` ağırlıklı kod, `eşleş` ağırlıklı durum makinesi, generic kap, kapanış çağrısı, SHA-256, dosya okuma, görev/kanal.
2. C iki biçimde: düz `-O2` ve KEMGU'nun verdiği güvenceyle aynı (elle sınır denetimi, `-fwrapv`). İki oranı da yaz: ilki "C'ye uzaklık", ikincisi "güvencenin değil bizim payımız".
3. İşin gerçekten yapıldığını kanıtla: iki çıktı aynı, derleyici işi silmemiş (sonuç dışarıdan gelen girdiye bağlı), süre 50 ms'den uzun, tekrarlar arası yayılım yazılı.
4. Tepe bellek ve ikili boyu da ölçülür.
5. Her oranı 1,3'ün üstündeki iş için neden: IR'dan kanıtla (bölge aç/kapat, sınır denetimi, vektörleşmeme, gereksiz kopya, tahsis, yerleşik çağrısı). Elle değiştirilmiş IR ile her nedenin payını ölç. DERLEYİCİYE DOKUNMA; onarımları Claude yapıyor (bölge aç/kapat işi zaten sürüyor), sen kazanca göre sıralı liste ver.
6. Yerleşik ve çalışma zamanı işlevleri (metin, dizi büyütme, sözlük) için ayrı mikro ölçüm: en pahalı on işlem.
7. Kapı `calistir_hiz172`: mutlak süre değil ORAN; tavan bugünkü ölçümün %15 üstü, `tests/hiz172/tavan.tsv`. Yükten etkilenmeyecek ölçü seç (komut sayacı yoksa kullanıcı CPU süresinin en azı ve taban işe oran); aynı ikiliyle 20 kez koşturup yanlış kırmızı oranını ölç. 3 dakikadan kısa. İyileşince tavanı düşürmeyi hatırlatsın.
8. Tek sayfalık sonuç: `docs/drivers/codex172_hiz.md` (iş, C, KEMGU, iki oran, neden). Kötü sonuçları saklama.
9. Bozma: gereksiz bölge aç/kapatlı, denetimi iki kez yapan ve kopya ekleyen IR kapıda kırmızı.
10. `codex172_ilerleme.md`, `docs/drivers/codex172_bulgular.md`, belge envanteri `docs/drivers/codex172_belgeler.tsv`. Yeşil: `calistir_hiz172 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
