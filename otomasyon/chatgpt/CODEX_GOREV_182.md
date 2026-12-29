# CODEX GÖREVİ 182 — Tam takımı yarı süreye indirmek

**1.0 ölçütü: H1.6 / H8** (tek derleyiciyle bütün takımlar; hızlı geri bildirim her işi hızlandırır).

**Neden:** Tam takım G6'da (i5-10500T, 12 iş parçacığı, 16 GB) `J=4` ile 61–64 dakika. Kapıların toplamı 243 dakika, işlemci yarı boş: çok sayıda kapı QEMU'nun sabit beklemesini ya da aynı imajın yeniden kurulmasını bekliyor. Yük altında birkaç kapı (`calistir_arm_http111`, `calistir_arm_oturum104`, `calistir_arm_smp`, `calistir_bm_x86_acilis_suresi`) düşüyor, tek başına yeşil. Süre dökümü (ad, başlangıç, bitiş, rc): `~/kemgu_benim/takim/ham.txt` (yalnız okunur). En uzunlar: `kurulum_komutlari` 624 sn, `calistir_x86_surucu_seri` 456, `calistir_kem_os_arm_ag` 342, `calistir_bm_x86_boru` 297, `calistir_surucu_konak` 223, `calistir_bm_x86_ekran_fare_bolum_ps2` 222.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma (G6 ölçümünü ben yapacağım).
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga182` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `Makefile`, `tests/**`, `test/*.sh`, `test/olcum/**`, `tools/kapi/**`, `tools/**` içindeki sınama koşucuları, `docs/drivers/codex182*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/**`, üretilen haritalar. Dalga 179 ve 181 aynı anda `tests/qemu` ve `tests/drivers` içinde kendi kapılarını değiştiriyor: ortak yardımcılarda dar kal.

**DEĞİŞMEZ:** hiçbir sınama iddiası, bozma, tur sayısı gerekçesi ya da eşik GEVŞETİLEMEZ. Bir kapı daha az şey sınıyorsa kısalmış sayılmaz. Her değişen kapıda: sınadığı koşulların listesi önce/sonra aynı ve kendi bozması hâlâ kırmızı.

1. Dökümden en uzun 40 kapıyı ayır: işlemci mi, bekleme mi, yeniden kurma mı? (yerelde tek tek ölç: duvar süresi, kullanıcı+sistem süresi, tepe bellek.) Tablo bulgu belgesine.
2. Sabit `sleep`/uzun yoklama aralığı → olay ya da çıktı beklemesi (var olan `bekle` yardımcısı). Aynı girdiden aynı imajı birden çok kapı kuruyorsa ortak hedef yap. Bitmiş QEMU'yu bekleyen süreler kalksın.
3. Uzun ve bölünebilir kapılar (ör. `kurulum_komutlari`, `calistir_x86_surucu_seri`) bağımsız parçalara ayrılsın ki `make -j` onları yayabilsin; seri kalması gerekenin nedeni yazılsın.
4. Zamanlama: işlemci yoğun ve bekleyen kapılar için ağırlık (`test/olcum` kaydında), toplam ağırlık sınırı ve bellek sınırı (16 GB makine). Uzun kapılar önce başlasın (kritik yol). Kapı kendi ağırlığını kilitle/kotayla tutar; `make` dışında yeni araç gerekmesin.
5. Yük duyarlı dört kapının kırmızısını kökten çöz: süreyi konuk zamanıyla ya da iş sayacıyla ölçsünler, kaynak çekişmesinde kendileri tek başına yuva istesinler; eşik büyütmek çözüm değildir.
6. Benzetim: dökümdeki süreler ve yeni parçalarla `J=4,6,8` için beklenen duvar süresini hesaplayan küçük araç. Hedef: 12 iş parçacığında ≤ 35 dakika.

Kapanış: `calistir_takim182` (60 sn'den kısa), `docs/drivers/codex182_bulgular.md` (kapı başına önce/sonra), `otomasyon/chatgpt/codex182_ilerleme.md`, envanter `docs/drivers/codex182_belgeler.tsv`. Yeşil: `calistir_takim182 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değiştirdiğin her kapı (`git fetch` yapma).
