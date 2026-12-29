# CODEX GÖREVİ 201 — Kapanış alan döngüler: çağrı açılsın, döngü vektörleşsin

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Kitaplıkta C'nin en gerisindeki derleyici kaynaklı grup kapanış alan işler: `dizi.harita` %3, `katla_sag` %7, `indirgeme` %8, `indirgeme_tam` %9 (dalga 198 ligi, 14 işlev). `C198-001` yaması (kısa, kapanış alan gövdeye `alwaysinline`) denendi: `indirgeme` 1343 → 1089 ns, `katla_sag` 1588 → 1092 ns, `harita` hiç değişmedi; C 114–188 ns. Yani çağrı açılınca da döngü vektörleşmiyor. Hedef: bu 14 işlevde C'nin en az %60'ı, `harita`/`indirgeme`de %80'i.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex198_bulgular.md` (C198-001) ve `LOOP.md` içindeki D-1604 kaydı.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** İzlenen `selfhost/codegen.kem` dosyasını kendi dalında değiştirebilirsin. Sınırları:
- Yalnız kapanış alan ya da kapanış çağıran işlevlerin ürettiği IR. Hiçbir programın kabulü ve tanısı değişmez; `--llvm` çıktısı yalnız bu işlevlerde ve onları çağıranlarda değişebilir. Bunu bütün `.kem` dosyalarında eski/yeni IR karşılaştırmasıyla göster.
- Tip, sahiplik, bölge, tahliye ve görev kurallarına dokunma. Sınır denetimi kaldırılmaz; ancak var olan kapı yöntemiyle döngü dışında bir kez sorulabilir ve kapı tutmazsa denetimli yol koşar.
- Gizli (`sabitsüre`) değerli ve `gerçekzamanlı` işlevlerde hiçbir şey değişmez.
- Yalnız konak hedefi; `-none` çekirdek hedefinin çıktısı bit bit aynı.
- Derleyici eski tohumla kurulmalı; yeni dil özelliği kullanma. Kaynak iki kez kendini derleyince aynı çıktıyı vermeli.

**DOKUNMA:** `src/`, `runtime/`, `drivers/`, `editor/`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. `sabitsüre` ve gizli değer yolu, tahliye, bölge kanıtı ve denetleyici kuralları değişmez. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok; tam, geniş ve dayanıklılık takımı yok. Üretilen programları bellek sınırı altında koştur.
**DALGA TABANI:** `codex/dalga201` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `selfhost/codegen.kem` (yukarıdaki sınırla), `stdlib/dizi.kem` ve `stdlib/temel/**` (yalnız gövde; ad, imza, sonuç, panik aynı), `test/cg_korpus/cg_kapanis201_*.kem` (yalnız yeni), `tests/kapanis201/**`, `tests/drivers/mk/201-*.mk`, `test/altin/` ve `tools/altin/` (yalnız araçla), `docs/drivers/codex201*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/201-*.tsv`, üretilen haritalar.

1. Neden: her işlev için -O3 sonrası döngüyü göster. Engeli tek tek adlandır: dolaylı çağrı, her turda boy ve veri adresi okuma, yavaş kol çağrısının belleği değiştirebilir görünmesi, bölge aç/kapa, `dizi_ekle`nin büyüme kolu.
2. Çağrı: `alwaysinline` mı, doğrudan verilen kapanış için özelleştirilmiş gövde mi; ikisini ölç. Özyinelemeli, çok yerde çağrılan ve büyük gövdede ikili boyutu artmamalı; sınırı ölçüyle seç.
3. Döngü: kapanış diziyi değiştiremiyorsa (yakalamıyor ve gövdesinde yazma, ekleme, çağrı yok) var olan "bir kez sor, sonra doğrudan oku" kapısı bu döngüye de uygulanır. Kanıt yoksa bugünkü denetimli yol aynen kalır: kapanış diziyi büyütebilir, küçültebilir ya da başka dizi bağlayabilir.
4. Panik sırası ve iletisi, taşma davranışı, kapanışın çağrılma sırası ve sayısı bit bit aynı. Sayaçlı ve panikleyen kapanış örnekleri şart.
5. Kural başına bozma; en az 100 bin rastgele eşlik (kapanış diziyi değiştiren örnekler dâhil), ASan matrisi.
6. Derleyicinin kendi derleme süresi ve ikilisi en çok %1 büyür.

Kapanış: `calistir_kapanis201` (60 sn'den kısa; komut sayısı tavanları, eşlik, bozmalar), `docs/drivers/codex201_bulgular.md`, `otomasyon/chatgpt/codex201_ilerleme.md`, envanter `docs/drivers/codex201_belgeler.tsv`. Yeşil: `calistir_kapanis201 calistir_lig198 calistir_hiz195 calistir_hiz187 calistir_hiz180 calistir_hiz175 calistir_vektor194 calistir_vektor191 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_tahliye_dongu calistir_gorev_rho calistir_dil_tanimi calistir_kabul155 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` (`git fetch` yapma).
