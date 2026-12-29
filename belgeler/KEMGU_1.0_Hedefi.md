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

**Teşhis (ölçüldü 20.12, kabuk çekirdeği 29 950 satır, `--llvm`):**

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

**Bugün (23.12, D-1018):** C derleyicisi depodan çıktı, son hâli `c-kahin-son` etiketinde. `make` tohumdan başlar. C'nin
çıktıları donduruldu: tanı, IR yapısı, çalışma sonucu, sözcük/AST dökümü, komut satırı, dil sunucusu ve 17.982 bozuk
programın hükmü. (e)'deki fark kapılarının yerini bu tablolar aldı. (f) son ölçüm: kabuk derlemesi C'nin 0,63 katı süre
(`--check` 0,81), bellek 1,04 / 0,74 katı. Açık: bozma taramasındaki 42 sessiz kabul (G79).

### H2 — Dil 1.0 olarak donar

**Kabul kapısı:** `belgeler/` altında tek bir "KEMGU Dil Tanımı 1.0" (sözdizimi EBNF, 41
anahtar kelime, yerleşikler, tip kuralları, bellek modeli, panik politikası); her kural için
korpusta pozitif + negatif örnek ve kapı (`check_korpus`, `parse_korpus`); 1.0 sonrası
uyumluluk sözü (1.0 kaynakları 1.x'te derlenir). Açık dil kararları kapanmış ya da açıkça
1.0 dışına yazılmış (örn. D8e dinamik çağrı → 1.0 dışı).

**Bugün (28.12)** [Dil tanımı](dil/KEMGU_Dil_Tanimi_1.0.md) ve [uyumluluk kapsamı](surum/1.0.md) taslak olarak mevcut. `make calistir_dil_tanimi` 40 kuralı 106 doğrulamayla sınar. Anahtar sözcük dizininde 46 kayıt var. Ölçütteki 41 ile bu fark ve açık kararlar sürüm öncesinde gözden geçirilmeli.

### H3 — İlan edilen her güvenlik garantisi kanıtlı

**Kabul kapısı:** garanti envanteri (bellek güvenliği, null yok, exception yok, lineer
tipler, DRF, sabit süre, bölge kaçışı, sınır denetimi, MMIO/yetki) ve her garanti için:
düşmanca korpus + kural başına sabotaj + pozitif şekil (CLAUDE.md "Değişmez avı").
**Açık "SESSİZ YANLIŞ" bulgusu sıfır.** H1 sonrasında tek derleyiciyle yeniden koşulur.

### H4 — Bellek ilkesi tamamlanır (E4k / D-780)

**Kabul kapısı:** E4k-A tahliyesi iki derleyicide (H1 sonrası tek derleyicide) ve çekirdekte
açık; CLAUDE.md "Hız" ilkesi D-780 metnine güncellenir; G6'da 24 saat koşan bir hizmette
çekirdek ve kullanıcı yığını sınırlı kalır (ölçüm kapısı, eğilim sıfır).

**Bugün (25.12):** tahliye konakta varsayılan, iki çekirdekte açık. Kalan tek ölçüt G6’da 24 saatlik koşu.

### H5 — KEMGU-OS gerçek x86 donanımında (G6) günlük kullanılabilir

**Kabul kapısı (G6 kapısı `~/g6_kapi.sh` genişler):**
- açılış: PXE ve USB; kabuk ve masaüstü hazır satırları;
- **kendi yazılabilir alanı:** ağdan RAM diski (dalga 73) ve KEMGU'ya ayrılmış bir bölüm;
  Linux NVMe'sine ve kullanıcının USB belleğine yazma YOK (kâhinle);
- ağ (I219): DHCP, TCP, SSH sunucusu, Gizli Hat G6 ↔ Spark;
- USB klavye (Türkçe) + fare;
- **24 saat dayanıklılık:** ağ hizmeti + periyodik iş yükü, çökme yok, bellek sınırlı;
- her main birleşmesinde G6 kapısı otomatik koşar (bugün var: KABUK_HAZIR).

**Bugün (28.12)** G6 kabuk işareti açılışı gösterir. `make calistir_pxe107` QEMU’da salt okunur kökten hizmeti, geçici RAM dosyasını ve disk yazma sayaçlarını denetler. G6 üzerinde ayrılmış bölüm, fiziksel giriş, ağ hizmetleri ve 24 saatlik yükün birlikte kabulü açık.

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

**Bugün (28.12)** `make calistir_masa_eslik117` iki mimarinin QEMU masaüstünü karşılaştırır. `make calistir_masa_kabul120` imzalı PXE açılışında altı uygulamayı, 21 çizim adımını ve yazma sayaçlarını sınar. [On dakikalık QEMU provasında](../docs/drivers/codex120_ilerleme.md) 54 tur tamamlandı. G6 ekranı, fiziksel giriş ve sekiz saatlik kabul açık.

### H7 — ARM64 gerçek donanımda en az bir kart

**Kabul kapısı:** bir fiziksel ARM64 kartta (Pi 4 / Tinker Board / Spark üzerinde
boot) KEMGU-OS kabuğa açılır; `smp_queue_arm` + bariyer sabotajı (E1d/E1e, D-490):
sabotajda KIRMIZI, bariyerle YEŞİL.

**Bugün (28.12)** `make calistir_pi_kuyruk` ile QEMU’da ürün ve 24 DC/DSB çifti kaldırılan imaj 32 turu kayıpsız tamamladı. Sabotaj sanal makinede kırmızı vermedi. Fiziksel kartta kabuk açılışının, kuyruk sonucunun ve bariyer sabotajının birlikte kaydı bekleniyor.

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

| Ölçüt | Hat | Durum | Kapı | D |
|---|---|---|---|---|
| H0 Başarım (≤ C) | Claude | ölçütler karşılandı ve kapıda sert: kabuk süresi `--llvm` 0,62×C, `--check` 0,79×C; bellek 1,06×C / 1,09×C (29.12; C’nin son ölçümüne göre, sınır 1,25); ölçek 3,8 | derleme_olcum | D-982, D-983, D-986, D-987, D-1009 |
| H1 Tek derleyici | Claude | C derleyicisi kaldırıldı (`c-kahin-son`), kurulum depodaki tohumdan; C çıktıları altın tablolarda donuk; 42 sessiz kabul (G79) kapandı | altin_sonuc, altin_cikti, c_mirasi, bozma_taramasi, codegen_bootstrap, rt/cli/lsp kâhinleri | D-991, D-995, D-998…D-1018 |
| H2 Dil 1.0 | Claude | 40 kural ve 106 doğrulama. Anahtar sözcük sayısı gözden geçirilecek | calistir_dil_tanimi | D-1032…D-1044 |
| H3 Garantiler | Claude | 346 programın (185 ihlal, 147 modül sınırı, 14 geçerli) 345’i beklendiği gibi, 1’i açık ve dil tanımında yazılı (LOOP G109); görevler arası paylaşım değerle izleniyor; ihlaller 11 bağlamda ve ikişerli birleşimlerinde (23.837 program) reddini koruyor | garanti, uretken | D-1023…D-1044 |
| H4 Bellek ilkesi | Claude | tahliye konakta varsayılan açık, x86_64 ve ARM64 çekirdeğinde açık; uzun kabuk oturumunda yığın büyümesi 0; bellek bitince panik. Kalan: G6’da 24 saatlik koşu | bm_x86_kabuk_tahliye, arm_kabuk_tahliye, bellek_bitti, derleme_olcum | D-780, D-1047, D-1070, D-1071 |
| H5 G6 günlük kullanım | Codex | Sanal PXE hizmeti ve yazma denetimi var. G6 günlük kabulü açık | calistir_pxe107 | — |
| H6 Masaüstü (G6) | Codex | QEMU’da altı uygulama ve 21 çizim. G6 ölçümü açık | calistir_masa_eslik117, calistir_masa_kabul120 | — |
| H7 ARM64 gerçek kart | Codex + fiziksel | Pi deneyi sanal. Fiziksel kart sonucu yok | calistir_pi_kuyruk | — |
| H8 Belgeler | ikisi | Kurulum, kitap ve örnek oturumlar kapıda. Sürüm notları taslak | calistir_kurulum, calistir_kurulum_qemu, calistir_kitap, calistir_kilavuz, calistir_belge154 | — |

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
