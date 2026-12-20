# KEMGU 1.0 Hedefi

> **DURUM: TASLAK — sahibinin onayını bekliyor (20.12.2026).** Onaylanınca bu belge
> dalga seçiminin TEK ölçütü olur. Ölçüt ekleme/çıkarma yalnız sahibinin kararıyla yapılır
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
4. Bölüşüm: derleyici, dil ve stdlib işi (H1–H4) Claude'undur (Codex `src/`, `selfhost/`,
   `stdlib/`'e dokunmaz). İşletim sistemi, sürücü, masaüstü ve donanım işi (H5–H7) Codex
   dalgalarınındır. İki hat paralel yürür.

## Ölçütler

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

**Bugün (ölçüldü 20.12):** self-host derleyici kendini derliyor (sabit nokta var) ve
bare-metal çekirdekleri iki derleyici aynı yapıyla üretiyor. Ama:
- üretim zinciri C'ye bağlı: `build/codegen.ll` = `build/kemgu --llvm selfhost/codegen.kem`
  (Makefile:704); Makefile ve `tests/drivers/mk/` içinde `build/kemgu`'ya ~300 başvuru;
- self'in CLI'sı yalnız `--token/--parse/--check/--llvm/--mimari`; LSP, ayrı derleme
  (`--arayuz`/`--birim`), `--tahliye` ve WCET yalnız C'de;
- başarım: kabuk (29 932 satır) C 1,47 sn / 106 MB, self 4,72 sn / 250 MB (3,2× / 2,3×);
- açık bulgular: C70-003 (lambda + dizi bölge paritesi), G52 (self bellek), G49c, G61, G62.

**Boyut:** en büyük ölçüt. Kaba sıra: G52 bellek → eksik modlar (LSP, ayrı derleme,
tahliye, WCET) → altın dosyalar → tohum + sabit nokta kapısı → Makefile geçişi → C emekli.

### H2 — Dil 1.0 olarak donar

**Kabul kapısı:** `belgeler/` altında tek bir "KEMGU Dil Tanımı 1.0" (sözdizimi EBNF, 41
anahtar kelime, yerleşikler, tip kuralları, bellek modeli, panik politikası); her kural için
korpusta pozitif + negatif örnek ve kapı (`check_korpus`, `parse_korpus`); 1.0 sonrası
uyumluluk sözü (1.0 kaynakları 1.x'te derlenir). Açık dil kararları kapanmış ya da açıkça
1.0 dışına yazılmış (örn. D8e dinamik çağrı → 1.0 dışı).

**Bugün:** spesifikasyonlar parça parça (Lexer, Grammar EBNF, Bellek Modeli, Linear,
Sabitsüre, Realtime …); tek bir sürümlü tanım yok.

### H3 — İlan edilen her güvenlik garantisi kanıtlı

**Kabul kapısı:** garanti envanteri (bellek güvenliği, null yok, exception yok, lineer
tipler, DRF, sabit süre, bölge kaçışı, sınır denetimi, MMIO/yetki) ve her garanti için:
düşmanca korpus + kural başına sabotaj + pozitif şekil (CLAUDE.md "Değişmez avı").
**Açık "SESSİZ YANLIŞ" bulgusu sıfır.** H1 sonrasında tek derleyiciyle yeniden koşulur.

### H4 — Bellek ilkesi tamamlanır (E4k / D-780)

**Kabul kapısı:** E4k-A tahliyesi iki derleyicide (H1 sonrası tek derleyicide) ve çekirdekte
açık; CLAUDE.md "Hız" ilkesi D-780 metnine güncellenir; G6'da 24 saat koşan bir hizmette
çekirdek ve kullanıcı yığını sınırlı kalır (ölçüm kapısı, eğilim sıfır).

**Bugün:** A1 ve A2a tamam, A1b-3 (generic) ertelendi, kalan adımlar açık.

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

**Bugün:** masaüstü QEMU'da var (kılavuz: pencereli masaüstü, dosya yöneticisi, terminal,
ayarlar, kilit, arama, oturum, çöp kutusu; ARM64 RAMFB). G6 kapısı yalnız metin kabuğunu
ölçüyor; masaüstü gerçek donanımda kapıyla hiç sınanmadı.

### H7 — ARM64 gerçek donanımda en az bir kart

**Kabul kapısı:** bir fiziksel ARM64 kartta (Pi 4 / Tinker Board / Spark üzerinde
boot) KEMGU-OS kabuğa açılır; `smp_queue_arm` + bariyer sabotajı (E1d/E1e, D-490):
sabotajda KIRMIZI, bariyerle YEŞİL.

**Bugün:** Pi portu (dalga 67) QEMU'da; fiziksel kurulum (seri kablo) bekliyor.

### H8 — Belgeler ve kurulum

**Kabul kapısı:** kurulum kılavuzu (tohumdan derleme, G6'ya PXE/USB), dil kitabı (H2'nin
öğretici eşi), KEMGU-OS kullanıcı kılavuzu güncel; belge kapıları yeşil; sürüm notları 1.0.

## 1.0 sonrası (kapsam dışı)

Android hedefi; Linguist kabulü (kullanım eşiğine bağlı); Lean DRF V2 (F1a–F1f) —
*sahibi isterse H9 olarak eklenebilir*; G6'nın ihtiyaç duymadığı yeni sürücü ve
protokoller; yeni kripto ilkelleri; ses (sahibinin kararına kadar ertelendi);
D8e dinamik çağrı.

## Durum tablosu

| Ölçüt | Hat | Durum | Kapı | D |
|---|---|---|---|---|
| H1 Tek derleyici | Claude | açık | — | — |
| H2 Dil 1.0 | Claude | açık | — | — |
| H3 Garantiler | Claude | büyük ölçüde | kısmi | — |
| H4 Bellek ilkesi | Claude | yarıda | kısmi | — |
| H5 G6 günlük kullanım | Codex | yarıda (dalga 73) | KABUK_HAZIR | — |
| H6 Masaüstü (G6) | Codex | QEMU'da var | — | — |
| H7 ARM64 gerçek kart | Codex + fiziksel | açık | — | — |
| H8 Belgeler | ikisi | kısmi | belge kapıları | — |

## Kaba boyut (TAHMİN, ölçüm değil)

H1 en büyük kalem (Claude hattı, birkaç hafta). Codex hattı: H5 ≈ 3–4 dalga, H6 ≈ 3–5
dalga, H7 ≈ 1–2 dalga (+ fiziksel kurulum), H8 ≈ 1 dalga; ara bakım/kararlılık dalgaları.
Toplam Codex dalgası kabaca 10–15. Ölçütler onaylanınca her biri dalgalara bölünüp
yeniden tahmin edilir.

## Sahibinin kararını bekleyen sorular

1. H1: C kaynağı 1.0'da silinsin mi, arşiv etiketinde mi kalsın? (Öneri: etiket + altın dosyalar.)
2. H1: tohum biçimi — LLVM IR (öneri; okunur, üçlü başına) mı, ikili mi?
3. H6: 1.0 uygulama seti listesi.
4. H7: ARM64 gerçek kart 1.0'a dahil mi, hangi kart?
5. Lean DRF V2 (H9) 1.0'a dahil mi?
