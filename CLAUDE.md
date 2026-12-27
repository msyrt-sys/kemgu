# KEMGU — Proje Bağlamı (Claude Code İçin)

Bu dosya, KEMGU projesinde çalışan Claude Code instanslarına bağlam sağlar.
Her oturumda otomatik okunur. Güncel tutulmalıdır.

---

## Proje Nedir?

KEMGU, **Türkçe syntax'lı bir sistem programlama dili** ve bu dille yazılacak bir **işletim sistemidir**.

Ana hedefler:
- **Güvenlik:** Buffer overflow, null pointer, use-after-free dil tasarımı seviyesinde imkansız
- **Çökmezlik:** Exception yok (`sonuç<T,H>`), null yok (`seçimlik<T>`)
- **Hız:** bölge tabanlı bellek modeli; arka plan GC'si ve öngörülemeyen duraklama yok. Ömür boyu
  döngülerde (`iken doğru`), derleyicinin seçtiği güvenli noktada, tipten üretilmiş bölge tahliyesi var
  (duraklama canlı durumla orantılı, boşta sıfır). Konakta varsayılan açık, `--tahliye-yok` kapatır; çıplak
  hedefte `--tahliye` ister (D-780, D-1047). Ayrıntı: `belgeler/KEMGU_E4k_Uzun_Omur_Tasarimi.md` §7–§9.
- **Taşınabilirlik:** x86_64 ve ARM64 (DGX Spark, Android) hedefleri

---

## Derleme ve Test

```bash
make                                              # derleme (Windows: mingw32-make)
make -j10 --output-sync=target test_tumu          # tam takım, paralel (~25 dk Spark'ta)
make -k -j10 --output-sync=target test_tumu_olcum # ölçümlü: kapı süreleri + en yavaşlar + build/ boyutu
make calistir_<ad>                                # tek kapı (ör. calistir_altin_sonuc, calistir_birim)
```
- Derleyici KEMGU ile yazılıdır (`selfhost/codegen.kem`). `make`: tohum → `build/kurucu` → `build/codegen` (= `build/kemgu`,
  aynı ikili). C derleyicisi (`src/`) D-1018'de kaldırıldı; son hâli `c-kahin-son` etiketinde.
