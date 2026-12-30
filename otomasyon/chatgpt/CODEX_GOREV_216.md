# CODEX GÖREVİ 216 — Çok çekirdek: `paralel` ve `gruplu` kitaplığı, güvenli ve kolay

**1.0 ölçütü: H0 / H3**.

**Neden:** Tek çekirdekte C ile fark birkaç katla sınırlı. Yirmi çekirdekte veri yarışı olmadığı DERLEYİCİ tarafından kanıtlı paralel döngü, sıradan C programını on kat geçebilir. `stdlib/paralel.kem.in` ve `gruplu.kem.in` taslak duruyor, kurulmadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `stdlib/paralel.kem.in`, `stdlib/gruplu.kem.in`, `belgeler/` içindeki görev/kanal/DRF belirtimi, `stdlib/kilit.kem`, `docs/drivers/codex185*`; LOOP.md içinde yalnız G614 satırı.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**KİTAPLIK İZNİ:** `stdlib/paralel*`, `stdlib/gruplu*`, `stdlib/kuyruk.kem`, `stdlib/obek.kem`. DRF (veri yarışı yok) kuralını `güvensiz` ile DELME: var olan `görev`, `kanal`, `dondur` ve sahiplik taşımasıyla kur. Bir biçim bu kurallarla yazılamıyorsa yazma; C216-NNN olarak hangi dil ya da derleyici desteğinin gerektiğini ve kazancını sayıyla yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`, öteki `stdlib/` dosyaları (dalga 215). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga216` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `stdlib/paralel*`, `stdlib/gruplu*`, `stdlib/kuyruk.kem`, `stdlib/obek.kem`, `test/stdlib/**` (yeni dosya), `tests/paralel216/**`, `tools/belge/sozlesme.tsv`, `test/altin/` (yalnız araçla), `tests/drivers/mk/216-*.mk`, `docs/drivers/codex216*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/216-*.tsv`, üretilen haritalar.

1. Ölçüm: görev açma/birleştirme, kanal gidiş dönüş, dizi sahipliği taşıma bedeli; 1, 2, 4, 8, 16 görevde.
2. Taslakları bitir ve kur: `esle` (map), `indirge` (reduce), `tara` (scan), `sirala`, `parcala`. Sonuç görev sayısından bağımsız ve sıralı sürümle bit bit aynı (kesirli toplama sabit parça sırasıyla).
3. Küçük işte sıralıya düşen eşik (ölçülmüş); işçi havuzu, uyuyan işçi işlemci yakmaz; panikte bütün işçiler düzgün biter.
4. Kıyas: mandelbrot, matris çarpımı, sıralama, n-cisim, sözcük sayma, JSON satırları. C tek çekirdek, C + OpenMP (kuruluysa; kurma) ve KEMGU yan yana.
5. Yük dengesizliği: iş çalma ya da küçük parça dağıtımı; en kötü iki dağılımda ölç.
6. Belge: `belgeler/` altında bir sayfa, çalışan örneklerle.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C216-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex216_yamalar/`.

Kapanış: `docs/drivers/codex216_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex216_ilerleme.md`, envanter `docs/drivers/codex216_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kanal_omru calistir_gorev_rho calistir_altin_cikti calistir_altin_sonuc calistir_belge154 calistir_belge_baglari calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
