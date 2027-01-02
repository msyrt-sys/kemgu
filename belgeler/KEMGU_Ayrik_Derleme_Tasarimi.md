# KEMGU — Ayrık Derleme Tasarımı (D7)

> Arayüzü bugün `build/kemgu --arayuz` ile bir kaynak dosyasından çıkarabilir, `make calistir_arayuz` ile sınayabilirsin. Aşağıdaki aşamalar ve C karşılaştırmaları karar tarihine aittir. Güncel [derleyici yapısına](MIMARI.md) ve [modül kurallarına](dil/KEMGU_Dil_Tanimi_1.0.md#dt-mod-002) bak.

**Durum:** KARAR (2026-11-28, D-812, Opus önerisi — Mehmet değiştirebilir). Uygulama D7a'dan itibaren.
**Kapsam:** LOOP D7a-D7f (arayüz dosyaları, glob import, opak tipler, re-export, artımlı yeniden derleme,
çapraz dosya fikstürleri). C derleyicisinin son sürümü `c-kahin-son` etiketindedir.

---

## 1. D7 öncesi model

### 1.1 Modül yükleme: kaynak birleştirme
- **C:** `c-kahin-son` etiketindeki `src/ana.c` `modulleri_yukle` her `kullan` için modülün KAYNAĞINI ayrıştırır ve sentetik
  `DUGUM_MODUL` olarak programın AST'sinin başına ekler (tek AST, tek LLVM modülü).
- **Self:** aynı model, kaynak düzeyinde (`modül <ad> { ... }` sarmalı + tek ayrıştırma, D-399).
- **Sonuç:** her içe aktaran dosya, modülün GÖVDELERİNİ de yeniden derler. Ölçüldü (`m/kutu.kem` +
  `ana.kem`, `kullan m::kutu::{KAT, ikile, ilk}`): `ana.ll` içinde `define i32 @m.kutu.ikile` var.

### 1.2 Büyük birimler
- KEMGU-OS çekirdeği `cat` ile birleştirilen ~30 `.kem` dosyasından TEK derleme birimidir
  (`Makefile` `kem_os_x86_comb.kem`, `kem_os_comb.kem`). Kabuk kaynağı 44 `kullan` satırı taşır.
- Süreler (DGX Spark, 2026-11-28):

  | birim | C ön uç | self ön uç | clang `-O2 -c` |
  |---|---:|---:|---:|
  | x86 çekirdek (7276 satır, birleşik) | 0,13 sn | 0,94 sn | **3,25 sn** (tek parça) |
  | kabuk (12618 satır + 44 modül) | 1,10 sn | 4,86 sn | ölçülmedi |

  (Kabuk satırı `build/derleme_olcum.json`, D-768 kapısı.) **Asıl maliyet arka uçtadır ve bugün
  paralelleşemez** (tek LLVM modülü). Ayrık derlemenin ölçülebilir kazancı: (a) arka ucu birim başına ve
  paralel koşturmak, (b) yalnız değişen birimi yeniden derlemek (D7e), (c) self-host ön ucunda modülleri
  her içe aktarışta yeniden ayrıştırmamak.

### 1.3 Arayüzün taşıması gerekenler (her biri ölçüldü ya da kayıtlı)
| bilgi | neden | kanıt |
|---|---|---|
| işlev imzası (parametre tipleri, dönüş) | çağrı yeri IR'ı + tip denetimi | — |
| parametre LİNEERLİĞİ (`tekkez`, `yetki<R>`, `yapı tekkez`) | çapraz dosya L001/L002/CP005 | D-429 (self'te imza taşıma) |
| `sabit` DEĞERİ | kullanım yerinde katlanır | ölçüldü: `ikile(KAT)` → `add i32 0, 21` |
| yapı alanları (sırayla, tipleriyle) | düzen (`%Yapi = type {..}`) + alan erişimi | — |
| `çeşit` varyantları + yük tipleri | yapıcı/desen kodlaması | — |
| JENERİK işlev GÖVDESİ | somutlaştırma İÇE AKTARANDA yapılır | ölçüldü: `@m.kutu.ilk$i64` `ana.ll` içinde |
| görünürlük (`genel`) | T041 (private-by-default) | D-581/D-590 |
| bağlama adı (mangle) | iki derleyicide aynı: `<önek>.<ad>`, mono `$<ir>` | D-584 |

### 1.4 Dilde gövdesiz bildirim YOK
`işlev f(x: tam32) -> tam32;` → **P017** "islev govdesi icin '{' bekleniyor" (ölçüldü). Yani "yalnız imza
içeren KEMGU kaynağı" bugünkü dilde yazılamaz.

---

## 2. Kararlar

### K1 — Arayüz, derleyicinin ürettiği TÜRETİLMİŞ bir dosyadır; kullanıcı sözdizimi DEĞİLDİR (V1)
Gövdesiz bildirim eklemek dil yüzeyi değişikliğidir (parser, iki checker, LSP, belgeler). V1'de arayüz
yalnız derleyicinin yazdığı ve okuduğu bir biçimdir; kullanıcı onu elle yazmaz. Kullanıcıya görünür
`.kemi` sözdizimi ayrı bir karar olarak açık kalır (§4 A1).

### K2 — Biçim: satır tabanlı, sekmeyle ayrılmış, sürümlü
- İlk satır `KEMGU-ARAYUZ\t2` (sürüm; tutmazsa kaynağa düşülür); sonra sıralı kayıtlar. Her kayıt tek satırdır:
  `ISLEV`, `YAPI`, `ALAN`, `CESIT`, `VARYANT`, `SABIT`, `JENERIK`, `KAYNAK` (§3).
- **Neden JSON değil:** iki derleyicinin ortak ürettiği/okuduğu biçim olmalı. Self-host derleyici tek
  dosyadır ve JSON ayrıştırıcısı taşımaz; satır/sekme biçimini `metin_bayt`/`metin_kes` ile okuyabilir.
  `--ast`/`--checkdump` dökümleri aynı biçimdedir ve iki derleyici arasında bayt bayt karşılaştırılıyor
  (`parser_diff`, `checker_diff`) — aynı disiplin burada da kapı olur.
- **Tip alanları KEMGU tip sözdiziminde** (`Dizi<tam32>`, `sonuç<tekkez<T>, metin>`), **tip DÜĞÜMÜNDEN**
  basılır, checker'ın tip dizgisinden DEĞİL: self'in tip dizgileri kayıplıdır (işlev tipi ve kullanıcı
  tipleri `"?"`a düşebilir — CLAUDE.md "İşlev tipi uyumluluğu"). Böylece iki derleyicinin çıktısı aynı
  kaynaktan, aynı kuralla üretilir.

### K3 — Belirlenimci ve gövdeye duyarsız
Aynı imzalar → BAYT BAYT aynı arayüz: kayıtlar kaynak sırasında, boşluk/yorum/gövde içeriği çıktıyı
etkilemez. Bu, D7e'nin (artımlı derleme) temel özelliğidir: yalnız gövdesi değişen bir modül içe
aktaranları yeniden derletmez. Ayrık durum: `GOREV`, `ETKI` ve `DONER` gövdeden çıkar; işlev görev başlatmaya, aldığı
yapının başka bir alanına dokunmaya ya da argümanını döndürmeye başlarsa arayüz de değişir (içe aktaranın tanısı buna bağlıdır). **Kapı bu özelliği iki yönde ölçer** (§3.3).

### K4 — Jenerik gövdeler arayüzde KAYNAK olarak taşınır
Somutlaştırma içe aktaranda yapıldığı için (§1.3) jenerik işlev/yapının gövdesi gereklidir (C++ başlıkları
ve Rust meta verisi gibi). V1: jenerik bildirimin KAYNAK METNİ (bayt aralığı) `KAYNAK` kaydında, kaçışlı.
Jenerik gövdenin çağırdığı GİZLİ yardımcılar bağlanabilir olmalıdır → arayüzde `ISLEV` kaydı `gizli`
işaretiyle yer alır (kullanıcı adı çözümünde görünmez, yalnız bağlama için). Açık karar §4 A2.

### K5 — Sağlamlık önce: arayüz tüketimi kapı olmadan açılmaz
Arayüzü okuyan derleme yolu (D7e) eklenene kadar arayüz yalnız ÜRETİLİR ve ölçülür; mevcut kaynak
birleştirme modeli değişmez. Tüketim eklendiğinde ilk kapı: aynı program iki yoldan (kaynak birleştirme /
arayüz + ayrı `.o`) derlenince davranış ve `define`/`declare` kümeleri birebir.

---

## 3. Aşamalar

### 3.1 D7a — arayüz üretimi (`--arayuz`) — ✓ D-813

**Uygulanan biçim** (C `c-kahin-son` etiketindeki `src/arayuz.c`, self `selfhost/codegen.kem` `arayuz_yaz`; çıktı BAYT BAYT aynı):

```
KEMGU-ARAYUZ  2                          ([D-1932] 1 → 2: `ETKI`)
ISLEV    ad  çıplak(0|1)  gerçekzamanlı(0|1)  param_sayısı  param_tipi...  dönüş_tipi
SABIT    ad  tip  değer
YAPI     ad  tekkez(0|1)  alan_sayısı
OPAK     ad                           ([D-818] yalnız `yapı opak`; YAPI/JENERIK satırından hemen sonra)
ALAN     yapı  ad  genel(0|1)  tip
CESIT    ad  varyant_sayısı
VARYANT  çeşit  ad  yük_sayısı  yük_tipi...
JENERIK  ISLEV|YAPI|CESIT  ad
JENERIK  OZELLIK  -                      ([D-1048] modülde özellik ya da `uygula` var → bütün modül kaynaktan okunur)
YENIDEN  modül_yolu  ad               ([D-819] `genel kullan m::{a}`; ad başına, glob `*`)
OZEL  ad                                 ([D-1046] sıradaki YAPI/CESIT `genel` değil ama `genel` bir imzadan ulaşılıyor)
MODUL  ad … MODUL_SON  ad                ([D-1046] iç modül; arasındaki kayıtlar onun `genel` üyeleri, iç içe olabilir)
ETKI     ad  parametre_sırası  alanlar   ([D-1932] `genel` işlevin kapanış ya da lineer değer taşıyabilen yapı parametresinde dokunduğu alanlar, `;` ile;
                                          `>m.f#sıra#tip#alan` başka modüle verdiğidir. Satır yoksa bütünü kullanılıyor sayılır)
DONER    ad  parametre_sırası  *|>m.f#sıra   ([D-1934] parametre ya da içindeki kap sonuca ulaşabilir; satır yoksa ulaşmaz)
ITHAL    modül_yolu  kip [ad...]      ([D-822] modülün kendi `kullan`ı; [D-823] kip `-` | `*` | `{` adlar | `olarak` ad)
GOREV    x  y                         ([D-1210] `y` görev başlatıyorsa `x` de başlatır; gövdeden türer, L002 için)
```
`GOREV` gövdeden türeyen tek kayıttır: çağrılan modülün görev başlatıp başlatmadığı çağıranın L002 kararını değiştirir. Düğümler:
` m.f` işlev (`@.f`: arayüzün kendi modülü), ` ~ m.f` metot, `f` ad, `*` işlev değeri çağrısı, `·h` alan. Kapanışı okuyan derleyici alır,
böylece yalnız doğrudan içe aktarılan modüller değil bütün zincir görülür; değişmeyen kenar kümesi arayüzü değiştirmez.
`çıplak` çağrı ABI'sini değiştirir (ρ parametresi yok), `gerçekzamanlı` çağıranı ilgilendirir (RT004) →
ikisi de imzanın parçasıdır. Dönüşsüz işlev `boş` yazılır. `sabit` değeri literal biçimlerde (tamsayı,
eksi tamsayı, kesirli, mantıksal, metin); başka biçim `?` (depoda ölçüldü: 0 kayıt).
V1 kapsamı dışı: özellik, uygula/metot, iç içe modül, küresel, jenerik gövde (`KAYNAK`).

Önceki plan:
- Her iki derleyiciye `--arayuz <dosya.kem>` modu: modülün `genel` öğeleri için §2 K2 kayıtları.
- V1 kapsamı: jenerik OLMAYAN işlevler (bağlama adı, parametre tipleri, lineerlik, dönüş), `sabit`
  (literal değer), yapı + alanlar, çeşit + varyantlar. Jenerikler `JENERIK` kaydıyla LİSTELENİR, `KAYNAK`
  kaydı D7c'ye (opak tipler) / D7e'ye kalır.
- Kapılar (§3.3): parite + gövde duyarsızlığı + imza duyarlılığı.

### 3.2 D7b-D7f
- **D7b glob import** (`kullan m::*`) — ✓ D-814. Yükleyici modülü ayrıştırınca `*`, modülün üst düzey
  `genel` işlev/yapı/çeşit/sabit adlarına (kaynak sırasıyla) seçili liste olarak AÇILIR; sonrası seçili
  importun yoludur. Sonuçlar (iki derleyicide aynı): gizli üye gelmez (kullanımı T002); içe aktaranın
  üst düzey tanımıyla çakışma `kullan` konumunda T024 (seçili importun kuralı — self'te bu kural önceden
  YOKTU, D-814'te eklendi); iki glob aynı adı getirirse ad KULLANILINCA T042; `genel` öğesi olmayan
  modülde liste boş → düz `kullan m;`. `özellik` dışarıda (C AST'sinde `genel` bayrağı yok).
- **D7c opak tipler** — ✓ D-818. `yapı [tekkez] opak K`: `opak` BAĞLAMSAL belirteç (anahtar kelime
  değil; yalnız ardından yapı adı geliyorsa). İçe aktaran, opak yapının `genel` işaretsiz alanını
  okuyamaz/yazamaz/kuramaz/desende açamaz → **T045**; modülün kendi gövdeleri serbest, opak DEĞER
  taşınabilir (bağlama, argüman, dönüş). Sade `yapı` saydam kalır: alanları varsayılan gizli yapmak
  depoda 1532 dosyanın 239'unu kırıyordu (ölçüldü) → ayrı göç kararı (LOOP D7c2). Arayüz: `OPAK\tad`
  kaydı YAPI/JENERIK satırından hemen sonra, yalnız opak yapıda. **"Yalnız boyut/hizalama" planı
  UYGULANMADI:** yapılar değerle `%Yapi` olarak geçer ve LLVM birleşik ABI'si eleman tiplerine bakar
  (ölçüldü, aarch64 `clang -O2`: `{double,double}` d0/d1'de, aynı boyutlu `[16 x i8]` yığında) → ALAN
  kayıtları bağlama için gerekli; görünürlük zaten `genel(0|1)` sütununda.
- **D7d re-export** — ✓ D-819. `genel kullan m::{f}` / `genel kullan m::*` (yalnız seçili liste ya da
  glob; başka biçim P051). Adlar ara modülün `genel` üyesi olarak görünür (seçili, nitelikli, zincir);
  bağlama adı ASIL modülünkü (aradaki modülde sembol yok). Sade `kullan` ile alınan ad ara modülün
  ÖZEL üyesidir (T041) — öncesinde dışarıya sızıyordu (ölçüldü). Arayüz: `YENIDEN\tyol\tad` (ad
  başına; glob `*`). V1 sınırı: `kullan ara::*` yeniden dışa verilmiş adları getirmez (glob yalnız
  tanımları toplar, C ile aynı).
- **D7e artımlı derleme:** arayüz TÜKETİMİ + birim başına `.o` + bağlama; bağımlılık grafiği arayüz
  karmasıyla (gövde değişikliği bağımlıları yeniden derletmez — K3). İlk kapı K5. Dört alt adım:
  - **D7e1 — ✓ D-820 (C):** `--birim` (içe aktarılan dosya-modülünün jenerik olmayan işlevleri `declare`),
    `--birim-modul Y` (dosya `Y` modülünün birimi: yükleyicinin sarmalı, gövdeler `define`),
    `--bagimliliklar` (geçişli `yol\tdosya`). Birim kipinde jenerik örnekler `linkonce_odr` (iki birim
    aynı örneği yayabilir), lambdalar `internal`; bayraksız çıktı birebir eskisi. Kapı `calistir_birim`
    (K5, birleşik ↔ birimli: çıkış + stdout + `define` kümesi). Ön uç hâlâ modül KAYNAĞINI ayrıştırır —
    kazanç bugün yalnız arka ucun birim başına koşabilmesidir (§1.2 (a)).
  - **D7e1s — ✓ D-821:** self `--birim` / `--birim-modul` (kaynak sarmalı; içe aktarılan sarmallar
    `declare`). Kapı iki derleyici + karışık bağlama: CC/SS/CS/SC dört yapılandırma, 41 programda 164
    bağlama TEK(C) ile aynı — C ve self birimleri AYNI ikilide buluşuyor (A3'ün ölçüsü).
  - **D7e2 — ✓ D-822 (C, V1):** `--arayuz-dizini D` — yükleyici `D/<yol>.kemi`yi İMZA KAYNAĞINA çevirir
    (`genel işlev f(a0: T) -> R;` …) ve `Parser.ust_imza` kipinde ayrıştırır (gövdesiz üst düzey işlev
    yalnız burada; kullanıcı kaynağında P017 — K1). Çevrilemeyen arayüz (JENERIK, YENIDEN, ITHAL, `?`
    sabit) kaynağa düşer. Yeni kayıt `ITHAL\tyol` (modülün kendi ithalatı; imzalar oradaki adlara
    başvurabilir). K5'e BİRİM+ARAYÜZ yolu ve NEGATİF yön (kaynağın reddettiğini arayüz de reddeder).
    Kalan: D7e2b · D7e2c (JENERIK, K4 `KAYNAK`, A2 — karar bekliyor) · D7e2s (self).
  - **D7e2s — ✓ D-824 (self):** `--arayuz-dizini`; `--check` yolu gövdesiz imza (`ust_imza`), `--llvm`
    birleşik yolu boş gövdeli imza (birim kipinde gövde yayılmaz). Kapı: BİRİM+ARAYÜZ(S), negatif yön (S),
    KAYNAKSIZ arayüz fikstürü (`test/arayuz_tuketim/`, iki derleyici).
  - **D7e2b — ✓ D-823 (C):** ITHAL kip ayrıntısı (`-` / `*` / `{ adlar` / `olarak ad`); ITHAL ve YENIDEN
    imza kaynağına `kullan` / `genel kullan` olarak döner; arayüzden okunan modülün ithalatı modülün
    KAYNAK dizinine göre çözülür. Kaynağa düşen yalnız JENERIK arayüzler (ölçüldü: 6/6).
  - **D7e3 — ✓ D-825:** `tools/kemgu_artimli.py` — birim başına `.o`; girdi karması = derleyici + kendi
    kaynağı + okunan her modülün arayüz (ya da kaynaktan okunduysa kaynak) karması. Kapı
    `calistir_artimli`: gövde değişikliği yalnız o birimi derletir (K3); `sabit` değeri ve kaynaktan
    okunan jenerik gövde bağımlıları derletir.
- **D7f:** her aşama için `test/moduller/` çapraz dosya fikstürü + kâhin.

### 3.3 Kapı (D7a ile birlikte gelir)
1. **Parite:** depodaki HER `.kem` dosyası için C ve self `--arayuz` çıktısı ve çıkış kodu BAYT BAYT
   aynı (D-813: 1493 dosya, 215'i kayıtlı).
2. **Gövde duyarsızlığı:** her fikstür modülünün gövdesi değiştirilmiş ikizi (sabit katlama dışı ifade,
   yorum, boşluk) → arayüz AYNI.
3. **İmza duyarlılığı:** parametre tipi, lineerlik, dönüş, `sabit` değeri, alan sırası, `genel` işareti
   değişen ikizler → arayüz FARKLI (her biri ayrı ölçülür; biri aynı kalırsa kapı kırmızı).
4. **Sabotaj:** gövdeyi arayüze karıştır (1. ve 2. kırmızı) · lineerlik alanını düşür (3. kırmızı) ·
   self'te tip düğümü yerine tip dizgisini bas (1. kırmızı: kayıplı dizgi).

---

## 4. Açık kararlar (Mehmet)
- **A1** Kullanıcıya görünür arayüz sözdizimi (`.kemi` + gövdesiz bildirim): V1'de YOK (K1). Dil yüzeyi.
- **A2** Jenerik gövdenin çağırdığı gizli yardımcıların arayüzde bağlanabilir olarak listelenmesi (K4)
  gizliliği zayıflatmaz (kullanıcı adı çözümü görmez) ama modülün iç adlarını arayüze yazar.
- **A3** ABI kararlılığı: bağlama adları (`<önek>.<ad>`, `$<ir>`) bugün iki derleyicide aynı (D-584);
  ayrık derlemeyle bunlar birimler arası sözleşme olur — değişiklikleri sürüm gerektirir (K2 başlık sürümü).
