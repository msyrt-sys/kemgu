# KEMGU 1.0 Hedefi

> **DURUM: ONAYLANDI (sahibi, 22.12.2026 — D-984).** Bu belge dalga seçiminin TEK
> ölçütüdür. Onay ölçütleri (H0–H8) kapsar; sondaki "Sahibinin kararını bekleyen sorular"
> açık kalır ve her biri ayrıca karara bağlanır. Ölçüt ekleme/çıkarma yalnız sahibinin kararıyla yapılır
> ve `DECISIONS_LOG.md`'ye D-numarasıyla yazılır.

## Neden

Dalga 1–74 boyunca bir "bitti" tanımı olmadı; her dalga yeni iş doğurdu. Aynı dönemde
maliyet büyüdü: tam takım 269 kapı, kabuk derleme belleği iki kez tavana dayandı
(D-977, D-980), paralel dalgalarda entegrasyon süresi arttı. Bu belge 1.0'ı ölçülebilir
ölçütlerle tanımlar. **Bütün ölçütler yeşil olduğunda KEMGU 1.0 çıkar.**

## Kurallar

1. Her yeni dalga ve her derleyici işi aşağıdaki ölçütlerden en az birine yazılı olarak
   bağlanır (görev dosyasının başında `1.0 ölçütü: H<n>`). Bağlanamayan fikir
   "1.0 sonrası" listesine gider.
2. Bir ölçüt yalnız **kabul kapısı** yeşilse "tamam" sayılır. Kapı yoksa ölçüt tamam değildir.
3. Ölçütlerin durum tablosu bu belgede tutulur; her ölçüt kapandığında D-numarası yazılır.
4. Bölüşüm: derleyici, dil ve stdlib işi (H0–H4) Claude'undur (Codex `src/`, `selfhost/`,
   `stdlib/`'e dokunmaz). İşletim sistemi, sürücü, masaüstü ve donanım işi (H5–H7) Codex
   dalgalarınındır. İki hat paralel yürür.

## Ölçütler

