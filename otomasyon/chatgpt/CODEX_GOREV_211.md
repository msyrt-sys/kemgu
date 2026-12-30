# CODEX GÖREVİ 211 — Bütün program ligi: bilinen algoritmalar, doğal KEMGU'ya karşı iyi yazılmış C

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Döngü biçimleri (dalga 204) ve kitaplık işlevleri (dalga 198, 202, 206) tek tek ölçüldü. Bir kullanıcının yazacağı BÜTÜN program ölçülmedi: işlev sınırı, yapı düzeni, ayırma, özyineleme, tablo erişimi, kayan nokta ve dal birlikte. Hedef C'ye yetişmek değil, geçmek; tek sınır güvenlik.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex204_bulgular.md`, `docs/drivers/codex172*`, `docs/drivers/codex206_bulgular.md`, `docs/drivers/codex206_yamalar/README.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** İzlenen `selfhost/codegen.kem` dosyasını kendi dalında değiştirebilirsin. Sınırları:
- Sınır denetimi kaldırılmaz; var olan kapı yöntemiyle döngü dışında bir kez sorulabilir. Kapı tutmazsa denetimli yol koşar. Panik iletisi, sırası ve panikten önceki yan etkiler aynı.
- Kanıt yoksa bugünkü yol kalır: gövde diziyi büyütebilir, küçültebilir, başka dizi bağlayabilir, takma adla yazabilir.
- Tip, sahiplik, bölge, tahliye ve görev kurallarına dokunma. `sabitsüre` ve `gerçekzamanlı` işlevlerde çıktı değişmez. `-none` çekirdek hedefinin çıktısı bit bit aynı.
- Kayan noktalı toplamada sıra değiştirme (hızlı matematik bayrağı) yok; aritmetik taşma sarar (`nsw`/`nuw` yalnız kanıtlı dizin hesabında).
- Derleyici eski tohumla kurulmalı; kaynak iki kez kendini derleyince aynı çıktı.
- Yalnız üretilen IR'ın hızı. Kural, tanı ve kabul kümesi değişmez.

**DOKUNMA:** `src/`, `runtime/`, `drivers/`, `stdlib/`, `editor/`, `tohum/`, `test/check_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. `sabitsüre` ve gizli değer yolu, bölge kanıtı ve denetleyici kuralları değişmez. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok; tam, geniş ve dayanıklılık takımı yok. Üretilen programları bellek sınırı altında koştur.
**DALGA TABANI:** `codex/dalga211` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `tests/lig211/**`, `selfhost/codegen.kem` (yukarıdaki sınırla), `test/cg_korpus/cg_lig211_*.kem` (yalnız yeni), `tests/drivers/mk/211-*.mk`, `test/altin/` ve `tools/altin/` (yalnız araçla), `docs/drivers/codex211*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/211-*.tsv`, üretilen haritalar.

1. On beş program, her biri tek dosya KEMGU ve tek dosya C11: n-cisim, fannkuch, spektral norm, mandelbrot, ikili ağaç (yapı + `seçimlik` + dizi dizini), k-nükleotit (kendi karma tablosu), ters tamamlayan, N-vezir (özyineleme), Floyd–Warshall, LU ayrıştırma, 2B ısı yayılımı (iki tampon), en kısa yol (ikili yığınlı Dijkstra), LZ77 benzeri sıkıştırma ve açma, sözcük sayımı (1 MiB metin), basit sanal makine yorumlayıcısı (`eşleş` ile işlem dağıtımı). KEMGU sürümü doğal yazılsın: `güvensiz` yok, hile yok, bir kullanıcının ilk yazacağı biçim. C sürümü iyi yazılmış, aynı algoritma ve aynı veri düzeni; `restrict` kullanan ikinci C sütunu ayrı olsun. Çıktı ve denetim toplamı eşit.
2. Ölçüm: clang -O3, aynı `-mcpu`/`-march`; CPU süresinin ortancası, çekirdek sabit (`taskset`), komut sayısı da yazılsın (QEMU/sayaç yoksa mevcut `tools/hiz/sayac.c` yolu). Üç boy. Tablo `docs/drivers/codex211_lig.tsv`. Tepe bellek de sütun olsun.
3. C'nin %100'ünün altındaki her program için neden: sıcak döngünün iki tarafın makine kodunda yan yana gösterimi ve payı sayıyla (sınır denetimi, başlık yeniden okuma, takma ad kuşkusu, ayırma, kopya, çağrı kuralı, kaçan yapı).
4. En büyük üç ortak nedeni derleyicide gider. Bir nedeni gidermek programa özel tanıma kuralı YAZMAK DEĞİLDİR; genel kural olsun ve en az iki programı ya da döngü ligini hızlandırsın. Gidermesi kural değişikliği isteyenleri (takma ad, sahiplik, bölge) yapma: `docs/drivers/codex211_yamalar/README.md`ye en küçük örnek ve beklenen kazançla yaz.
5. Aynı işi iki kez hızlandıran KEMGU'ya özgü olanakları ayrı sütunda göster (vektör tipi, `görev_başlat` ile çok çekirdek): sürüm "hızlı KEMGU", yine `güvensiz` yok. C'yi kaç kat geçtiği yazılsın.
6. Eşlik: her programın sonucu -O0, -O2, -O3 ve ASan altında aynı; derleyici değişikliği için `tests/dongu204` eşliği yeniden. Kazanmayan değişiklik geri alınır.
7. Bulunan derleyici kusuru C211-NNN; en küçük program ve yama önerisi.

Kapanış: `calistir_lig211` (60 sn'den kısa; komut sayısı tavanları ve sonuç denetimi, süreye bağlı değil; bozmalar), `docs/drivers/codex211_bulgular.md`, `otomasyon/chatgpt/codex211_ilerleme.md`, envanter `docs/drivers/codex211_belgeler.tsv`. Yeşil: `calistir_lig211 calistir_dongu204 calistir_hiz172 calistir_hiz175 calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_esdeger calistir_dizi_sinir_test calistir_codegen_bootstrap calistir_bozma_taramasi calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
