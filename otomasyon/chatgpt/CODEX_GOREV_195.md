# CODEX GÖREVİ 195 — Kitaplık yeni vektör yerleşikleriyle: JSON metni, düzenli ifade, sayma, süzme

**1.0 ölçütü: H0 / H1.6 (hız)**.

**Neden:** Dalga 194 derleyiciye `vektor_tablo`, `vektor_maske`, `vektor_bit_say`, `vektor_karistir`, `vektor_alt/ust/birlestir` ve vektörden vektöre `olarak` ekledi; deneylerde süzme SIMD C'yi geçti. Kitaplık bunları henüz kullanmıyor. Dalga 185 ve 187'nin ölçtüğü geride kalanlar: ASCII JSON metni C'nin %15'i, tek bayt sayma %17'si, düzenli ifade sabit sınıfı %23'ü, UTF-8 kod noktası %19'u, süzme %54'ü, ikili64 geniş üs %64'ü. Hedef: her biri aynı işi yapan elle yazılmış SIMD C'nin en az %80'i; hiçbir iş bugünden yavaş olmasın.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**KİTAPLIK İZNİ:** `stdlib/` içinde yalnız `json.kem`, `regex.kem`, `metin.kem`, `dizi.kem`, `utf8` ile ilgili dosya ve gerekiyorsa yeni bir iç yardımcı modül. Genel işlevlerin adı, imzası, sonucu, hata iletisi ve panik davranışı bit bit aynı kalır.
- `vektor_tablo` x86_64'te SSSE3 ister ve QEMU'nun `qemu64` işlemcisi bunu desteklemez (G616): kitaplıkta KULLANMA. Gereken yerde C195-NNN olarak kazancını yaz.
- `güvensiz` ekleme; bütün bellek erişimi sınır denetimli yerleşiklerle.

**DOKUNMA:** `src/`, `selfhost/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/kullanici/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok; tam, geniş ve dayanıklılık takımı yok. Üretilen programları bellek sınırı altında koştur.
**DALGA TABANI:** `codex/dalga195` dalının ilk commit'i (taban `entegre/paket118`).
**KAPSAM:** yukarıdaki `stdlib/` dosyaları, `test/stdlib/**`, `tests/stdlib/**`, `tests/hiz195/**`, `tools/belge/sozlesme.tsv`, `tests/drivers/mk/195-*.mk`, `test/altin/` (yalnız araçla, yalnız kitaplık değişikliğinin satırları), `docs/drivers/codex195*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/195-*.tsv`, üretilen haritalar.

1. Ölç (yedi koşum, ortanca, sabit çekirdek): altı işin nerede zaman geçirdiği; `185` ve `187` ölçü araçlarını yeniden kullan. Karşılaştırılan C aynı işi yapsın (185/187'nin düz C'si JSON metninde yalnız sayıyorsa bunu düzelt ve yaz).
2. Uygula; her iş ayrı commit, kazanmayan geri alınır.
3. Eşlik: eski kitaplıkla en az 500 bin girdi (geçerli, bozuk, blok sınırlarında tırnak/ters bölü/çok baytlı karakter, 0..200 her boy) birebir aynı sonuç.
4. Dalga 185'in seçmeli modülleri `gruplu.kem.in` ve `paralel.kem.in`: bağımsız inceleme koşturulmuş sınama istiyor. `grup_ara` 25 bitlik başlangıç grubu kullanıyor (büyük tabloda dağılım): düzelt ve sına. İkisini kitaplığa kur (sözleşme, kâhin, belge satırları) ya da neden kurulamadığını yaz.
5. İkili boyu: hiçbir modül yalnız içe alındı diye 4 KB'tan fazla kod eklemesin.

Kapanış: `calistir_hiz195` (60 sn'den kısa; komut sayısı tavanları, eşlik, bozmalar), `docs/drivers/codex195_bulgular.md`, `otomasyon/chatgpt/codex195_ilerleme.md`, envanter `docs/drivers/codex195_belgeler.tsv`. Yeşil: `calistir_hiz195 calistir_hiz185 calistir_hiz187 calistir_hiz172 calistir_altin_cikti calistir_altin_sonuc calistir_asan_matris calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve kitaplık kapıları (`git fetch` yapma).
