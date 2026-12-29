# CODEX GÖREVİ 187 — JSON, metin arama ve sayı yazma: C'nin en iyi kitaplıklarının hızına

**1.0 ölçütü: H0 (hız)**. **Bu dalgada `stdlib/json.kem`, `stdlib/arama.kem`, `stdlib/regex.kem`, `stdlib/kesir.kem` değiştirmek SERBESTTİR** (genel imza, sonuç ve hata iletileri aynı kalır).

**Neden:** Kullanıcının kararı: hız olabilecek en üst seviyeye çıkacak, tek sınır güvenlik. `calistir_hiz172`nin son tablosunda JSON işi C'nin 1,40 katı, arama 1,17 katı sürüyor; bunlar düz C karşılıkları, en iyi kitaplıklar (simdjson, ryu, memchr/teddy türü yöntemler) onlardan da birkaç kat hızlı. Dalga 185 aynı anda `matris`, `sirali`, `eslem`, `tablo`, `obek`, `metin`, `dizi`, `istatistik` modüllerini değiştiriyor: onlara DOKUNMA.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `runtime/`, `drivers/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, izin verilmeyen `stdlib` dosyaları. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2; süre gürültülü: en az 7 koşumun en iyisi, yükü yaz.
**DALGA TABANI:** `codex/dalga187` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** izinli dört `stdlib` dosyası, `tests/hiz187/**`, `tests/drivers/mk/187-*.mk`, `docs/drivers/codex187*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/187-*.tsv`, üretilen haritalar.

**DEĞİŞMEZ:** sınır denetimi, derinlik sınırı, bozuk girdinin aynı iletiyle reddi, kesirli sayının en kısa ve doğru yazımı, regex'in doğrusal süresi. `güvensiz` ile denetim atlatmak yok.

1. JSON okuma: önce yapısal baytları vektörle (`vektor_*` yerleşikleri) bulan dizin, sonra dallanması az ayrıştırma; kaçışsız dizgide kopyasız dilim; tamsayı ve kesirli sayıda hızlı yol, zor durumda bugünkü kesin yol. Yazma: kaçış taraması vektörle, tek büyüyen tampon.
2. Alt dizgi arama: seyrek bayt çiftiyle vektörlü aday bulma, en kötü durumda doğrusal; tek bayt arama ve sayma. Regex: değişmez önek/kümeyle atlama, tablo sürümlü otomat, bellek sınırı.
3. Kesirli sayı ↔ metin: en kısa gösterim için ryu/dragonbox türü yöntem; tüm `kesirli32` değerleri için örneklemeli, sınır değerlerinde tam karşılaştırma (`strtod`/`printf %.17g` kâhini).
4. Rastgele bozuk ve geçerli girdiyle eski sürümle birebir eşlik (en az 100 bin örnek).
5. Tablo: düz C, eski KEMGU, yeni KEMGU (MB/sn) ve kalan fark. Eksik derleyici ya da vektör yerleşiği C187-NNN olarak en küçük örnekle.

Kapanış: `calistir_hiz187` (60 sn'den kısa; süre yerine iş sayacı ve doğruluk; iyileştirmenin geri alınması kırmızı), `docs/drivers/codex187_bulgular.md`, `otomasyon/chatgpt/codex187_ilerleme.md`, envanter `docs/drivers/codex187_belgeler.tsv`. Yeşil: `calistir_hiz187 calistir_hiz175 calistir_hiz172 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen modüllerin kapıları (`git fetch` yapma).
