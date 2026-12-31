# CODEX GÖREVİ 150 — Dilbilgisi belgesi ile ayrıştırıcı aynı dili anlatsın

**1.0 ölçütü: H2** (`belgeler/KEMGU_1.0_Hedefi.md`: dil 1.0 olarak donar).

**Neden:** `belgeler/dil/gramer.md` 1.0'da donacak sözdiziminin tanımıdır. Bugünkü `calistir_dil_tanimi` yalnız belgenin kendi içinde tutarlı olduğunu denetler (tanımsız ad, erişilmeyen üretim, öncelik zinciri). Belgenin dediği her program derleniyor mu, derleyicinin kabul ettiği her program belgeye uyuyor mu, hiç ölçülmedi. Donmadan önce ölçülmeli.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga150` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Üretilen programı çalıştırırken süre ve bellek sınırı koy (`tools/derleme/sinirli.py`).
**KAPSAM:** `belgeler/dil/gramer.md` ve `editor.md`, `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md` (yalnız sözdizimi bölümleri), `belgeler/KEMGU_Grammar_EBNF.md`, `tools/belge/**`, `tests/belge/**`, `tools/derleme/gramer150*`, yeni `tests/drivers/mk/150-gramer.mk`, `docs/drivers/codex150*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Belgeden derleyiciye
1. `gramer.md` EBNF'ini okuyan ve ondan program üreten küçük bir araç yaz. EBNF'i ikinci kez elle yazma; tek kaynak belgedir. Her üretimin her seçeneği en az bir kez kullanılsın; kapsama tablosu çıkar.
2. Ayrıştırma ile tip denetimini ayır: aranan kusur SÖZDİZİMİ tanısıdır (hangi kodların sözdizimi tanısı olduğunu `belgeler/dil/tani.md`den al). Tip ya da ad hatası veren üretilmiş program kusur değildir. Bunu önce bilinen örneklerle kanıtla.
3. Belgenin kabul ettiği ama derleyicinin sözdizimi hatası verdiği her şekli en küçük programa indir ve kökünü yaz: belge mi yanlış, derleyici mi?
## B. Derleyiciden belgeye
4. Aynı EBNF'ten bir tanıyıcı üret (basit, geri izlemeli ya da Earley). Depodaki sözdizimi geçerli bütün `.kem` dosyalarını (korpuslar, kütüphane, sürücüler, örnekler, `selfhost/codegen.kem`) tanımalı. Tanımadığı her dosya bir bulgudur.
5. Geçerli programda tek sözcük silme, ekleme, yer değiştirme ve yineleme ile değişik üret. Derleyici ile tanıyıcının yanıtı ayrılan her şekli grupla. Öncelik ve birleşme yönünü de sına: `a - b - c`, `değil a == b`, `-a olarak T`, `a < b > (c)`, `>>` kapanışı, bloktan sonra `;`.
6. Derleyicinin fazladan kabul ettiği her şekil için öneri yaz: belgeye mi girsin, derleyici mi reddetsin? Karar sahibindir; tabloda bir satır, tek cümle gerekçe.
## C. İki belge ve editör
7. `KEMGU_Grammar_EBNF.md` ile `dil/gramer.md` arasındaki farkları bul. Eski belge yalnız tarihçe ise başına bunu yaz ve asıl belgeye gönder; bağlantıları bozma.
8. Editör dilbilgisindeki farkları (`editor.md`) yeni ölçüyle yenile.
## D. Kanıt ve teslim
9. Kapı `calistir_gramer150`: sabit tohumla kısa (2 dakikadan az) koşum, iki yön birlikte. Uzun koşum yalnız elle. Belge ya da tanıyıcı tek kuralda bozulunca kapı kırmızı olmalı; en az 10 bozma denemesi.
10. Belgeyi derleyicinin bugünkü kabulüne göre düzelt; dilin kuralını değiştiren düzeltme yapma, öneri olarak yaz. Dil tanımı cümlesi değişirse `python3 -B -X utf8 tools/belge/dilkural129.py --yenile`.
11. `codex150_ilerleme.md`, `docs/drivers/codex150_bulgular.md` (C150-001…). `calistir_gramer150 calistir_dil_tanimi calistir_editor_gramer calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
