# KEMGU 1.0 sürüm notları · Taslak

KEMGU ile ilk programını derleyebilir, ardından KEMGU-OS'u sanal makinede deneyebilirsin. [1.0 kabul tablosu](KEMGU_1.0_Hedefi.md#durum-tablosu) açık işleri gösteriyor. [Kaynak uyumluluğu sözü](surum/1.0.md#uyumluluk-sözü-neyi-kapsıyor) henüz taslak. <!-- Kanıt: make calistir_kurulum, make calistir_kurulum_qemu, make calistir_dil_tanimi -->

**Kurulum.** [Kurulum kılavuzundan](kurulum/README.md) sistemine uygun paketleri kur. Linux ARM64 ve x86_64 için depo kökünde `make all build/kdl_runtime.o` çalıştır. Windows x86_64 için MSYS2 UCRT64 terminalinde kılavuzdaki Clang yolunu ayarla ve `mingw32-make all build/kdl_runtime.o` kullan. Clang depodaki başlangıç kodunu bağlar, ardından KEMGU kendi derleyicisini derler. <!-- Kanıt: make calistir_kurulum, make calistir_tohum_prova, make calistir_codegen_bootstrap -->

[İlk programı](../README.md#ilk-program) çalıştır. Önce `42`, örneği değiştirdikten sonra `21` görmelisin. Temiz kurulum provası Linux ARM64 üzerinde bu çıktıları ve dil sunucusunun bağlantısını denetler. Diğer iki konak için [tohum ve paket denetiminin kapsamına](surum/1.0.md#hangi-ortamı-seçmeliyim) bak. <!-- Kanıt: make calistir_kurulum, make calistir_tohum_prova -->

## Denenebilen özellikler

- [Dil kitabında](kitap/01-baslangic.md) örneklerin çıktısını ve hatalı programlarda beklenen tanı kodlarını karşılaştırabilirsin. <!-- Kanıt: `make calistir_kitap` -->
- Linux'ta [QEMU kurulumunu](kurulum/qemu.md) izleyerek ARM64 virt seri kabuğunu veya x86_64 UEFI sistemini aç. x86_64 için sanal USB'den kabuk, imzalı ağ açılışından masaüstü deneyebilirsin. <!-- Kanıt: `make calistir_kurulum_qemu` -->
- [Kullanıcı kılavuzundaki](KEMGU_OS_Kullanici_Kilavuzu.md) komutları kabukta dene. Dosyalar uygulamasından yardım metnini düzenleyicide açabilirsin. <!-- Kanıt: `make calistir_kilavuz` -->
- İki sanal mimaride terminali, dosya yöneticisini, düzenleyiciyi, resim görüntüleyiciyi, ayarları ve görev yöneticisini klavye ve fareyle açıp kapatabilirsin. Bu altı uygulamanın [son listesi](KEMGU_1.0_Hedefi.md#durum-tablosu) onay bekliyor. <!-- Kanıt: `make calistir_masa_eslik117`, `make calistir_masa_kabul120` -->
- Seri kabukta Ctrl+C yazdığın satırı veya `bekle` komutunu iptal eder. Arka plandaki iş sürer. `sonuc` komutu 130 gösterir. <!-- Kanıt: `make calistir_kapanis111` -->

## Kaynağını güncelle

- Kilit, semafor, bariyer, soket ve dosya tutamaçları kendi tiplerini kullanır. Örneğin `değişken k: metin = kilit_olustur();` satırında türü kaldır veya `KilitTutamacı` yaz. Kapatılmış tutamacı yeniden kullanmak ya da ikinci kez kapatmak programı durdurur. [Tutamacın ömrü](dil/KEMGU_Dil_Tanimi_1.0.md#dt-yer-003) bu kuralı açıklar. <!-- Kanıt: `make calistir_tutamac`, `make calistir_dil_tanimi` -->

### Artık reddedilen yazımlar

Solda eski yazım, sağda aynı örneğin önerilen biçimi var. Her bağlantı gerekçeye ve tam programa gider. <!-- Kanıt: `make calistir_kural169` -->

- [Özellik sınırından geçen adresler](kitap/11-generic.md) · Yerel adresi saklayabilen alıcıya veya kapanışa geçirdiğinde G006 alabilirsin. G006 `yerel(&depo)` → `yerel(&ölçü)` · G006 `d: Dizi<&tam32>` → `d: Dizi<tam32>` · G006 `ver kendin[0].kur(n);` → `ver y;` · G006 `koy(kısa, adresler)` → `koy(sayı, sayılar)` <!-- Kanıt: `make calistir_kural169` -->
- [Kapanış ve alıcının ömrü](kitap/04-bellek.md) · G006 `dizi_ekle(d, w);` → `dizi_ekle(v, *w.p);` · G006 `-> &&S { ver &kendin; }` → `-> &S { ver kendin; }` <!-- Kanıt: `make calistir_kural169` -->
- [`sabitsüre` dönüşümleri](kitap/08-yetki.md) · 64 bitten doğrudan 8 bite daraltma artık E004 verir. Yalnız alt bayt gerekiyorsa şu yolu kullan. E004 `x olarak sabitsüre<dtam8>` → `x olarak sabitsüre<dtam32> olarak sabitsüre<dtam8>` · E002 `"42" olarak sabitsüre<tam32>` → `42 olarak sabitsüre<tam32>` <!-- Kanıt: `make calistir_kural169` -->
- [Gizli koşul ve izin maskesi](kitap/08-yetki.md) · CT001 `sabit K: tam32 = 1 / 0` → `sabit K: tam32 = 1` · CT001 `değer(42) => { yazdir_tam(42); }` → `değer(p) => { yazdir_tam(ifşa(*p)); }` · CP004 `yetki_olustur(3, -1)` → `yetki_olustur(3, 3)` <!-- Kanıt: `make calistir_kural169` -->
- [Yazma izni](kitap/04-bellek.md) · T022 `yaz(r: &S)` → `yaz(r: &değişken S)` · T022 `dizi_ekle(&d, 42)` → `dizi_ekle(d, 42)` · T022 `eşleş &s` → `eşleş &değişken s` <!-- Kanıt: `make calistir_kural169` -->
- [Başvuru ve yığın dizisi](kitap/04-bellek.md) · T007 `rr.oku()` → `(*rr).oku()` · G001 `p: *tam32` → `p: &tam32` · G003 `d = [42]` → `d: Dizi<tam32> = [42]` <!-- Kanıt: `make calistir_kural169` -->
- [Lineer yük](kitap/05-tekkez.md) · CP005 `K::Var => {}` → `K::Var(y) => { geri_al(y); }` · L001 `Bilet::Var => { ver 1; }` → `Bilet::Var(b) => { yazdir_tam(kullan(b)); }` · L007 `yazdir_tam(kullan(b));` → `yazdir_tam(b.no); imha(b);` <!-- Kanıt: `make calistir_kural169` -->
- [Desen ve işlem](kitap/03-veri.md) · T024 `N { x, x }` → `N { x, y }` · M003 `tamam =>` → `tamam(_) =>` · T001 `hiç =>` → `0 =>` · P220 `40 + 2 =>` → `42 =>` · T043 `1e39 =>` → `1e38 =>` <!-- Kanıt: `make calistir_kural169` -->
- [Başvuru, eksik tip ve özyineleme](kitap/03-veri.md) · T001 `eşleş rr` → `eşleş *rr` · T014 `eşleş tamam(42)` → `eşleş r` · T014 `eşleş &tamam(42)` → `eşleş &r` (yalnız `hata` yükünü bir ada bağlıyorsan) · T014 `p = &hiç` → `p: &seçimlik<tam32> = &hiç` · T050 `K<A<seçimlik<T>>>` → `K<A<T>>` <!-- Kanıt: `make calistir_kural169` -->
- [İşlev değeri](kitap/02-akis.md) · T001 `yazdir_tam(k.f)` → `yazdir_tam(k.f())` · T006 `yazdir_tam(oku()())` → `yazdir_tam(oku())` · T001 `f("42")` → `f(42)` · G004 `f = art; ver f(41);` → `değişken g = art; ver g(41);` <!-- Kanıt: `make calistir_kural169` -->
- [Özellik sınırı](kitap/11-generic.md) · T030 `d: Dizi<tam32>` → `d: Dizi<tam64>` · T014 `kur()` → `kur::<tam32>()` · T030 `Dış<U>` → `Dış<U: P>` · T030 `T: Üst<tam32>` → `T: Üst<tam64>` · T030 `n: tam32` → `n: tam64` · T030 `yap(&s)` → `yap(&değişken s)` <!-- Kanıt: `make calistir_kural169` -->
- [Alıcı ve imza](kitap/11-generic.md) · T002 `işlev oku(kendin)` → `işlev oku(n: tam32)` · T020 `-> Dizi<metin>` → `-> Dizi<T>` · T007 `kendin.yok()` → `kendin.oku()` · T049 `x: tam32` → `x: tam64` · T049 `seç<U: P>` → `seç<U>` · T024 `işlev al(&kendin) -> tam32 { ver 2; }` → `işlev ek(&kendin) -> tam32 { ver 2; }` <!-- Kanıt: `make calistir_kural169` -->
- [Modülün özel üyeleri](kitap/06-moduller.md) · T001 `g: işlev(metin) -> metin = f` → `g: işlev(tam32) -> tam32 = f` · T045 `k.f()` → `k.oku()` · T041 `k: Giz = m::kur()` → `k = m::kur()` · T006 `sabit metin_uzunluk` → `sabit uzunluk` <!-- Kanıt: `make calistir_kural169` -->
- [İç modüller](kitap/06-moduller.md) · T002 `yazdir_tam(K)` → `yazdir_tam(m::K)` · T016 `yazdir_tam(n::f())` → `yazdir_tam(m::n::f())` · T024 `işlev f() -> tam32 { ver 2; }` → `işlev g() -> tam32 { ver 2; }` · T046 `modül a { sabit K: tam32 = 40; }` → `modül b { sabit K: tam32 = 40; }` <!-- Kanıt: `make calistir_kural169` -->
- [İçe aktarma](kitap/06-moduller.md) · T002 `kullan m;` → `kullan m::{kare};` · T024 `kullan m::{f};` → `kullan m;` · T002 `genel kullan a::{f};` → `genel işlev f() -> tam32 { ver 42; }` · T016 `uygula yok::P` → `uygula m::P` <!-- Kanıt: `make calistir_kural169` -->

### Onaylanan ama henüz uygulanmayan denetimler

Aşağıdaki değişiklikler [dil tanımında](dil/KEMGU_Dil_Tanimi_1.0.md#bekleyen-kurallar) ayrı tutuluyor. İlk tablodaki sol sütun bugünkü derleyiciden geçiyor. Sağdaki yazımı şimdiden kullanabilirsin. [Tam programlar](../tests/kural171/bekleyen.tsv) için eski ve beklenen çıkışlar ayrı kayıtlı. <!-- Kanıt: `make calistir_surucu_konak` -->

| Önce | Sonra | Neden |
|---|---|---|
| `n = n + 1; ver n;` | `ver n + 1;` | Kapanışın değerle yakaladığı sayıyı değiştirmeden sonucu döndür. |
| `eşleş n { 1 => {} }` | `eşleş n { 1 => {} _ => {} }` | Diğer tamsayılarda ne yapılacağını da göster. |
| `A => {}` | `1 => {}` | `A` sabiti 1 ise değeriyle sına. Bugün ad yazıldığında başka sayılar da bu kola girer. |
| `yaz(&değişken x, &değişken x)` | `yaz(&değişken x, &değişken y)` | İki ayrı değişken ver. |
| `yaz(&değişken k.a, &değişken k.a)` | `yaz(&değişken k.a, &değişken k.b)` | Aynı yapının ayrı alanlarını kullanabilirsin. Başvuru dizisinde `yaz(d[i], d[j])` gibi değişken indisli çağrılar da serbest kalacak. |
| `işlev f<>()` | `işlev f()` | Tip parametresi yoksa ayraçları kaldır. |
| `çeşit C { A B }` | `çeşit C { A, B }` | Varyantların arasına virgül koy. |

Şu üç örnek bugün de reddediliyor. Değişiklik tanının içeriğinde veya verildiği aşamada. <!-- Kanıt: `make calistir_surucu_konak` -->

| Önce | Sonra | Beklenen tanı |
|---|---|---|
| `kullan(paket.r);` | `kullan(paket.r); imha(paket);` | L001, tüketilmeyen yapının adı olan `paket`i belirtecek. |
| `hiç::V` | `C::V` | Çeşit adı yerine `hiç` yazmak ayrıştırma sırasında reddedilecek. Bugün örnek T001 alıyor. |
| `rr.oku::<tam32>(1)` | `(*rr).oku::<tam32>(1)` | `rr: &&S` için açık tipli çağrıda da T044 yerine T007 bekleniyor. |

### Düzelen sonuçlar

- [Sayı işlemlerinde](kitap/01-baslangic.md) hedef genişliği ara sonuçlara da uygulanır. Sekiz bitlik işaretli hesapta 100 ile 100’ün toplamını ikiye bölmek artık 100 yerine −28 verir. Daraldığında sıfır olan bölen ve 2⁶³ ya da daha büyük dizi indisi panik üretir. <!-- Kanıt: `make calistir_kitap`, `make calistir_kural169` -->
- [Başvuru üzerinden](kitap/04-bellek.md) yöntem asıl nesneyi değiştirir. Metin eşitliği içeriğe bakar. Tip parametreli varyantta lineer yükün üst bitleri korunur. Modül, çağırandaki adaş yerine kendi üyesini kullanır. <!-- Kanıt: `make calistir_kural169` -->
- [Yöntem çağrısında](kitap/11-generic.md) açık tip argümanı, sayıya başvuruda hedef genişliği ve vektörlerde farklı tabanlarda şerit sayısı artık kabul edilir. <!-- Kanıt: `make calistir_kitap` -->

## Bilinen sınırlar

- [Özellik sınırında G006](../docs/drivers/codex169_bulgular.md) alıcının tipine bağlı olabilir. Yöntem adresi saklamasa bile alıcı bir başvuru dizisi taşıyorsa yerel adresi veren çağrı reddedilebilir. Yalnız sayıyı saklamak yeterliyse sayı dizisi kullan. <!-- Kanıt: `make calistir_kural169` -->
- [Negatif girdileri](../docs/drivers/codex155_bulgular.md) çağrıdan önce denetle. `fibonacci(-3)` bugün −3, `faktoriyel(-3)` ise 1 döndürüyor. Bu girdilerde hata bekleyen kod sonucu yanlış yorumlayabilir. <!-- G186 · Kanıt: calistir_kabul155 (kaynak), `make calistir_bellek_bitti` (taşma sınırı) -->
- Aynı veriyi birçok seçenekte taşıyan türleri çok derin iç içe kurarsan derleme sırasında bellek tükenebilir. [Üretim testleri](../docs/drivers/codex155_bulgular.md) bu yüzden ürettikleri türlerin genişliğini sınırlıyor. <!-- G159 · Kanıt: `make calistir_uretken`, calistir_kabul155 -->
- [Uzun oturum deneyi](../docs/drivers/codex111_bulgular.md) tarayıcıda aynı sayfayı açma ve düzenleyicide tek tek karakter değiştirme gibi belirli işlemleri tekrarlıyor. Büyük metinleri topluca değiştirdiğinde veya saatlerce farklı sayfalar açtığında aynı bellek kullanımını varsayma. <!-- G245 · Kanıt: `make calistir_bellek111_uzun` -->
- [Fiziksel makine kabulü](../docs/drivers/codex120_bulgular.md) açık. G6'da sekiz saatlik masaüstü ve 24 saatlik hizmet kaydı bekleniyor. ARM64 kartta kabuk ve işlemciler arası kuyruk deneyi bekleniyor. QEMU'daki kuyruk deneyinde bariyerler kaldırıldığında da veri kaybı görülmedi. <!-- Kanıt: `make calistir_masa_kabul120`, `make calistir_pi_kuyruk`, calistir_kabul155 -->
