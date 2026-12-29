# CODEX GÖREVİ 204 — Döngü biçimleri ligi: doğal yazılan her döngü C kadar hızlı olsun

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Aynı iş, döngünün yazılış biçimine göre çok farklı hızda koşuyor. Örnek: yapı dizisi üzerinde `iken i < dizi_boyut(a) { … a[i].x … }` ARM64 ve x86-64'te vektörleşmiyor; `değişken n = dizi_boyut(a); iken i < n` biçimi ARM64'te vektörleşiyor. Programcı bunu bilmek zorunda olmamalı. Hedef: aşağıdaki biçimlerin en az %85'i C'nin %90'ında ya da üstünde; kalanların engeli kanıtla yazılı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex201_bulgular.md`, `LOOP.md` içinde D-1601, D-1604, D-1605 kayıtları, `tests/kapanis201/`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** İzlenen `selfhost/codegen.kem` dosyasını kendi dalında değiştirebilirsin. Sınırları:
- Yalnız döngülerin ürettiği IR. Hiçbir programın kabulü ve tanısı değişmez; bütün `.kem` dosyalarında eski/yeni `--check` sonucu aynı, IR farkı yalnız dokunulan döngü biçiminde.
- Sınır denetimi kaldırılmaz; var olan kapı yöntemiyle döngü dışında bir kez sorulabilir. Kapı tutmazsa denetimli yol koşar. Panik iletisi, sırası ve panikten önceki yan etkiler aynı.
- Kanıt yoksa bugünkü yol kalır: gövde diziyi büyütebilir, küçültebilir, başka dizi bağlayabilir, takma adla yazabilir.
- Tip, sahiplik, bölge, tahliye ve görev kurallarına dokunma. `sabitsüre` ve `gerçekzamanlı` işlevlerde çıktı değişmez. `-none` çekirdek hedefinin çıktısı bit bit aynı.
- Kayan noktalı toplamada sıra değiştirme (hızlı matematik bayrağı) yok; aritmetik taşma sarar (`nsw`/`nuw` yalnız kanıtlı dizin hesabında).
- Derleyici eski tohumla kurulmalı; kaynak iki kez kendini derleyince aynı çıktı.

**DOKUNMA:** `src/`, `runtime/`, `drivers/`, `editor/`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. `sabitsüre` ve gizli değer yolu, tahliye, bölge kanıtı ve denetleyici kuralları değişmez. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok; tam, geniş ve dayanıklılık takımı yok. Üretilen programları bellek sınırı altında koştur.
**DALGA TABANI:** `codex/dalga204` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `selfhost/codegen.kem` (yukarıdaki sınırla), `test/cg_korpus/cg_dongu204_*.kem` (yalnız yeni), `tests/dongu204/**`, `tests/drivers/mk/204-*.mk`, `test/altin/` ve `tools/altin/` (yalnız araçla), `docs/drivers/codex204*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/204-*.tsv`, üretilen haritalar.

1. Lig: en az 40 biçim × (64, 8192, 1 M öğe), her biri C karşılığıyla: `için`/`iken`, sınır `dizi_boyut(a)` / yerel / parametre / alan (`s.dizi`), adım 1, 2, -1; okuma, yazma, okuyup yazma, iki ve üç dizi, komşu öğe (`a[i-1]`), koşullu toplam, en küçük/en büyük, sayma, arama (erken çıkış), yapı dizisinde tek ve çok alan, iç içe dizi (`m[i][j]`), düz matris (`a[i*n+j]`), dar türler (tam8/dtam8/tam16), kesirli32/64, toplam türü öğeden geniş, `başvuru` parametresiyle gelen dizi, döngü içinde kısa işlev çağrısı.
2. Her geri kalan biçimin engelini -O3 IR'ından adlandır. Ortak köklere göre grupla, en çok biçimi açandan başla.
3. Düzelt, ölç, kazandırmayanı geri al. Kısa döngülerde (≤16 öğe) kapı maliyeti gerileme yapmasın.
4. x86-64 için üretilen IR'ı `clang -target x86_64-linux-gnu -O3` ile derleyip vektörleşmeyi doğrula (koşturma yok).
5. Kural başına bozma; en az 100 bin rastgele eşlik (sınır dışı erişen, döngüde diziyi değiştiren ve takma adlı örnekler dâhil), ASan matrisi.
6. Derleyicinin kendi derleme süresi ve ikilisi en çok %1 büyür.
7. Kapsam dışı kalan kökler: C204-NNN, en küçük program, yama önerisi.

Kapanış: `calistir_dongu204` (60 sn'den kısa; komut tavanları, eşlik, bozmalar), `docs/drivers/codex204_bulgular.md`, `docs/drivers/codex204_lig.tsv`, `otomasyon/chatgpt/codex204_ilerleme.md`, envanter `docs/drivers/codex204_belgeler.tsv`. Yeşil: `calistir_dongu204 calistir_kapanis201 calistir_lig198 calistir_hiz195 calistir_hiz187 calistir_hiz180 calistir_hiz175 calistir_vektor194 calistir_vektor191 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_dizi_sinir_test calistir_tahliye_dongu calistir_gorev_rho calistir_dil_tanimi calistir_kabul155 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
