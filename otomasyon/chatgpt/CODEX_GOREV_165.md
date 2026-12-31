# CODEX GÖREVİ 165 — Matris 2: değiştirme yolları, geçici değerler ve bağlam tipi

**1.0 ölçütü: H3** (H3.1 geçerli programlar beklenen sonucu verir).

**Neden:** Dalga 163'ün matrisi 5.048 birleşimde tek kusur kökü buldu. Buna karşılık elle yazılmış programlarda matrisin hiç üretmediği şekillerde yanlış sonuçlar var: başvurunun başvurusu üzerinden YAZMA, `küresel` üzerinde değiştiren yöntem, geçici değere başvurunun tipi, bağlanan ad üzerinden yazma. Yani eksenlerde boşluk var; onu kapat ve matrisin gerçekten yakaladığını göster.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". `docs/drivers/codex163_bulgular.md`yi oku; aynı altyapıyı genişlet, ikinci bir matris yazma.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga165` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, en çok 3 işçi, QEMU yok, tam ve geniş takım yok. Derleyici ve üretilen her program bellek (2 GB) ve süre (10 sn) sınırıyla koşar.
**KAPSAM:** `tools/matris163/**`, `tests/matris163/**`, `tests/drivers/mk/163-matris.mk`, `tools/kosucu/bellek.tsv`, `docs/drivers/codex165*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/163-*.tsv`, üretilen haritalar.

1. Yeni yerler: `&değişken &değişken T` (açıkça `*` ile), `&değişken T` tutan yapı alanı, değiştiren yöntemin alıcısı (yerel, alan, öğe, `küresel`), `&değişken` ile gelen `eşleş` ve `için` bağlaması, generic yöntemin alıcısı, özelliğin varsayılan gövdesindeki `kendin`, geçici değere başvuru (`&f()`, `&bir()`, `&hiç`, `&[]`, `&Çeşit::Boş`), modül işlevine başvuruyla geçen değer.
2. Yeni işlemler: alan yazma, iç alan yazma, bütün değeri yazma, öğe yazma, değiştiren yöntem çağırma, art arda iki yazma ve özgünden okuma, başvurudan kopya alıp özgünü değiştirme, sonucu ikinci bir başvurudan okuma. Değer hem yazılan yoldan hem ÖZGÜN addan okunur; komşu alanların bozulmadığı da ölçülür.
3. Bağlam tipi ekseni: aynı literal, `bir()`, `hiç`, `[]` ve `değer(..)`; bildirim, argüman, dönüş, alan, öğe, atama, `eşleş` kolu ve `&` altında; tam8, tam64, dtam64, kesirli32, yapı ve iç içe `seçimlik` tipleriyle.
4. Değerlendirme sırası ve kısa devre: argümanlar, işleç tarafları, yapı alanları, dizi öğeleri; her adım bir günlüğe iz bırakır, beklenen sıra tanımdan gelir. `ve`/`veya` sağ yanı `sabit`, işlev, yöntem ve dosyada `sabitsüre` varken de ölçülür.
5. Geçerlilik ve beklenen değer yalnız `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md`den. Susan yer "belirsiz" diye listelenir, tahmin edilmez. 163'ün 424 belirsiz birleşimini de köke göre grupla ve tanımın yanıtlaması gereken soruları (en çok 15) kısa listele: soru, örnek, derleyicinin bugünkü davranışı.
6. Bulguları köke göre kümele (C165-xxx): en küçük örnek, kural, beklenen, gelen, etkilenen birleşim sayısı. Derleyiciyi düzeltme, kaynağında neden arama. Bilinen sapmalar `acik.tsv`ye.
7. Duyarlılık ölçümü: üretilen LLVM çıktısında (kaynakta değil) yazmayı atlayan, adresi değerle karıştıran, genişliği daraltan ve sırayı değiştiren en az 8 küçük bozma; matris her birini hangi birleşimle yakaladı, hangisini yakalamadı.
8. `calistir_matris163` 90 saniyenin altında kalır. `codex165_ilerleme.md`, `docs/drivers/codex165_bulgular.md`. `calistir_matris163 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari lint` yeşil (`git fetch` yapma).