Aşağıdaki metin onaylanan hedefi tanımlar. Güncel ölçümleri
[durum tablosunda](#durum-tablosu), eski sayılarla bugünkü kapıların
[karşılaştırmasını](../docs/drivers/codex155_bulgular.md) okuyabilirsin.
Örneğin H0 için onaylanan karşılaştırma C ile yapılır. `calistir_derleme_olcum` güncel kabukta
tohum karşılaştırmasını sürdürür. Ayrıca ortak bir kabuk sürümünde,
aynı işlemci türü için [arşivdeki son C sürümünün yeniden ölçümünü](../docs/drivers/codex156_bulgular.md)
kullanır. Uygun taban yoksa C oranı verilmez.

### H0 — Başarım: KEMGU derleyicisi C derleyicisinden yavaş olamaz

"Dil yaptık ama C'den yavaş" bir 1.0 cümlesi olamaz. Derleyici, KEMGU ile yazılmış en büyük
programdır; onun hızı ve belleği dilin ve kütüphanenin ölçüsüdür. Bu ölçüt H1'den ÖNCE gelir.

**Kabul kapısı** (`calistir_derleme_olcum` genişler; iki derleyici de AYNI optimizasyon
düzeyinde derlenmiş olarak ölçülür, aynı makinede, aynı girdiyle):
- kabuk çekirdeği `--llvm`: KEMGU süresi ≤ C süresi; tepe bellek ≤ 1,25 × C;
- `--check`: aynı iki sınır (GitHub'ın paylaşılan koşucusunda yalnız bu süre oranı 1,25'e kadar geçer; koşucu hızı
  oranı 0,79–1,19 oynattı. Kabul ölçümü Spark'taki 1,0 sınırıdır);
- 5k/10k/20k sentetik sürücüler: süre doğrusal büyür (20k/5k oranı ≤ 4,5);
- ölçüm kapısı bu sınırları SERT hata olarak uygular (geçici tavan yükseltmeleri D-977/D-980
  geri alınır).

**Tarihî teşhis (20.12.2026, kabuk çekirdeği 29 950 satır, `--llvm`)**

| Yapı | C | KEMGU |
|---|---|---|
| 20 Aralık Makefile sürümü (`-O0` C; KEMGU IR optimizasyonsuz) | 2,7 sn / 104 MB | 9,6 sn / 244 MB |
| ikisi de `-O2` (KEMGU: çalışma zamanı LTO ile içe gömülü) | 1,5 sn / 104 MB | 5,0 sn / 244 MB |

Darboğaz sırasıyla (sayaçlı yapı + `gprof` örneklemesi):
1. **Doğrusal ad aramaları — zamanın yaklaşık yarısı.** Sembol tabloları paralel dizilerdir
   ve her arama baştan sona `metin_esit` taraması yapar (`fn_coz`, `ds_fn_tekil`,
   `secili_imza_anahtari`, `fg_bul`, `kuresel_ad_mi`, `yapi_idx`, `secili_belirsiz_mi`,
   `ust_islev_tanimli` …). C aynı aramayı karma tablosuyla yapar. `codegen.kem`'de bu desen
   742 yerde; `stdlib/eslem.kem` bile doğrusal.
2. **Her dizi erişimi ve dizgi karşılaştırması bir çalışma zamanı çağrısı** (`kdl_dizi_al_ptr`,
   `kdl_metin_esit`) — KEMGU ikilisi optimizasyonsuz bağlandığı için içe gömülmüyor. Yalnız
   yapı ayarı süreyi 9,6 → 5,0 sn indiriyor, çıktı bayt bayt aynı.
3. **Dizgi etiketleri:** AST düğüm türleri ve tipler dizgi olarak tutulur ve `metin_esit` ile
   karşılaştırılır (`"ISLEV"`, `"DISA"` …); anahtar sözcük tanıma 40 dallı bir dizgi
   karşılaştırma zinciridir (`anahtar_tip`).
4. **Dizgi uzunluğu taşınmaz:** `metin` NUL sonludur; `metin_bayt`/`metin_kes` her çağrıda
   `strlen` öder (D-782 sözcük çözümleyicide parçalara bölerek hafifletti).
5. **Bellek:** geçici bölgeler serbest kalmıyor (G52) → H4/E4k.

**Yol (sırayla, her adım kabuk IR'ı bayt bayt aynı kalarak ölçülür):**
1. Yapı: KEMGU ikilisi `-O2` + çalışma zamanı LTO (ve adil karşılaştırma için C de `-O2`).
2. Karma dizini: sıcak ad aramaları karma tablosuna; ardından genel bir `stdlib` karma tablosu
   (dilin kullanıcıları da aynı kazancı almalı).
3. Dizgi etiketlerinin tamsayı türlere çevrilmesi; anahtar sözcük tablosu.
4. Uzunluk taşıyan dizgi (çalışma zamanı temsili) — dil ve çekirdek etkisi ayrıca ölçülür.
5. Bellek: H4.

### H1 — Tek derleyici: KEMGU derleyicisi (C derleyici emekli)

KEMGU kendi derleyicisiyle derlenir. C derleyicisi (`src/`) üretim yolundan çıkar.

**Kabul kapısı:**
- (a) **Tohum:** depoda karması sabitlenmiş bir başlangıç tohumu bulunur (öneri: konak
  üçlüsü başına `tohum/codegen.<üçlü>.ll` LLVM IR). `make` yalnız `clang` + tohumla başlar;
  C derleyicisi derlenmez.
- (b) **Sabit nokta:** tohum → aşama 1 → aşama 2; aşama 1 ve 2'nin IR'ı bayt bayt aynı
  (bugünkü `calistir_codegen_bootstrap`'in tohumdan başlayan hâli).
- (c) **Mod paritesi:** C'nin bütün CLI modları KEMGU derleyicisinde var: `--lsp`,
  `--arayuz`, `--bagimliliklar`, `--birim`, `--birim-modul`, `--arayuz-dizini`,
  `--tahliye-uret`, `--tahliye`, `--no-verify`; WCET/gerçek zamanlı denetimler; tanı kodları.
- (d) **Bütün kapılar** (çekirdek, sürücü, bare-metal, QEMU, G6) tek derleyiciyle yeşil;
  `build/kemgu` artık KEMGU derleyicisidir.
- (e) **Fark kâhini korunur:** C↔self parite kapıları (`codegen_diff`, `checker_diff`,
  `bolge_operand`, `yapi_diff`, `ct_bariyer`, `baremetal_diff` …) bugün projenin ana
  savunmasıdır. C emekli olmadan önce son C sürümünün çıktıları **altın dosyalar** olarak
  dondurulur (`test/altin/`) ve kapılar altına karşı koşar. C kaynağı bir arşiv etiketinde
  (`c-kahin-son`) kalır; isteğe bağlı fark koşusu orada yapılabilir.
- (f) **Başarım:** kabuk derlemesi süre ≤ 2,0 × C-son, tepe bellek ≤ 160 MB
  (tavanlar D-977/D-980'deki geçici yükseltmelerin geri alınmasıyla).
- (g) Windows CI ve Linux CI tohumdan başlayarak yeşil.

### H2 — Dil 1.0 olarak donar

**Kabul kapısı:** `belgeler/` altında tek bir "KEMGU Dil Tanımı 1.0" (sözdizimi EBNF, 46
anahtar kelime, yerleşikler, tip kuralları, bellek modeli, panik politikası); her kural için
korpusta pozitif + negatif örnek ve kapı (`check_korpus`, `parse_korpus`); 1.0 sonrası
uyumluluk sözü (1.0 kaynakları 1.x'te derlenir). Açık dil kararları kapanmış ya da açıkça
1.0 dışına yazılmış (örn. D8e dinamik çağrı → 1.0 dışı).

### H3 — İlan edilen her güvenlik garantisi kanıtlı

**Kabul kapısı:** garanti envanteri (bellek güvenliği, null yok, exception yok, lineer
tipler, DRF, sabit süre, bölge kaçışı, sınır denetimi, MMIO/yetki) ve her garanti için:
düşmanca korpus + kural başına sabotaj + pozitif şekil (CLAUDE.md "Değişmez avı").
**Açık "SESSİZ YANLIŞ" bulgusu sıfır.** H1 sonrasında tek derleyiciyle yeniden koşulur.

### H4 — Bellek ilkesi tamamlanır (E4k / D-780)

**Kabul kapısı:** E4k-A tahliyesi iki derleyicide (H1 sonrası tek derleyicide) ve çekirdekte
açık; CLAUDE.md "Hız" ilkesi D-780 metnine güncellenir; G6'da 24 saat koşan bir hizmette
çekirdek ve kullanıcı yığını sınırlı kalır (ölçüm kapısı, eğilim sıfır).

### H5 — KEMGU-OS gerçek x86 donanımında (G6) günlük kullanılabilir

**Kabul kapısı (G6 kapısı `~/g6_kapi.sh` genişler):**
- açılış: PXE ve USB; kabuk ve masaüstü hazır satırları;
- **kendi yazılabilir alanı:** ağdan RAM diski (dalga 73) ve KEMGU'ya ayrılmış bir bölüm;
  Linux NVMe'sine ve kullanıcının USB belleğine yazma YOK (kâhinle);
- ağ (I219): DHCP, TCP, SSH sunucusu, Gizli Hat G6 ↔ Spark;
- USB klavye (Türkçe) + fare;
- **24 saat dayanıklılık:** ağ hizmeti + periyodik iş yükü, çökme yok, bellek sınırlı;
- her main birleşmesinde G6 kapısı otomatik koşar (bugün var: KABUK_HAZIR).

### H6 — Masaüstü arayüzü (G6'da)

KEMGU-OS'un grafik masaüstü gerçek donanımda fare ve klavyeyle kullanılır.

**Kabul kapısı:**
- G6'da GOP çerçeve tamponunda masaüstü açılır; `MASAUSTU HAZIR <G>x<Y>` + çizilen
  bölgelerin karmaları seri konsola (SOL) yazılır, kapı bunları aynı kurallarla üretilen
  beklenen değerlerle karşılaştırır (kâhin kuralı, gerçek ekran);
- pencere yöneticisi: aç/kapat/taşı/döşe/odak, fare + klavye kısayolları;
- 1.0 uygulama seti (öneri — sahibi onaylar): terminal, dosya yöneticisi, metin
  düzenleyici, resim görüntüleyici, ayarlar, sistem izleyici;
- QEMU'da her uygulama için piksel kâhini (bugünkü dalga 42/45/58 kâhinleri genişler);
- 8 saat masaüstü oturumu (betikli fare/klavye girdisiyle) çökmeden, bellek sınırlı.

### H7 — ARM64 gerçek donanımda en az bir kart

**Kabul kapısı:** bir fiziksel ARM64 kartta (Pi 4 / Tinker Board / Spark üzerinde
boot) KEMGU-OS kabuğa açılır; `smp_queue_arm` + bariyer sabotajı (E1d/E1e, D-490):
sabotajda KIRMIZI, bariyerle YEŞİL.

### H8 — Belgeler ve kurulum

**Kabul kapısı:** kurulum kılavuzu (tohumdan derleme, G6'ya PXE/USB), dil kitabı (H2'nin
öğretici eşi), KEMGU-OS kullanıcı kılavuzu güncel; belge kapıları yeşil; sürüm notları 1.0.

**Bugün (29.12)** [Belge denetimi](KEMGU_Test_Altyapisi.md#belge-değişikliğini-sınama) okur dizinini, kaynak başvurularını ve örnekleri tarar. `make calistir_kurulum` temiz kopyayı, `make calistir_kurulum_qemu` üç açılış yolunu, `make calistir_kitap` örnekleri, `make calistir_kilavuz` kabuk oturumlarını denetler. [Komut dökümü](../docs/drivers/codex120_komutlar.md) sınanmayan örnekleri ayırır. [Sürüm notları](Surum_Notlari_1.0.md) taslaktır.

## 1.0 sonrası (kapsam dışı)

Android hedefi; Linguist kabulü (kullanım eşiğine bağlı); Lean DRF V2 (F1a–F1f) —
*sahibi isterse H9 olarak eklenebilir*; G6'nın ihtiyaç duymadığı yeni sürücü ve
protokoller; yeni kripto ilkelleri; ses (sahibinin kararına kadar ertelendi);
D8e dinamik çağrı.

## Durum tablosu

Çalışma kopyasında `python3 -B -X utf8 tools/kabul/durum.py` çalıştır.
`--json` kanıt kaynağını, ölçümü ve kararın gerekçesini de gösterir.
[Ölçütler](../tools/kabul/olcut.tsv) ve [kullanım](../tools/kabul/README.md)
ayrı tutulur. Aşağıdaki bölüm `--kayitli --md` ile depodaki kanıtlardan
üretilir. Yerel koşumlar tabloya kendiliğinden girmez.

Otomatik kapı adları `calistir_` öneki olmadan gösterilir. Fiziksel
izlerdeki tarih ve commit eski belgenindir. D sütunu ilişkili kararı
gösterir. Bir satır ancak kendi kanıtı güncelse karşılanır. H2 için
[dil tanımı](dil/KEMGU_Dil_Tanimi_1.0.md) ve [uyumluluk](surum/1.0.md),
H8 için [sürüm notları](Surum_Notlari_1.0.md) geçerlidir.

**H2.2 · Anahtar sözcük dizini · = 46** (29.12.2026, onaylandı).
[Derleyiciden üretilen dizin](dil/anahtar.md) 46 sözcük içerir.
Aşağıdaki otomatik kayıtta görünen 41, önceki sayımın eşiğidir.

<!-- kabul155 başlangıç -->
<!-- kabul155 başlangıç -->

| Madde | İddia ve eşik | Kapı veya kayıt | Durum | Tarih · commit | D |
|---|---|---|---|---|---|
| H0.1 | Kabuk --llvm süresi · ≤ 1 × C, aynı makine, girdi ve optimizasyon | derleme_olcum | açık | — | D-982 |
| H0.2 | Kabuk --llvm tepe belleği · ≤ 1,25 × C | derleme_olcum | açık | — | D-983 |
| H0.3 | Kabuk --check süresi · Spark ≤ 1 × C, paylaşılan koşucu ≤ 1,25 × C | derleme_olcum | açık | — | D-986 |
| H0.4 | Kabuk --check tepe belleği · ≤ 1,25 × C | derleme_olcum | açık | — | D-987 |
| H0.5 | 5/10/20 bin satırda süre ölçeği · 20k/5k ≤ 4,5 | derleme_olcum | açık | — | D-1009 |
| H0.6 | C oranlarının zorunlu tutulması · Her aşım hata | derleme_olcum | açık | — | - |
| H1.1 | Depo tohumu · Karma doğrulanır, src olmadan derlenir | tohum_prova | açık | — | D-991 |
| H1.2 | Sabit nokta · İki kuşağın IR çıktısı özdeş | codegen_bootstrap | açık | — | D-1018 |
| H1.3 | Komut satırı ve tanılar · Donmuş senaryolarda fark yok | cli_kahin | bayat · Makefile | 2026-12-29 · 766ed45494 | D-995 |
| H1.4 | Dil sunucusu · Bütün LSP vakaları geçer | lsp_kahin | açık | — | D-995 |
| H1.5 | Gerçek zaman ve WCET · Kayıtlı tanılar aynı | rt_kahin | bayat · Makefile | 2026-12-29 · 766ed45494 | D-995 |
| H1.6 | Tek derleyiciyle bütün takımlar · Çekirdek, sürücü, çıplak hedef, QEMU ve G6 birlikte yeşil | takımlar+G6 | açık · kayıt bekleniyor · commit, tarih, koşu kimliği, sonuç, SHA-256 · Entegrasyon sorumlusu takım commit’i için G6 kabul günlüğünün satırını kaydetmeli. | — | - |
| H1.7 | Altın metin çıktıları · Tanı ve dökümlerde fark yok | altin_cikti | açık | — | D-1018 |
| H1.8 | Altın program sonuçları · IR yapısı ve çalışma sonuçları korunur | altin_sonuc | açık | — | D-1018 |
| H1.9 | C mirası · Donmuş hükümler korunur | c_mirasi | açık | — | D-1018 |
| H1.10 | Bozuk programlar · Donmuş kümenin tamamında açıklanmamış sapma yok | bozma_taramasi | açık | — | D-1018 |
| H1.11 | C arşivi · c-kahin-son etiketi korunur | c-kahin-son | açık · kayıt bekleniyor · commit, tarih, koşu kimliği, sonuç, SHA-256 · Yayın sorumlusu c-kahin-son etiketinin yayımlanan hedefini kaydetmeli. | — | D-1018 |
| H1.12 | Kabuk süresi · ≤ 2 × C-son | derleme_olcum | açık | — | - |
| H1.13 | Kabuk tepe belleği · ≤ 160 MB | derleme_olcum | açık | — | - |
| H1.14 | Tohumdan CI · Windows ve Linux yeşil | CI | açık · kayıt bekleniyor · commit, tarih, koşu kimliği, sonuç, SHA-256 · CI sorumlusu aynı commit için tohumdan Windows ve Linux koşu kimliklerini kaydetmeli. | — | - |
| H2.1 | Dil tanımı · Her kuralın olumlu ve olumsuz örneği geçer | dil_tanimi | bayat · Makefile | 2026-12-29 · 766ed45494 | D-1032…1044 |
| H2.2 | Anahtar sözcük dizini · = 46 | anahtar_kelime_kapisi | bayat · Makefile | 2026-12-29 · 766ed45494 | - |
| H2.3 | Kaynak uyumu ve açık dil kararları · 1.x sözü kesinleşir, kapsam dışı kararlar ayrılır | dil_tanimi | açık · 1.x sözü taslak veya eksik, dil kararları kesinleşmedi, G62, G375 | 2026-12-29 · 766ed45494 | - |
| H3.1 | Garanti korpusu · İhlal, modül ve geçerli programlar beklenen sonucu verir | garanti | açık | — | D-1023…1044 |
| H3.2 | Garanti envanteri · Her garantiye karşı örnek, sabotaj ve olumlu örnek | garanti | açık · açık bulgular G396 (MOD-002.24), G386 (ES-001), G441 (kural bağı gerekli), G428 (kural bağı gerekli), G500 (MOD-002), G550 (kural bağı gerekli), G747 (kural bağı gerekli), G749 (kural bağı gerekli), G932 (kural bağı gerekli), G960 (kural bağı gerekli), C129-002 | — | - |
| H3.3 | Tüm garantilerde açık sessiz yanlış · = 0 | garanti | açık · açık bulgular G396 (MOD-002.24), G386 (ES-001), G441 (kural bağı gerekli), G428 (kural bağı gerekli), G500 (MOD-002), G550 (kural bağı gerekli), G747 (kural bağı gerekli), G749 (kural bağı gerekli), G932 (kural bağı gerekli), G960 (kural bağı gerekli), C129-002 | — | - |
| H4.1 | Konakta E4k-A · Varsayılan tahliyede büyüme sınırlı | e4k_bellek | açık | — | D-1047 |
| H4.2 | x86_64 çekirdeğinde tahliye · Kabuk tekrarlarında tahliye etkin | bm_x86_kabuk_tahliye | açık | — | D-1070 |
| H4.3 | ARM64 çekirdeğinde tahliye · Kabuk tekrarlarında tahliye etkin | arm_kabuk_tahliye | açık | — | D-1071 |
| H4.4 | Bellek ilkesi · CLAUDE.md Hız metni D-780 ile uyumlu | CLAUDE.md | karşılandı | — | D-780 |
| H4.5 | G6 hizmet belleği · 24 saatte çekirdek ve kullanıcı yığını eğimi sıfır | fiziksel · dayanim | açık · fiziksel kayıt bekleniyor | — | - |
| H5.1 | G6 PXE açılışı · Kabuk hazır | fiziksel · g6_kapi | bayat · Makefile | 2027-01-01 · 96c1f910ba | - |
| H5.2 | G6 USB açılışı · Kabuk hazır | fiziksel · g6_kapi | açık · fiziksel kayıt bekleniyor | — | - |
| H5.3 | G6 masaüstü hazır işareti · PXE ve USB üzerinden görülür | fiziksel · g6_kapi | açık · fiziksel kayıt bekleniyor | — | - |
| H5.4 | G6 yazılabilir alan · Ağdan RAM diski ve ayrılmış bölüm çalışır | fiziksel · g6_kapi | açık · fiziksel kayıt bekleniyor | — | - |
| H5.5 | G6 disk seçimi · Ayrılmış bölüm belirlenir | - | kullanıcı kararı · sahibinin kararı bekleniyor | — | - |
| H5.6 | G6 yazma yasağı · Linux NVMe ve kullanıcı USB yazma sayıları sıfır | fiziksel · g6_kapi | açık · fiziksel kayıt bekleniyor | — | - |
| H5.7 | G6 I219 · DHCP adresi alınır | fiziksel · g6_kapi | bayat · Makefile | 2027-01-01 · 96c1f910ba | - |
| H5.8 | G6 ağ hizmetleri · TCP, SSH sunucusu ve Spark ile Gizli Hat çalışır | fiziksel · g6_kapi | açık · fiziksel kayıt bekleniyor | — | - |
| H5.9 | G6 fiziksel giriş · Türkçe USB klavye ve fare çalışır | fiziksel · g6_kapi | açık · fiziksel kayıt bekleniyor | — | - |
| H5.10 | G6 dayanıklılığı · 24 saat ağ ve periyodik yük, çökme yok, bellek sınırlı | fiziksel · dayanim | açık · fiziksel kayıt bekleniyor | — | - |
| H5.11 | Açılışın otomatik denetimi · Her main birleşmesinde G6 kapısı | main-otomatik-G6 | açık · kayıt bekleniyor · commit, tarih, koşu kimliği, sonuç, SHA-256 · G6 koşucusu her main birleşmesi için otomatik açılış günlüğünün satırını kaydetmeli. Ardışık birleşme eşiği kullanıcı kararı. | — | - |
| H6.1 | G6 GOP ekranı · Hazır satırı ve bölge karmaları kâhinle eşleşir | fiziksel · masaustu_denetle | açık · belge izi, imaj bilinmiyor | 2026-12-22 · 48f045ed | - |
| H6.2 | G6 pencere yönetimi · Fare ve kısayollarla aç, kapat, taşı, döşe, odakla | fiziksel · g6_kapi | açık · fiziksel kayıt bekleniyor | — | - |
| H6.3 | Uygulama listesi · 1.0 kümesi onaylanır | - | kullanıcı kararı · sahibinin kararı bekleniyor | — | - |
| H6.4 | QEMU piksel denetimi · Önerilen uygulamaların çizimleri kâhinle eşleşir | masa_kabul120 | açık | — | - |
| H6.5 | G6 masaüstü oturumu · 8 saat betikli giriş, çökme yok, bellek sınırlı | fiziksel · masaustu_denetle | açık · fiziksel kayıt bekleniyor | — | - |
| H7.1 | Kart ve kapsam · ARM64 kartın sürüme dahil edilmesi ve kart seçimi | - | kullanıcı kararı · sahibinin kararı bekleniyor | — | - |
| H7.2 | Fiziksel ARM64 açılışı · En az bir kartta kabuk hazır | fiziksel · smp_queue_arm | açık · fiziksel kayıt bekleniyor | — | - |
| H7.3 | Aynı kartta kuyruk · Bariyerli ürün yeşil, bariyersiz sabotaj kırmızı | fiziksel · smp_queue_arm | açık · fiziksel kayıt bekleniyor | — | - |
| H8.1 | Tohumdan kurulum · Temiz kopyada ilk program ve dil sunucusu | kurulum | açık | — | - |
| H8.2 | Önyükleme kılavuzu · QEMU üzerinde ARM64, USB ve PXE adımları | kurulum_qemu | açık | — | - |
| H8.3 | G6 kurulum kılavuzu · Fiziksel PXE ve USB adımları güncel | fiziksel · PXE+USB | açık · kayıt bekleniyor · commit, tarih, koşu kimliği, sonuç, SHA-256 · Donanım sorumlusu kılavuzla PXE ve USB açılışlarını imaj commit’i ve günlük satırıyla kaydetmeli. | — | - |
| H8.4 | Dil kitabı · Örnek çıktıları ve retler doğrulanır | kitap | açık | — | - |
| H8.5 | Kullanıcı kılavuzu · Komut ve çıktılar eşleşir | kilavuz | açık | — | - |
| H8.6 | Belge bağlantıları · Yerel yollar, çapalar ve komutlar geçerli | belge_baglari | açık | — | - |
| H8.7 | Belge ve ölçüm eşliği · Kaçış kollarının tümü sınanır | belge_kapisi | açık | — | - |
| H8.8 | Sürüm notları · 1.0 özellikleri ve sınırları kapılara bağlı | kabul155 | açık | — | - |

<!-- kabul155 bitiş -->
<!-- kabul155 bitiş -->

### Üç satır neyi ölçmüyor?

"Karşılandı" yalnız bağlı kapının ölçtüğü kadardır.

- **H4.1.** `calistir_e4k_bellek` büyümeyi üç programda ölçer: yerel
  dizi (`yerel_buyume`), çağrı sonucu (`cagri_sonucu`) ve `main`
  döngüsü (`dongu_sonucu`). "Her program sınırlı kalır" demez. Büyümeye
  devam ettiği bilinen biçimler LOOP.md'de G560, G590, G620, G621 ve G622.
- **H5.6.** Açılıştaki "tum bolumler salt okunur" satırı bir iletidir,
  sayaç değildir. Sayaçları kabukta `dayanim disk` yazar
  (`YAZMA ic usb <iç> <usb>`), [fiziksel kabul](../tools/g6/kabul.py)
  bunları okur. 01.01.2027 uzun koşusunda bu komut koşulmadı, o koşu H5.6
  için kanıt değildir. Sayaç çekirdek sürücüsünün yazma isteklerini sayar.
  Aygıt yazılımının (UEFI) çekirdekten önceki yazmaları ölçülemez.
- **H8.8.** `calistir_kabul155` her satırda takımda koşan bir kapının adı
  bulunduğunu, G159, G186 ve G245 kayıtlarının durduğunu denetler.
  Kapının o cümleyi gerçekten sınadığını okumaz, kapının rengine bakmaz.
  Notların başlığı hâlâ "Taslak"tır, bu satır onu da ölçmez.

## Kaba boyut (TAHMİN, ölçüm değil)

H1 en büyük kalem (Claude hattı, birkaç hafta). Codex hattı: H5 ≈ 3–4 dalga, H6 ≈ 3–5
dalga, H7 ≈ 1–2 dalga (+ fiziksel kurulum), H8 ≈ 1 dalga; ara bakım/kararlılık dalgaları.
Toplam Codex dalgası kabaca 10–15. Ölçütler onaylanınca her biri dalgalara bölünüp
yeniden tahmin edilir.

## Sahibinin kararını bekleyen sorular

1. ~~H1: C kaynağı~~ KARAR (23.12): geçişten sonra depodan çıkar, son hâli `c-kahin-son` etiketinde kalır.
2. ~~H1: tohum biçimi~~ KARAR (23.12): LLVM IR, üçlü başına, depoda (`tohum/`).
3. H6: 1.0 uygulama seti listesi.
4. H7: ARM64 gerçek kart 1.0'a dahil mi, hangi kart?
5. Lean DRF V2 (H9) 1.0'a dahil mi?
6. H5: "KEMGU'ya ayrılmış bölüm" hangi diskte? Bugünkü kural KEMGU kodunun G6 iç diskine ve
   kullanıcının USB belleğine yazmasını yasaklar; bu madde ancak sahibi bir disk/bölüm
   ayırdığında açılır. O güne kadar H5'in yazılabilir alanı yalnız RAM diskidir.
7. ~~Anahtar sözcük sayısı (H2.2)~~ Karar 29.12.2026'da kapandı.
   Kullanıcı 46 sözcüğü onayladı. Tarihî sayım açıklamalı beş satırı
   kaçırmıştı. Eski ve güncel listelerin ikisi de 46 sözcük içeriyor.
   [Sayımın yeniden üretimi](../docs/drivers/codex156_bulgular.md).