- Test ikilileri ASan ile derlenir ve `setarch -R` ile koşar (D-476/D-478/D-484); Linux'ta LeakSanitizer da açık
  (Windows ASan runtime'ında yok — D-483). Hata varsa stderr'de `ERROR: AddressSanitizer:`.
- Tam takımdan önce `ls -d build/*.?????? build/kemgu-py.*` artıklarını sil (disk denetimi onları sayar).
- **Test sayılarını belgeye gömme** (D-492): gömülü sayı ertesi gün bayattır; kapının kendisini koştur.

**C derlemesi (runtime + runtime testleri):** `gcc -Wall -Wextra -Wpedantic -std=c11` + `clang` (ASan testleri, `CC_ASAN`)
**Hedef platformlar:** ARM64 Linux — **DGX Spark (birincil geliştirme, 2026-09-27'den itibaren)** · x86_64 Linux + Windows x86_64 (CI) · bare-metal AArch64/x86_64 (KEMGU-OS, QEMU) · Android NDK (gelecek)

---

## Dosya Yapısı

```
tohum/      KEMGU derleyicisinin başlangıç IR'ı (üçlü başına, karması sabit). `make` BURADAN başlar (D-1015); yenileme
            nadirdir: tools/tohum/yenile.sh
selfhost/   derleyici. TEK KAYNAK: codegen.kem (parser+checker+codegen+LSP; D-734). konak.kem make ile üretilir (.gitignore).
            lexer.kem/parser.kem yalnız lexer_diff/parser_diff için duran bağımsız kopyalar.
runtime/    kdl_runtime*.c (konak) + bare-metal .kem çekirdek runtime'ı (kem_heap, kem_tahliye, mimari/…)
stdlib/ kütüphane/   KEMGU standart kütüphanesi
drivers/    KEMGU-OS sürücüleri (usb, fs, ag, acpi, nvme, ahci, virtio, …) — Codex dalgalarının alanı
boot/ linker/        UEFI stub, bağlayıcı betikleri
test/       test_*.c birim testleri + korpuslar: cg_korpus (codegen), check_korpus (checker), parse_korpus,
            lex_korpus, moduller (çok dosyalı), snapshots, ornekler, stdlib, … ; *_harness.sh kapı betikleri;
            olcum/ (kapı kaydı, bütçe, eşikler); DONUK beklenenler: altin/ (tanı, IR yapısı, çıkış, sözcük/AST, bozma),
            c_mirasi/, cli_korpus/, lsp_korpus/, rt_korpus/ (çoğu C derleyicisi varken onunla karşılaştırılarak donduruldu)
tests/      qemu/ (Python kâhinleri), drivers/ (sürücü testleri)
tools/kapi/ kapı altyapısı (kayıt denetimi, yüzey/kapı haritası, seçici)
proofs/     Lean ispatları (drf-v2-lean; `calistir_lean_tam`)
belgeler/   spesifikasyonlar (Lexer, Grammar EBNF, Bellek Modeli, Linear/Sabitsüre/Realtime spec'leri, …)
otomasyon/chatgpt/   Codex dalga görevleri (CODEX_GOREV_N.md) + ilerleme/bulgu dosyaları
LOOP.md     iş listesi (Sırada) + günlük · DECISIONS_LOG.md karar kaydı (D-NNN, en yenisi üstte)
```

---

## Kodlama Kuralları

### Genel
- **Dil:** C11 standardı, platforma özel uzantı YASAK
- **Kodlama:** Zorunlu UTF-8 (kaynak dosyalar ve KEMGU kaynak kodu)
- **Derleyici uyarıları:** `-Wall -Wextra -Wpedantic` — sıfır uyarı hedefi
- **Sabit boyutlu tipler:** `int64_t`, `uint32_t` vb. kullan, çıplak `int`/`long` YASAK (boyut belirsizliği)
  - İstisna: döngü sayaçları, boolean dönüşler, dizi indeksleri için `int` kabul edilir

### İsimlendirme (Türkçe)
- Fonksiyonlar: `snake_case` Türkçe → `arena_ayir`, `dugum_olustur`, `token_oku`
- Yapılar/Enum: `PascalCase` Türkçe → `DugumTipi`, `ArenaBlok`, `Operator`
- Sabitler/Enum değerleri: `BÜYÜK_HARF` → `DUGUM_IKILI`, `OP_ARTI`, `TIP_TAM32`
- Makrolar: `BÜYÜK_HARF` → `ARENA_VARSAYILAN_BLOK_BOYUTU`
- Dosya isimleri: küçük harf ASCII → `arena.c`, `ast_yazdir.c` (dosya sistemleri Türkçe karakter sorunlu olabilir)

### Türkçe UTF-8 Dikkat Noktası (KRİTİK)
C'de Türkçe karakter içeren string literalleri yazarken, UTF-8 hex escape'den sonra
hex rakam (a-f, A-F, 0-9) geliyorsa string concatenation ile ayır:

```c
// YANLIŞ — "değer" yazmak istiyoruz ama \xc4\x9f'den sonra "er" geliyor
//          ve 'e' hex rakam olduğu için \x9fe olarak okunur
"de\xc4\x9fer"

// DOĞRU — string concatenation ile ayır
"de\xc4\x9f" "er"
```

**Sebep (C11 §6.4.4.4):** `\x` ardışık olarak en uzun hex rakam dizisini yutar. Yani
`"de\xc4\x9fer"` içinde `\x9fe` 3 hex rakam olarak okunur (0x9fe = 2558,
`unsigned char` aralığı dışı) → derleme hatası/uyarısı.

**Hex rakam = 0-9 + a-f + A-F** — sadece harf değil, rakamlar da dahil. Yani
`"hata\xc5\x9f0"` de aynı şekilde bozulur (`\x9f0` = 0x9f0).

Tüm Türkçe karakterlerin ikinci UTF-8 byte'ı zaten hex aralığında (\x87–\xbc), bu
yüzden sonrasında 0-9, a-f veya A-F geliyorsa **her zaman** concatenation gerekir:

| Karakter | UTF-8 | İkinci byte |
|----------|-------|-------------|
| ç / Ç | `\xc3\xa7` / `\xc3\x87` | a7 / 87 |
| ğ / Ğ | `\xc4\x9f` / `\xc4\x9e` | 9f / 9e |
| ı / İ | `\xc4\xb1` / `\xc4\xb0` | b1 / b0 |
| ö / Ö | `\xc3\xb6` / `\xc3\x96` | b6 / 96 |
| ş / Ş | `\xc5\x9f` / `\xc5\x9e` | 9f / 9e |
| ü / Ü | `\xc3\xbc` / `\xc3\x9c` | bc / 9c |

Güvenli devam karakterleri: `g-z` (a-f hariç), `G-Z` (A-F hariç), boşluk, noktalama,
diğer Türkçe karakter (yeni `\x` escape ile başladığı için zincirleme kırılır).

**Pratik:** `-Wall` aktifken `\x` overflow için uyarı çıkar — sıfır uyarı hedefi her
Türkçe içerikli literali otomatik denetler.

### Test Yazım Kuralları
- Derleyici davranışı: `test/cg_korpus` (çalışma), `test/check_korpus` (tanı), `test/moduller` (çok dosya) örneği ekle, sonra
  altın tabloları yenile: `tools/altin/sonuc.py --yenile` → farkı OKU → `--yenile --onay`; `tools/altin/cikti.py --yenile`.
  Beklenen değeri derleyici ÜRETİR: yeni satırı elle doğrulamadan onaylama (karşılaştıracak ikinci derleyici yok).
- C testleri (`test/test_*.c`) yalnız runtime içindir: `TEST("açıklama", { ... })`, `ASSERT(koşul)`, son satır `=== X/Y test geçti ===`.
- UTF-8 Türkçe string testleri her modülde olmalı

---

## Dil Temelleri (KEMGU Syntax Özeti)

```
Dosya uzantısı:     .kem
Kodlama:            Zorunlu UTF-8
İfade sonlandırıcı: ;
Yorum:              // satır, /* blok */ (iç içe destekli)
Sayı ayracı:        1_000_000
Raw string:         r#"..."#
```

### Anahtar kelimeler (46; tek kaynak `anahtar_tip`, `selfhost/codegen.kem`)
```
eğer, değilse, için, iken, eşleş, ver, işlev, yapı, özellik, modül,
değişken, sabit, doğru, yanlış, boş, ve, veya, değil, kullan, dışa,
tamam, hata, bölge, uygula, kendin, seçimlik, sonuç, değer, hiç,
güvensiz, tekkez, imha, görev, kanal
```
(`tekkez`, `imha` — Linear Types Spec V1; `kullan` ifade context'inde
linear consume olarak ikinci anlama sahip — `kullan(t)`. `görev`, `kanal`
— Concurrency / DRF V1 tip kurucuları; `görev_başlat`, `görev_birleştir`,
`kanal_gönder`, `kanal_al`, `dondur` built-in çağrılar.)

Diğer spec'lerle birlikte: `olarak`, `sabitsüre`, `gerçekzamanlı`, `yetki`, `delege`, `geri_al`, `vektör`, `genel`,
`küresel`, `satıriçi_asm`, `çeşit`, `çıplak`.

**Yerleşik adlar (D-787):** sembol tablosu yerleşikleri (`metin_uzunluk`, `kilit_al`,
`dosya_oku`…) kullanıcı işleviyle **gölgelenebilir**; çağrı kullanıcıya gider (C009).
**Dil içi (ada özel) 41 yerleşik AYRILMIŞTIR** (`dizi_*`, `kanal_*`, `görev_*`, `bir`, `sıfır`,
`dondur`, `tekkez_olustur`, `sabitsüre_olustur`, `ifşa`, `mmio_*`, `vektor_*`, `bölge_al`,
`soket_baglan`, `yetki_olustur`): bu adla işlev tanımı **T024**. Liste:
`selfhost/codegen.kem` `ayrilmis_yerlesik_mi`. `alan`/`gönderen` (D-303) bilerek gölgelenebilir.
Ayrılmış adın çağrısı, kapsamda aynı adlı YEREL bağlama varken de T024 (D-788); çağrılmayan
bağlama serbest (`değişken bir: tam32` geçerli).

**⚠ İşlev tipi uyumluluğu (E4v TAMAM, D-790→D-793):** self'in tip dizgileri işlev tipini temsil
ETMEZ (`tip_str` → "?"), bu yüzden `metin_esit(vt, "?")` ile korunan uyumluluk denetimleri işlev
tipli değeri atlar. Ortak kural `islev_tur_uyumsuz` (D-790, `selfhost/codegen.kem`): iki taraf
işlev → yapısal; işlev beklenir/değer bilinen işlev-dışı; tersi. Generic ve değer tarafında
bilinmeyen ad joker; değerin alt ağacında tanı + eksik imza → HATA. Kullanan
noktalar: bildirim/`sabit` (D-790) · işlev ve metot argümanı (D-791) · `ver` (D-792; dönüş
dizgisi "?" iken tip DÜĞÜMÜ `aktif_donus_tn` kullanılır, kapanış blok gövdesinde -1) · atama
(yerel/alan/göze; hedef tip DÜĞÜMÜ `hedef_tn`), yapı alanı ve dizi literali (D-793). Dizi
elemanının bağlam DÜĞÜMÜ `dizi_bek_tn` YALNIZ doğrudan çocuğa geçer (ebeveyn kurar, `kontrol_dugum`
girişte tüketir). `dizi_bek` dizgisi (ELEMAN tipi) alt ağaca geçer ama ÇAĞRI sınırında kesilir ve
argümanda parametre tipinden yeniden kurulur (E5a, D-859); yeni bir bağlam eklerken düğüm kenarını kullan. Bağlamsız dizide
referans ilk elemandır (`islev_tur_uyumsuz_se`). Annotasyonsuz bağlamanın tipi değerden kaydedilir
(yapı literali → yapı adı, LAMBDA/işlev adı → `yerel_lam`; E5b, D-860); generic yapı alanı `f: T` beklenen
tipten ikame edilir (E5c, D-861; iç içe generic bağlamda dar). Annotasyonsuz GENERIC yapı literali self'te
hâlâ tipsiz → orada self `--check` OK'u kanıt DEĞİLDİR.


**Tam tip dizgisi (D-1000/D-1002):** self'te `tip_str`/`ifade_tip` kullanıcı tipini ve gizliliği "?"e düşürür; kural yazarken
"?" görünce susmak yerine `tam_ifade(p, düğüm)` (`Kutu<tam32>`, `&Dis<metin>`, `sabitsüre<dtam8>`, bilinmeyen alt terim `?`) ve
`tam_farkli`/`tam_tip_uyumsuz`/`yuk_uyumsuz` kullan. Gizlilik ayrı kanaldır: `sabitsure_ifade_mi` + `gizli_ic_tip`. Düğüm tipleri
`tcag` (tip ortamı çağı) ile önbelleklenir: bağlama tipini/kapsamını değiştiren yeni kod `p.tcag`ı ARTIRMALIDIR.
Modülden gelen adın tip DÜĞÜMÜ, alıcı türü ve generic parametreleri `capraz_imza_tasi`nda taşınır (D-1025): yeni bir imza tablosu eklersen
orada da taşı, yoksa kural modül sınırında SESSİZCE kaybolur. Ömür (G006) tek akıştır: `om_*` (D-1024). Garanti × taşıyıcı ve modül biçimleri:
`make calistir_garanti`; tablodaki `ACIK` satırı kapanınca satırı güncelle.
Yeni kural sonrası `make calistir_bozma_taramasi` (sessiz kabul payı) ve `python3 tools/derleme/bozma_taramasi.py --tohum N`.

### Tip Sistemi
```
Basit:    tam8-64, dtam8-64, kesirli32-64, mantıksal, karakter, metin, boş
Bileşik:  yapı{}, Dizi<T>, seçimlik<T>, sonuç<T,H>, &T, &değişken T, *T
Null:     YOK — seçimlik<T> ile değer/hiç
Generic çağrı: çıkarsama VEYA açık argüman `f::<tam64>(x)` (turbofish, D-711;
          açık argüman çıkarsamayı EZER, `f<T>(x)` ifade konumunda karşılaştırmadır)
Exception: YOK — sonuç<T,H> ile tamam/hata
```

### Bellek Modeli
```
- Bölge tabanlı (region-based), arka plan GC'si yok; ömür boyu döngülerde bölge tahliyesi
  (D-780/D-1047 — yukarıdaki "Hız" maddesine bak)
- Compiler bölgeleri otomatik çıkarsar (programcı annotation yazmaz)
- & güvenli referans (her yerde), * ham pointer (sadece güvensiz blokta)
- Bileşik tipler otomatik referansla aktarılır
- Concurrency: bölge sahipliği modeli (her bölge tek thread'e ait)
```

### Self-host dizi temsili — KRİTİK güvenlik invaryantı
- Derleyici **heap-uniform**: diziler **her zaman** heap'te (`KdlDizi*`), stack `[N×T]` yolu YOK.
- Sınır denetimi (D-069, D-1137, D-1194): öğe okuma/yazma/ekleme **satır içi** yardımcılarla yapılır (`codegen.kem` `ici_yardimcilar`, `@kdl.*`). Her erişimin ÖNÜNDE
  `icmp uge i, boyut` vardır (`i < 0` ile `i >= boyut` birlikte); tutmazsa çalışma zamanı işlevi panik verir. Çıplak hedefte yalnız çalışma zamanı aynı birimdeyse açıktır,
  değilse `kdl_dizi_*` çağrılır (denetim orada). Yardımcılara `inbounds`, `nsw`, `assume` ya da `alwaysinline` EKLEME: ilk üçü denetimi iyileştiriciye sildirebilir,
  sonuncusu `-O0`da yığını taşırdı (Windows, 1 MB). Kapılar: `calistir_dizi_sinir_test`, kural sabotajı.
- **KURAL:** Self-host yoluna ileride stack dizi (`[N×T]`) EKLENİRSE, inline stack-OOB kontrolü **aynı commit'te** zorunludur. Kontrolsüz stack dizisi = bellek-güvenliği regresyonu.

---

## Parser Tasarımı

- Recursive descent (deyimler/tanımlar) + Pratt (ifadeler); hata kurtarma panik modunda (`;` ve `}`).
- Gramer ve öncelik tablosu: `belgeler/dil/gramer.md` (kapı derleyicinin `ikili_onc` tablosuyla karşılaştırır).

---

## Durum, Tarihçe ve Kalıcı Dersler

**Nerede ne var:**
- **Açık işler:** `LOOP.md` "Sırada" (G/E/D/F maddeleri). Kararlar ve uygulama ayrıntıları: `DECISIONS_LOG.md`
  (D-NNN, en yenisi üstte). Bu dosyadaki eski tarihçe (ADIM 1-23, D-291…D-592 anlatıları, "Sıradaki büyük
  seçenekler", "Aktif Görev") 2026-12-06'da DECISIONS_LOG.md'nin sonundaki **ARŞİV** bölümüne kelimesi kelimesine
  taşındı. Bir D-numarasının bağlamını oradan `grep` ile bul.
- **Tamamlanan büyük parçalar (özet):** lexer → parser → AST → tip kontrolü (bidirectional, generic
  monomorfizasyon, özellik/uygula, lineer tipler, DRF, sabitsüre, realtime/WCET, MMIO/yetki, modüller + T041
  gizlilik) → bölge/escape analizi → LLVM IR → native; LSP; self-host derleyici (FIXPOINT); KEMGU-OS (ARM64 + x86_64
  UEFI, gerçek x86 donanımda kabuğa açılıyor — D-879).

**Tip sistemi tasarım kararları (onaylı):** çıkarsama lokal + bidirectional · generic monomorfizasyon · nominal
eşitlik · sayı literali bağlam-bağımlı (varsayılan tam32) · null yok (`seçimlik<T>`) · exception yok (`sonuç<T,H>`).

### Kalıcı dersler (kurallar; ayrıntı DECISIONS_LOG'da)

**Kapılar ve kanıt** (kaldırılan C karşılaştırma kapılarının adları tarihîdir; yerlerini `altin_*`, `c_mirasi` ve kâhinler aldı)
- `rc=0` bir İDDİADIR: kapı sayısını ve "atla/atlandı" satırlarını ayrıca ölç (D-486). Var olan ama `test_tumu`'dan
  çağrılmayan kapı, olmayan kapıdan tehlikelidir (D-446); kapı kaydı `test/olcum/kapi_disarida.tsv` + kayıt denetimi.
- Atlama SERT HATA olmalı; sessiz atlama yasak (D-486/D-518). Atlama listesi bir kör nokta envanteridir (D-419).
- Yeşil kapı "kural doğru" demek değil: korpusta o şekil yoksa kapı sessizce yeşil kalır (D-350/D-356).
  Yeni kural = korpusa ayırt edici örnek + kural başına sabotaj + POZİTİF şekil (yoksa "her şeyi reddet" sabotajı
  geçer — D-425).
- Sabotajın sessizliği önce SABOTAJI (gerçekten uygulandı mı, `grep -c`), sonra KORPUSU şüpheli kılar, kuralı değil
  (D-402/D-356). "Hiçbir ölçüm ayırt etmiyor" önce korpusu şüpheli kılar; ancak koruduğu şekil de yoksa kod silinir
  (D-430/D-544).
- Ayırt edilemeyen kod doğrulanmamış yüzeydir (D-430). Ölçülebilir kazancı olmayan değişiklik yapılmaz; negatif
  sonuç da kayda geçer (D-515/D-538).
- Davranışsal kapılar (exit/stdout) güvenlik ve yapı özelliklerine KÖRDÜR (bariyer, bölge sınıfı, mangle, dönüş
  tipi) → yapısal kapılar (`ct_bariyer`, `yapi_diff`, `bolge_operand`, `baremetal_diff` — D-417/D-422/D-506).
  "Program doğru çalıştı + ASan temiz" bellek-yönetimi özelliğinde yetersiz kanıttır (D-488/D-497).
- Parite kapısı iki tarafı EŞİT bozan değişikliğe kördür (D-580); parite sabotajı TEK tarafı bozmalı (D-527).
- Muafiyet kabul edilebilirliği GENİŞLETMEZ; muafiyet gerekçesi de bir iddiadır, bayat muafiyet kör noktadır
  (D-421/D-406/D-534). Muafiyet açıklamasını dizginin İÇİNE yazma (D-456).
- Gömülü kaynaklar (`test/*.c` içindeki KEMGU dizgileri) `--include="*.kem"` taramasının dışında kalır (D-517).

**Derleyici çalışma kuralları**
- Denetleyicinin TEK kaynağı `selfhost/codegen.kem` (D-734). Aynı soruyu iki yerde ayrı yanıtlayan kod ayrışır (D-407).
- [D-1018] C kâhini yok. Yeni kural/codegen değişikliğinde kanıt: elle doğrulanmış beklenen değer + sabotaj + altın tablo farkı
  + `calistir_codegen_bootstrap` (sabit nokta). Tohum eski kalabilir; `codegen.kem` tohumun ANLAMADIĞI bir özelliği kullanacaksa
  önce özelliği ekleyen sürümle tohumu yenile.
- `--llvm` tip kapısı TAZE `Ayr` ister (D-424); bir tabloyu yeni yerden okumadan önce "bu yolda kim dolduruyor?"
  diye sor (`fn_node` yalnız `imza_topla`da — D-420).
- Taşıyıcı genişliği değişince TÜM fallback'leri denetle; LLVM `declare` imza uyuşmazlığını SESSİZCE kabul eder —
  "LLVM reddetsin" bir savunma değildir (D-295). Generic fallback `Dizi<T>`/değer konumunda sessiz yanlış cevap
  üretebilir (D-535/D-536); ayırt edici tip kullan (`tam64` + 2^33 — `tam32` bu sınıfı göstermez).
- **KEMGU dizgi literalinde kaçış YOK** (`\n`, `\"`, `\\` düz karakterdir — D-400/D-409/D-416). Kod üretirken
  `yb(10)`, `yb(34)`, bayt 92; ya da `metin_kes("\"", 1, 1)`.
- Self-host'ta bilinmeyen kullanıcı tipleri tip dizgisinde "?"e düşer (D-439) → bu sınıftaki tanılar self'te
  kaçabilir (açık örnek: LOOP G46). Self `--check` OK'u bu sınıfta kanıt değildir.
- Değişmez avı: dilin ilan ettiği her garantiyi düşmanca şekillerle sına; sonuçları derleme-zamanı red / çalışma
  zamanı panik / SESSİZ YANLIŞ (açık) diye ayır. Kural çoğu zaman vardır, eksik olan SORULMADIĞI yerdir (D-497→D-505).
- Panik politikası tutarlı: dizi sınırı, sıfıra bölme, kaydırma miktarı, vektör lane → çalışma zamanı panik
  (D-069/D-502/D-514/D-546). Aritmetik taşma SARAR (tanımlı, kararlı — D-591 kararı).

**Ortam ve artefaktlar**
- Bayat artefakt: sabotaj döngüsünden sonra ilgili `.o`'yu VE ikiliyi `rm -f` et (`cp` mtime'ı bozar — D-457);
  dal değiştirince `build/kemgu` + `build/kdl_runtime.o` sil. "Kapı kırmızı ama doğrudan ölçüm yeşil" önce artefakt
  şüphesidir (D-508).
- Geçici dosya yolları PID ile benzersiz olmalı; sabit `build/*_temp.*` yolu KULLANMA (D-297).
- Zaman aşımına uğrayan `make` ORPHAN olarak sürer; yenisini başlatmadan bittiğini doğrula. İki eş zamanlı kapı koşumu
  `build/`i paylaşır ve hem sahte kırmızı hem sahte yeşil üretir (D-414/D-587). Uzun koşum sürerken kaynağı değiştirme.
- `exit 127` ortamsal olabilir, `exit 139` ASLA artefakt değildir — bellek hatasıdır (D-414). Windows'ta `abort()` 127
  verir (D-565).
- Kısa worktree yolu: QMP unix soketi 108 baytlık `sun_path` sınırını aşar (uzun yolda ~90 QEMU kapısı düşer).
- POSIX varsayımları CI'da kırılır (`/tmp` bağlamaları, `/dev/fd`, sinyal-tabanlı çıkış kodu, RSS — D-560→D-566);
  Makefile tariflerinde ASCII-dışı karakter yalnız `echo`da (D-815/D-816).
- QEMU TCG zayıf bellek sıralamasını MODELLEMEZ; zayıf bellek kanıtı yalnız fiziksel ARM64'te (D-490,
  `belgeler/ARM64_Fiziksel_Donanim_Kontrol_Listesi.md`).

**Süreç**
- D-numarası MERGE anında, güncel `origin/main`'deki en yüksek D'ye bakılarak verilir.
- Aynı dosyaya (`selfhost/codegen.kem`) dokunan işler tek daldan, seri yürütülür.
- Yığılmış PR'larda auto-merge, PR'ı main'e değil TABAN DALINA birleştirir (2026-12-04) — birleşme sonrası `origin/main`'i doğrula.
- Codex dalgaları: derleyiciye (`selfhost/`, `tohum/`, `stdlib/`), `LOOP.md`'ye, `DECISIONS_LOG.md`'ye dokunmaz;
  auto-merge açmaz; taslak PR açar. Entegrasyon Claude'un işidir.

---

## Taşınabilirlik Notları

- `sizeof(void *)` ile hizalama (ARM64 uyumlu)
- Sabit boyutlu tipler zorunlu (`int64_t`, `uint32_t`)
- Locale bağımsız UTF-8 işleme (byte seviyesinde)
- FAM (Flexible Array Member) yerine manual offset (MSVC uyumu)
- Endianness varsayımı yok (gerekirse açık dönüşüm)

---

## İletişim Dili

Kod içi yorumlar, değişken isimleri, hata mesajları, test açıklamaları: **Türkçe**.
Commit mesajları: Türkçe veya İngilizce (geliştirici tercihi).
Belge dosyaları: Türkçe.

---

## Geliştirme Ortamı (DGX Spark — yerli ARM64 Linux)

**2026-09-27 (PR #110 merge'ünden sonra) geliştirme DGX Spark'a taşındı.** Önceki
ortam Windows + WSL idi (aşağıda "Windows (tarihî / CI)" bölümü).

**[2026-09-28] İLK YERLİ TAM KOŞUM YAPILDI — sonuçlar ölçüldü.**
Son durum: `make test_tumu` → **`rc=0`, 70 kapı, 0 kırmızı**, eksik araçtan
kaynaklanan atlama yok (`opt`, `/usr/bin/time`, `ld.lld`, qemu hepsi kurulu).

⚠ Bu yeşil, ilk koşumun sonucu DEĞİL. İlk koşum **9 kapıda kırmızıydı** ve
`rc=2` ile 70 kapının 7.'sinde durdu; tam tablo ancak `make -k` ile çıktı
(D-486'nın "rc bir İDDİADIR" kuralının canlı örneği). Dokuz kırmızı **iki**
kökte toplandı ve ikisi de onarıldı:

- **(A) Testler konak mimarisini kaynağa gömüyordu.** `test_tip_kontrol.c`,
  `test_wcet.c`, `test_llvm.c` ve `check_kapisi.sh` AS001 beklentisini sabit
  `x86_64`e dayandırıyordu; D-469 ile varsayılan hedef derleme platformundan
  geldiği için ARM64'te roller TERSİNE döndü. Etiket artık AS001'in okuduğu
  aynı tek kaynaktan türetiliyor (`llvm_hedef_mimari()` / `KEMGU_HEDEF_MIMARI`).
  `test_wcet.c` W33 ayrıca **yanlış sebeple yeşildi** (`h >= 1` iddiası AS001'i
  yutuyordu) — sıkılaştırıldı.
- **(B) Self-host'un hedefi SABİT `x86_64`/Windows üçlüsündeydi** — aşağıdaki
  "Hedef üçlüsü" bölümünün öngördüğü kalem. Onarıldı; ayrıntı orada.

Mimari etiketi taşıyan `.kem` dosyaları tanım gereği mimariye özgüdür (gerçek
makine komutu koşarlar), bu yüzden **ikizler** eklendi:
`test/snapshots/asm_round_trip_arm64.kem`, `test/cg_korpus/cg_satirici_asm_arm64.kem`.
Harness'lar konağa göre seçer; yabancı ikiz AÇIKÇA yazdırılarak atlanır
(muafiyet listesine hiçbir satır EKLENMEDİ).

### Kurulum
```bash
sudo apt-get update
sudo apt-get install -y clang gcc make lld llvm libclang-rt-dev \
    qemu-system-arm qemu-system-x86 util-linux time git python3
```
- `llvm` → `opt` (`llvm_test` IR doğrulaması, D-555), `llvm-nm`, `llvm-objdump`.
- `libclang-rt-dev` → ASan runtime; **clang sürümüyle eşleşen** paket gerekir
  (Ubuntu'da örn. `libclang-rt-18-dev`). Eksikse ASan ikilileri link'te düşer.
- `lld` → bare-metal/KEMGU-OS link (`ld.lld`; D-556).
- `util-linux` → `setarch -R` (ASan ikilileri ASLR kapalı koşar).
- `time` → `/usr/bin/time` (`calistir_perf_bellek`; yoksa kapı ATLANIR, D-566).
- `qemu-system-arm` → KEMGU-OS (`qemu-system-aarch64`); `qemu-system-x86` → x86
  bare-metal hedefleri.
- Opsiyonel: `elan` + `make calistir_lean_tam` (Lean ispatları; D-529/D-549).

### Derleme ve koşum
```bash
make
make test_tumu 2>&1 | tee tumu.log; echo "rc=${PIPESTATUS[0]}"
```
- İkililer **uzantısız** (`build/kemgu`, `build/codegen`); Makefile `EXE`'yi
  platformdan seçer ve harness'lara aktarır (D-469). PATH ayarı GEREKMEZ.
- `rc=0` bir İDDİADIR: kapı sayısını ve "atla/atlandı" satırlarını AYRICA ölç (D-486).
- Türkçe `.kem`/`.c` dosyasında `sed`/`awk`/`perl -i` KULLANMA → Edit aracı ya da
  python (`encoding='utf-8'`, `newline=''`). Dosyayı ASLA `latin-1` ile açıp Türkçe karakter
  yazma: `open(...,'w')` dosyayı ÖNCE keser, sonra kodlama hatası verir (D-633'te `kdl_runtime.c`
  2328 satır kaybetti, git'ten geri alındı). ⚠ D-633 bunu "dosya geçerli UTF-8 değil" diye
  kaydetmişti — YANLIŞ TEŞHİSTİ (D-870: dosyanın git'teki 102 sürümünün HEPSİ geçerli UTF-8).

### Hedef üçlüsü
Varsayılan hedef = derleyicinin kurulduğu makine: Makefile `uname`den `selfhost/konak.kem` üretir (`konak_mimari()` +
`konak_triple()`), `codegen.kem` onu `kullan` ile alır. `--mimari arm64` → `aarch64-unknown-none-elf`; `--mimari x86_64` →
`x86_64-pc-windows-gnu` (Linux'ta bile). Mimariye özgü beklenti kaynağa gömülmez; `.kem` ikizleri konağa göre seçilir.

### Gerçek ARM64 donanım doğrulaması — ⚠ HÂLÂ YAPILAMADI (2026-09-28 ölçüldü)
QEMU TCG önbelleği ve zayıf bellek sıralamasını MODELLEMEZ (D-490).
`belgeler/ARM64_Fiziksel_Donanim_Kontrol_Listesi.md` → önce `smp_queue_arm`,
sonra aynı testin bariyer sabotajı (gerçek donanımda KIRMIZI beklenir; yeşilse
test yeterince zorlamıyordur, bariyer gereksiz DEĞİLDİR).

⚠ Burada eskiden *"Spark bu depoda zayıf bellek davranışının ölçülebildiği ilk
ortamdır"* yazıyordu. **Bu, ölçülmemiş bir varsayımdı ve yanlış çıktı.** Adım 1
Spark'ta koşulamadı: bare-metal imaj QEMU `virt` makinesine çakılıdır — giriş
adresi `0x40000000` (`linker/bare-metal-aarch64.ld:33`), UART `0x09000000` ve
kaynaktaki yorumu aynen `/* QEMU virt UART0 */`
(`runtime/kdl_runtime_uart_pl011.c:39`). Ayrıca imaj `-ffreestanding -nostdlib`
olduğu için Linux'ta "doğrudan çalıştırılamaz"; **boot edilmesi** gerekir.

Yazılım önkoşulları aslında hazır (ölçüldü): yükleme tabanı ve UART tabanı zaten
`-D`/`--defsym` ile ezilebilir, Spark'ın konsolu 16550 sınıfı
(`console=ttyS0,921600`) ve deponun 16550 sürücüsü yeşil. **Kalan engel
fizikseldir:** Spark'ın UART taban adresi (DT/ACPI'den), seri çıktıyı okuyacak
ikinci bir makine, ve `kexec`in Linux'u düşürmesi (geri dönüş power-cycle).

**Linux kullanıcı alanında "aynı testi" koşma kısayolu REDDEDİLDİ** — gerekçesi
kontrol listesinin "Kapsam dışı" bölümünde: bariyerler MMU-off/MMU-on
cacheability uyuşmazlığı için vardır, Linux'ta o koşul hiç kurulamaz, sabotaj
yanlış-yeşil verirdi. D-490 kapatılmadı; "tek eksiği fiziksel kurulum" oldu.

### Windows (tarihî / CI)
CI (`.github/workflows/ci.yml`) Linux x86_64 **ve** Windows'ta tam takımı koşar —
Windows yolu hâlâ kapıdır, bozulmamalı.
- Shell Git Bash (MSYS); prod `gcc` MinGW-w64 UCRT64, ASan için `clang` Clang64
  (UCRT64 GCC `libasan` içermez); build `mingw32-make`; ikililer `.exe`.
- Yerel PATH: `export PATH=/c/msys64/clang64/bin:/c/msys64/ucrt64/bin:$PATH`.
- Dr. Memory Win11 26200'de DynamoRIO uyumsuzluğuyla çöker → ASan kullanılır.
- Windows'ta `abort()` çıkış kodu **127** (POSIX'te 134), RSS eşikleri farklı
  (D-565/D-566); POSIX varsayımı taşıyan kapılar orada kırılır.

---

## ⚠⚠ ÖLÇÜM ARACI KONTROL LİSTESİ (D-500 — en sık tekrarlayan hata sınıfı)

Bu depoda **kusurdan çok ölçüm aracı yanıldı.** Tek bir oturumda **sekiz** vaka
sayıldı ve biri **beş tur** kaybettirdi. Sonuç sürekli aynı: *olmayan bir kusuru
kovalamak* ya da *gerçek bir kusuru yeşil sanmak.*

**KURAL: Beklenmedik bir sonuç önce ARACI şüpheli kılar, kodu değil.**
Sessiz sabotaj, sıfır bulgu, "kanca ateşlenmiyor" — hepsinin ilk açıklaması
ölçümün kendisidir.

### Koşmadan önce
- [ ] **İkiliyi nasıl çağırıyorum?** Harness'ın çağrımını **oku**, taklit etme.
      *(D-499: harness `kemcheck.exe "$f"` — BAYRAKSIZ. Ben `--checkdump`
      geçtim, ikili bayrağı dosya adı sandı, boş çıktı verdi.)*
- [ ] **Yeni kuralı sınamadan önce ESKİ bir kural aynı yoldan çıkıyor mu?**
      *(T020 de sessizdi → sorun kancada değil çağrımdaydı.)*
- [ ] **Başarı kodu ne?** `cmd || fail++` yalnız 0'ı başarı sayar.
      *(D-489: bu testin başarı kodu 42 → 300/300 "başarısız" bastım.)*
- [ ] **`&&` zincirli sessiz kurulum YOK.** Her adımın rc'sini ayrı yazdır.
      *(D-499: ikili hiç oluşmamıştı, "OK" bayat binaridan geliyordu.)*
- [ ] **Boruya bağlarken `${PIPESTATUS[0]}`.** *(D-444: `make | tail` → exit
      kodu `tail`ın.)*

### Yamadan sonra
- [ ] **Yama gerçekten uygulandı mı?** `grep -c` ile SAY.
      *(D-490/D-402: `perl`/`sed` deseni sessizce tutmadı, kapı yeşil kaldı.)*
- [ ] **`sed`/`awk` Türkçe UTF-8 `.kem`/`.c` dosyasında KULLANMA** — Edit aracı.
      *(D-461: `awk`ta `&` "tüm eşleşme" demek → 17 satır bozuldu.
      D-490: `sed` `\n`'i gerçek satır sonuna çevirip C dizgisini kırdı.)*
- [ ] **Python sabotajında bayt kodu önbelleğini kapat** (`PYTHONDONTWRITEBYTECODE=1` + `__pycache__`'i sil).
      *(D-794: `.pyc` geçerliliği kaynak mtime SANİYESİ + boyutla denetlenir; aynı saniyede aynı boyutta iki
      sabotaj → ikincisi birincinin bayat bayt kodunu koştu ve YANLIŞ duruma yakalanmış göründü.)*
- [ ] **Sabotaj döngüsünden sonra `.o` VE ikiliyi `rm -f`.**
      *(D-457: `cp` mtime'ı bozar, make objeyi güncel sanır.)*

### Sonucu okurken
- [ ] **Çok satırlı tanı çıktısını `head -1` ile karşılaştırma.** *(D-420/D-425:
      "yanlış kod" sandığım şey "eksik satır"dı.)*
- [ ] **Filtre çıktı satırına mı, içeriğe mi uygulanıyor?** *(D-491:
      `grep -v "^\s*--"` dosya:satır önekine takıldı → yorum filtresi hiç
      çalışmadı.)*
- [ ] **Türkçe kaynakta düz `grep '"[a-z]+"'` hex-escape'li adları KAÇIRIR.**
      *(D-492: 41 anahtar kelimenin 25'ini buldum, eksik listesi yanlış çıktı.)*
- [ ] **`exit 127` ortamsaldır, `exit 139` DEĞİLDİR.** 139 → bellek hatası, aç.
- [ ] **WSL `/tmp` ÇAĞRILAR ARASINDA SİLİNİR.** Bir koşumun logunu `/tmp`e
      yazıp SONRAKİ çağrıda okumaya kalkma — dosya YOK olur ve denetim
      sessizce boş döner (D-508 sonrası: 12 atlama izi ölçülmeden kaldı,
      `grep` hiçbir şey bulmadı ve bir an *"atlama yok"* diye okunacaktı).
      Kalıcı ölçüm logunu iki tarafın da gördüğü bir yola yaz (`/mnt/c/...`).
- [ ] **İKİ AĞAÇLI KURULUMDA SABOTAJ GERİ ALMASI SENKRONLANMALI.** Windows
      worktree git'i tutuyor, WSL kopyası derleniyor. Bir sabotajı Windows'ta
      geri alıp WSL'e **kopyalamazsan** kapı kırmızı kalır ve bu **bayat ikili
      gibi görünür** — harness kaynaktan yeniden kurduğu için `rm -f` +
      yeniden kurmak "artefakt değilmiş" dedirtir ve seni yanlış köke
      yönlendirir. *(D-517: `checker_diff` 165/166 kaldı; ikiliyi zorla
      kurdum, hâlâ kırmızıydı — WSL'deki KAYNAK hâlâ S95 taşıyordu.)*
      **Sabotaj döngüsünden sonra kaynağı İKİ TARAFTA da `grep`le doğrula.**
- [ ] **`--include="*.kem"` GÖMÜLÜ KAYNAKLARI GÖRMEZ.** Etki alanı ölçerken
      `test/*.c` içindeki C DİZGİSİNE gömülü KEMGU kaynakları ayrı bir
      yüzeydir. *(D-517: `bellek_*` etki alanını "4 dosya, 3'ü zaten uyumlu"
      diye ölçtüm; `test_llvm.c`deki gömülü kaynak taramanın dışındaydı ve
      tam takım orada kırmızı verdi. D-427'nin **"ön koşul ölçümünün KAPSAMI
      da ayrıca doğrulanmalı"** dersinin ikinci tekrarı.)*
- [ ] **`rc=0` bir SONUÇ değil bir İDDİADIR.** Kapı sayısını ve atlama izlerini
      AYRICA ölç. *(D-486: sekiz kapı sessizce atlanıyordu, make yine 0 döndü.)*

## Bu Oturumun Çalışma Kuralları

- Her dosya yazıldıktan sonra `make` çalıştır, sıfır uyarı hedefi (`-Wall -Wextra -Wpedantic`)
- Test binary'leri için ASan derleme bayrakları: `-fsanitize=address,undefined -g -fno-omit-frame-pointer`
- Bellek alan modüller için her test çalıştırmasında ASan aktif olmalı; `ERROR: AddressSanitizer` çıkarsa adım onaylanmaz
- Her mantıksal birim bitince Türkçe küçük git commit
- Türkçe UTF-8 hex escape kuralı: ayrıntı için yukarıdaki **"Türkçe UTF-8 Dikkat Noktası"** bölümüne bak (kural: her Türkçe karakter escape'inden sonra 0-9 / a-f / A-F geliyorsa concatenation şart)
- **D-numara tahsisi (DECISIONS_LOG):** D-NNN'i **merge anında, güncel `origin/main`'deki en yüksek D'ye bakıp** ver — branch açarken DEĞİL. Paralel oturumlar eski main'den dallanıp aynı numarayı kapar (yaşandı: D-076→082→086→088→092 zinciri + D-094 G004/güvensiz çakışması). PR açarken main ilerlemişse numarayı güncelle.
- **Seri ilerleme (dizi/codegen güvenlik işi):** Aynı dosyaya dokunan (özellikle `selfhost/codegen.kem`) dizi/bellek-güvenliği işini **tek daldan, seri** yürüt; main'e sık merge et. Paralel dallar aynı handler'da çakışır.
