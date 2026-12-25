# Dalga 98 · Derleyici ölçümleri

## A · Düzenleme ve ilk tanı

Tohum 98. `--check` ile bağımsız geçen 150 cg programı, kitapta çalıştırılan 60 kod kutusu, 30 stdlib ve 60 örnek. İlk altı işlem özgün kaynak üzerinde. 118 dosyada `]` vardı. Kalan 182 dosyada yalnız bu işlem için küçük, geçerli bir dizi işlevi eklendi ve karşılaştırma tabanı yeniden ölçüldü. Belirteçlerin bayt aralıkları gerçek `--token` çıktısından geliyor. Bir kesme, silme, yineleme, komşu takası ve her türden bir kapatma ayracı silme uygulanıyor.

`build/girdi98-a-*/` altında özgün ve ekli ölçümler, değişiklik başına kaynak, `duzenleme.jsonl` ve `yagmur.jsonl` oluşur. Duvar süresi µs, tepe RSS KiB. İlk ölçümde süre 11 kez 5 katı aştı. Üç yeni eşli ölçümde medyanı 5 katı aşan olmadı. Bellek 3 katı hiç aşmadı. İlk ölçümler saklanıyor. 1.500 tek belirteç değişikliğinde 11 kabul, 939 tek tanı, 162 iki, 51 üç, 54 dört, 59 beş tanı. Geri kalan 224 girdide en az altı tanı var.

### C98-001 · Orta · Silinen dönüşten önce T047

**Kapandı [D-1063].** Karar: T047 gövdeyi kapatan `}`ya bağlanır, ileti işlevin adını söyler (`… ulasilabiliyor: f`). Gerekçe: tanı “sonuna ulaşılıyor” diyor ve eksik `ver` oraya yazılıyor; dil sunucusunda uzun gövdede dönüş tipinin altı çizili satırı ekranda değil. Karşı görüş (dönüş tipi satırı işlevi tanıtır) adın iletiye eklenmesiyle karşılanıyor. Kapanış belirteci bulunamazsa eski yer kalır. Kapanışlarda (`|x| { … }`) da aynı.

`işlev f()->tam32{` satırından sonra `0;}` geliyor. İkinci satırdan `ver` silindiğinde beklenen konum ikinci satır veya sonrası. `--check` ilk satır 13. baytı veriyor. Üç örnekte fark −4, −2 ve −30 satır. `sonuna_ulasir` doğru sonuca varıyor ama `sekil_hata(p, rtn, "T047")` dönüş tipine bağlanıyor. Dil tanımındaki ret doğru, dalganın konum ölçütü sağlanmıyor.

### C98-002 · Orta · P318 açıklaması

**Kapandı [D-1063].** İleti artık “tip argumani listesi bos olamaz (en az bir tip yazin)”. `tani_metni`ndeki bütün iletiler verildikleri yerlerle karşılaştırıldı: iletisi eksik kod yok, P018 ikinci nedenini (değiştiriciden sonra `işlev` yok) söylemiyordu, eklendi. `tools/belge/tani_dizini.py` boş ya da koddan ibaret iletiyi reddeder.

`işlev f(a:Dizi<>){ }` için ilk ileti boş tip listesini açıklamalı. On örnekte olduğu gibi `hata[P318]: P319` geliyor. `tani_metni` P318 dalında doğrudan P319 dizgisini döndürüyor.

### C98-003 · Orta · Eksik süslü ayraçta zincirleme tanı

**Kapandı [D-1063].** Gövde ya da üye listesi içinde, onu içeren bildirimin girintisinde (ya da daha solunda) yeni bir bildirim görülünce kapanış bir kez istenir ve bildirim üst düzeyde okunur. Hatalı deyimden sonra deyim sınırına atlanır, aynı belirtece ikinci tanı verilmez. Aynı 2.100 düzenleme, tohum 98 (tanı sayısına göre girdi adedi):

| | 0 | 1 | 2 | 3–5 | 6–20 | 21+ | Toplam tanı | En çok |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Önce | 12 | 1.051 | 271 | 436 | 283 | 47 | 7.761 | 84 |
| Sonra | 12 | 1.838 | 218 | 32 | 0 | 0 | 2.373 | 4 |
| Önce, yalnız eksik `}` (300) | 0 | 148 | 1 | 24 | 100 | 27 | — | 83 |
| Sonra, yalnız eksik `}` (300) | 0 | 289 | 7 | 4 | 0 | 0 | — | 4 |

Ret/kabul kararı hiçbirinde değişmedi, ilk tanının konumu 2.098 girdide aynı. 149 girdide kodu daha doğru (çoğu P010 yerine P071). Örnekler `test/girdi_korpus/kurtarma.tsv`.

`işlev f(){` ardından `işlev g(){}`. İkinci bildirime gelince eksik kapatma için bir tanı beklenir. Gözlenen P010, P101, P101, P071. `parse_blok` ilerleme olmadığında bir belirteç atlıyor. Sonraki işlevi üst düzeye geri vermeyince `parse_ifade_veya_atama` yeni bildirimi deyim gibi okuyor. Üst düzeyde `panik_senkron` noktalı virgül ve kapanış ayraçlarında ilerliyor. Tabloda ilk kodlara göre olası toparlanma noktası yer alıyor. Fazlalık ilk tanıdan sonraki sayı.

| Kaynak | Satır | İşlem | Tanı | Fazla | Olası toparlanma |
|---|---:|---|---:|---:|---|
| `stdlib/opsiyonel.kem` | 194 | SAG_SUSLU  | 81 | 80 | `parse_blok` |
| `stdlib/kesir.kem` | 96 | SAG_SUSLU  | 76 | 75 | `parse_blok` |
| `stdlib/kripto.kem` | 134 | SAG_SUSLU  | 73 | 72 | `parse_blok` |
| `stdlib/kripto/egri25519.kem` | 334 | SAG_SUSLU  | 67 | 66 | `parse_blok` |
| `stdlib/kripto/hkdf_sha256.kem` | 11 | SAG_SUSLU  | 67 | 66 | `parse_blok` |
| `test/ornekler/programlar/fark/lcs.kem` | 12 | yinele METIN | 54 | 53 | `bekle_k` |
| `stdlib/sirali.kem` | 83 | SAG_SUSLU  | 50 | 49 | `parse_blok` |
| `stdlib/istatistik.kem` | 116 | SAG_SUSLU  | 49 | 48 | `parse_blok` |
| `test/cg_korpus/cg_yerlesik_deger.kem` | 7 | yinele SAG_PAREN | 44 | 43 | `panik_senkron` |
| `stdlib/obek.kem` | 95 | SAG_SUSLU  | 44 | 43 | `parse_blok` |
| `stdlib/arama.kem` | 64 | SAG_SUSLU  | 40 | 39 | `parse_blok` |
| `test/cg_korpus/cg_generic_yapi_eleman.kem` | 19 | SAG_SUSLU  | 39 | 38 | `parse_blok` |
| `stdlib/dizi.kem` | 165 | SAG_SUSLU  | 39 | 38 | `parse_blok` |
| `test/ornekler/programlar/fark/lcs.kem` | 35 | SAG_SUSLU  | 37 | 36 | `parse_blok` |
| `test/ornekler/06_secimlik.kem` | 38 | yinele SOL_SUSLU | 33 | 32 | `parse_blok` |
| `test/ornekler/lru90.kem` | 54 | SAG_SUSLU  | 33 | 32 | `parse_blok` |
| `stdlib/tablo.kem` | 117 | yinele TANIMLAYICI | 32 | 31 | `parse_parametre` |
| `test/cg_korpus/cg_dizi_literal_baglam.kem` | 9 | sil SAG_SUSLU | 31 | 30 | `parse_blok` |
| `test/ornekler/programlar/sikistir/ana.kem` | 59 | SAG_SUSLU  | 27 | 26 | `parse_blok` |
| `test/ornekler/programlar/satranc/ana.kem` | 148 | yinele TANIMLAYICI | 27 | 26 | `bekle_k` |

## B · Baytlar, derinlik ve boyut

[DT-SOZ-001](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md) uyarınca baştaki BOM atıldı, sekme ve CRLF ayırdı. ı, i, İ ve I dört ayrı işlev adı olarak kabul edildi. ı yerine i ve İ yerine I çağrısı T002 verdi. Ad sonundaki Kiril і, U+0307, U+200B, U+00A0, U+200F ve U+202E L005 ile reddedildi. Bunlar izinli ad harflerinden değil. Tanım görünmez ayırıcılar, yön işaretleri ve normalleştirme için özel bir işlem belirtmiyor. Dosya sonuna eklenen FF ve tek başına C5 de L005 verdi. Tanım UTF-8 istiyor, bozuk dizinin tam tanısını belirtmiyor.

- **C98-004 · Yüksek** — `işlev f() {}` sonuna 00 20 40 baytları eklendiğinde son karakterin reddi bekleniyor. Sonuç 0. NUL için özel kural yok. Olası kesilme noktası `kaynak_oku` ile `lex_et` arasındaki `metin_uzunluk`.
- **C98-005 · Düşük** — `işlev f(){}` ardından CR ve @. CRLF ile L005 satır 2 sütun 1, yalnız CR ile 1 ve 14. Tek CR'nin satır sonu sayılması yorumumuz, tanım açık değil. `lex_et` yalnız LF için satır artırıyor.

### Ölçek ölçümleri

Her hücre için zaman ve RSS üsleri ayrı ayrı log-log en küçük karelerle hesaplandı. Derinlikler 32, 64, 96, 128, 160, 192. Boyutlar son değerin 32, 16, 8, 4, 2 ve 1'e tamsayı bölümü. 250 ms altındaki ilk ölçümlerde üç tekrarın medyanı kullanıldı. Modül oluşturma dışarıda, her modül sayısı ayrıca `--bagimliliklar` ile ölçüldü. Her nokta kabul edildi. Son örneklerin zamanları makine yüküne bağlı. Başlatma maliyetinin baskın olduğu küçük örneklerde düşük veya negatif eğim karmaşıklık garantisi vermiyor.

| Şekil | Son n | Son ms | Son KiB | Süre üssü | RSS üssü |
|---|---:|---:|---:|---:|---:|
| yay | 192 | 1.825 | 2980 | -0.333 | 0.011 |
| blok | 192 | 2.808 | 3748 | 0.364 | 0.122 |
| tip | 192 | 48.589 | 73828 | 1.431 | 1.763 |
| generic | 192 | 12.530 | 18464 | 1.044 | 1.011 |
| zincir | 192 | 2.446 | 3748 | 0.115 | 0.132 |
| ifade | 192 | 1.654 | 3132 | 0.151 | 0.036 |
| dizi | 192 | 25.001 | 34020 | 1.214 | 1.299 |
| yorum | 192 | 1.375 | 2788 | -0.113 | -0.0 |
| ad | 1048576 | 20392.097 | 6928 | 1.778 | 0.239 |
| satir | 1048576 | 6.873 | 5828 | 0.53 | 0.208 |
| yerel | 100000 | 142468.301 | 59972 | 1.903 | 0.731 |
| alan | 100000 | 32632.111 | 44276 | 1.899 | 0.696 |
| islev | 50000 | 113.748 | 68152 | 0.85 | 0.769 |
| cesit | 20000 | 11.522 | 6372 | 0.352 | 0.279 |
| modul | 10000 | 1193.193 | 259076 | 1.167 | 0.926 |

VARSAYIM · Yakın doğrusal sınırı 1,25. Kısa kapı 4 noktada üçer tekrar yapar. Duvar saati yerine çocuk CPU süresi kullanır. İç içe tiplerde süreç tabanını azaltmak için son dört RSS noktasını alır. İlk denemede 48–192 aralığı generic için tam sınırdaydı, 96–192 aralığındaki artış 4.964 → 18.464 KiB. Aşağıdaki kökler küçük programlarda `perf record -e cycles:u --call-graph dwarf` ve kaynak okumasına dayanan tahminlerdir.

| Kayıt | Önem | Tekrarlama şekli | Beklenen ve gözlenen | Olası kök |
|---|---|---|---|---|
| C98-006 | Yüksek | İşlev adı n tane a | Yakın doğrusal süre yerine üs 1,78 | `ayrilmis_yerlesik_mi` her harfte `kdl_metin_bayt` çağırıyor |
| C98-007 | Yüksek | Tek işlevde n farklı `değişken x0 = 0;` benzeri bağlama | Süre üssü 1,90 | `kontrol_dugum`, `etkin_bag_bul` ve `var_tip` taramaları |
| C98-008 | Yüksek | Bir yapıda n farklı `x0:tam32;` benzeri alan | Süre üssü 1,90 | `kontrol_yapi_alanlari_ic` her alanı öncekilerle karşılaştırıyor |
| C98-009 | Orta | Parametrede n kat `işlev(T)->tam32` | Son dört noktada belleğin üssü 2,65 | `tam_tip` ile alt tiplerin metne çevrilmesi |
| C98-010 | Orta | Parametrede n kat `Dizi<T>` | Aynı ölçümde 1,87 | `tam_tip` ve iç tip metinlerinin kopyaları |
| C98-011 | Orta | 1 çevresinde n çift köşeli ayraç | Aynı ölçümde 2,18 | `ifade_tip_ic`, `dizi_eleman_kontrol`, metin birleştirme |

**C98-004 kapandı [D-1063].** NUL baytı ilk görüldüğü yerde L005 (yorumda ve metin literalinde de; tek tanı). Ana dosya, standart girdi, boru, `kullan` ile gelen modül ve dil sunucusunun belleğindeki metin ayrı ölçülür. NUL'lu `.kemi` geçersiz sayılır, modülün kaynağına düşülür. Okuyucu dosyanın boyunu okunan metinle karşılaştırır; tutmazsa (NUL ya da boyu bilinmeyen boru) bayt bayt okur. Ham `C0 80` (NUL'un geçersiz UTF-8 yazımı) da aynı tanıyı alır.

**C98-005 kapandı [D-1063].** `\n`, `\r\n` ve yalnız `\r` birer satır sonudur (sözcükleyici, komut satırındaki kaynak satırı, dil sunucusunun satır tablosu). Yalnız CR'li dosyada `//` artık dosyanın sonuna kadar yutmuyor. Metin literali içindeki yalnız `\r`, `\n` gibi L001.

## C · Dil sunucusu

Her turda yardımcı modülü ve onu kullanan dosyayı açtım. Tek tuş, iki hatalı çağrı yapıştırma, geri alma, kaydetme, tanım, tamamlama, yeniden adlandırma ve düzenlemeleri uygulama, modülü değiştirip kaydetme, noktalı virgül silip geri alma ve iki kapatma toplam 20 adım. Açma ve değişiklikte yeni yayını, diğer adımlarda son tanı durumunu aynı dizindeki ikizin taze `--check` çıktısıyla karşılaştırdım. Kod, ileti, sıra, önem ve aralığın iki ucu karşılaştırılıyor. Bayt sütunu satır önekinin UTF-16 LE uzunluğunun yarısıyla çevriliyor. Kaydetme bildirimi yanıtsız olduğu için ardından bir sembol sorgusu gidiyor. Süre CLI kontrolü hariç. İlk 20 adım bellek ısınması.

| Adım | Metin | p50 µs | p95 µs | En çok µs | İlk / son KiB | Tanı farkı |
|---:|---|---:|---:|---:|---|---:|
| 2.000 | İğde😀 | 146 | 354 | 4.221 | 4.288 / 5.552 | 0 |
| 2.000 | İğde🚀🌍 | 129 | 340 | 32.180 | 4.284 / 5.548 | 0 |
| 14.400 | İğde🌍 | 139 | 355 | 158.671 | 4.284 / 5.548 | 0 |

Dört saat modeli saniyede bir adım ve beklemeler kaldırılmış halde. Gerçek zamanlı dört saat ölçülmedi. Oturumlardaki RSS açıklığı 1.264 KiB, eski LSP kapısındaki 2 MiB sınırının altında. İptal bildirimi, ardından normal kapanış, yarım başlık, sıfır ve eksik uzunluk, kısa gövde ve bozuk JSON örneklerinde beklenmeyen çıkış olmadı. Önceki kâhin bazı yanıtsızlıkları donduruyor. Aşağıdaki üç kayıt aynı davranışı istemci açısından değerlendiriyor.

**C98-012, C98-013, C98-014 kapandı [D-1063].** Sunucu oturum evresini tutar. Başlatmadan önce kimlikli istek −32002, kapanıştan sonra −32600, bilinmeyen yöntem −32601. Aynı ilkeyle (kimlikli her istek yanıt alır) açılmamış belge ya da eksik `uri` −32602. Kimliksiz iletiye yanıt yok. Süreç `shutdown`dan sonra `exit` ya da girdi sonuna kadar yaşar, çıkış 0; kapanışsız `exit` 1. İlan edilip yanıtlanmayan `diagnosticProvider` yeteneği kaldırıldı (tanılar `publishDiagnostics` ile gidiyor).

- **C98-012 · Orta** — Başlatmadan önce boş `workspace/symbol` sorgusu. Başlatılmadı hatası (−32002) yerine sonuç [] geliyor. `ls_isle` oturum evresini tutmuyor.
- **C98-013 · Orta** — Başlatmadan sonra kimlikli `kemgu/bilinmeyen` isteği. Yöntem bulunamadı (−32601) beklenirken yanıt yok. `ls_isle` bilinmeyen yöntemde doğrudan dönüyor.
- **C98-014 · Orta** — `shutdown`, kimlikli sembol sorgusu, `exit`. Aradaki istek için geçersiz istek (−32600) beklenirken yalnız kapanış yanıtı geliyor. `lsp_calistir` ilk yanıttan sonra bitiyor.

## D · Komut satırı

`--help` kümesi ile liste eşit. 19 seçenek için iki sıra ve kendisiyle eşleşme dahil 361 deneme geçti. Yardım ve LSP görüldüğünde hemen çalıştı. Diğer kiplerde en son kip seçildi. Bu öncelik yardımda belirtilmiyor, `main` ve mevcut korpusla tutarlılık varsayımı. Üç zorunlu değer eksikliğinde kullanım hatası 2 ve gerekli değer, dosya hatalarında 1, doğru kaynakta 0. Belgede `--check` ve `--checkdump` dışındaki kodlar ayrıntılı değil. Boşluklu ve Türkçe üç yol geçti. T002 ile reddedilen `--llvm` girdisinde yönlendirilen dosya sıfır bayt. Derleyici çıktı yolu almadığından dosyayı kabuk açıyor.

| Kayıt | Önem | En küçük deneme | Beklenen | Gözlenen ve kök tahmini |
|---|---|---|---|---|
| C98-015 | Düşük | `--llvm .`, olmayan dosya, 000 izinli dosya veya 5.000 harfli ad | Türü, yolu ve öneriyi bildir | Dizin için yalnız “Kaynak okunamadi”, kalanlarda dosya adı var ama öneri yok. `main` okuma dalı |
| C98-016 | Orta | `--check yok.kem var.kem`, ikinci dosya geçerli | Tek kaynaklı kullanımda fazla dosyayı açıkça bildir | İlk yol göz ardı ediliyor, 0. `main` her yeni yol ile değişkenin üzerine yazıyor |
| C98-017 | Yüksek | `--llvm ornek.kem > /dev/full` | Yazma hatası ve boş alanı denetleme önerisi | 0 ve boş stderr. `kdl_yazdir_metin` ve son tampon boşaltma |
| C98-018 | Yüksek | `--llvm ornek.kem >&-` | Başarısızlık ve stdout yönlendirmesi için öneri | 0 ve boş stderr. Aynı çıkış yolu |
| C98-019 | Düşük | `--llvm ornek.kem`, okuru önceden kapanmış boru | Görev ölçütüne göre yazma tanısı | SIGPIPE (−13), boş stderr. İşletim sisteminin olağan davranışı. Derleyici sözleşmesinde açık hüküm yok |

**C98-015 kapandı [D-1063].** Tek satırda neden (dizin, uzun ad, izin, yok, üst dizin yok), yol ve yapılacak iş; çıkış 1. Uzantısı unutulan dosyada `.kem`li ad önerilir.

**C98-016 kapandı [D-1063].** İkinci kaynak yolu iki adı da söyleyen kullanım hatasıdır (çıkış 2).

**C98-017 ve C98-018 kapandı [D-1063].** `main` çıkışta standart çıktıyı boşaltır; herhangi bir yazma başarısızsa stderr'e nedeni ve ne yapılacağını yazar, çıkış 1. Derleyicinin tek çıktı yolu budur (`-o` yok, `--birim` ve `--arayuz` da stdout'a yazar), sekiz kip ve `--lsp` ayrı ölçülür. Kullanıcı programlarındaki `yazdir` değişmedi. **C98-019** kusur değil: okuru kapanmış boruda SIGPIPE ile bitmek (`kemgu --llvm a.kem | head`) olağan Unix davranışıdır; `tests/girdi98/acik.tsv` satırı bu davranışı sabitler.

Komutlar depo kökünde `build/kemgu` ile, örnekler `test/cli_korpus/` altındaki dosyalarla tekrarlanır. `--llvm` hata kodu ve konumu kısa biçimde yazıyor. İnsan için açıklama `--check` kipinde.

## Ek havuz · Tanı niteliği ve kiplerin eşliği

Tohum 98 ile özgün kaynak üzerindeki tek belirteçli retlerden tekrarsız 200 seçim. İlk tanıda 146 konum, 88 neden ve ikisi birlikte 64 örnekte doğru. Yalnız konum 82, yalnız neden 24, hiçbiri 30. Bu bir tanı kalitesi kestirimidir. Konumda silinen yer veya sonraki boşluk dışı bayt, yinelemede iki yazımdan birinin başlangıcı kabul edildi. Neden için `tests/girdi98/ek.py` içindeki belirteç ve kod çiftleri kullanıldı. Örneğin eksik kapatmada “ifade bekleniyor” yetersiz. Yinelemeyi söylemeyen iletiler de bu ölçütte yetersiz. Birden fazla anlama gelen bir kod doğru nedeni içeriyorsa puan alabiliyor.

Aynı 2.100 düzenlemede `--check` ve `--llvm` 2.084 birlikte ret ve 16 birlikte kabul verdi. Ret kararı ayrışmadı. Üretilen IR çalıştırılmadı.

### İlk tanısı hem yer hem neden bakımından yetersiz 30 örnek

Aşağıdaki metinler kaynak ve düzenleme karşılaştırılarak yazıldı. Numara `duzenleme.jsonl` içindeki sıfır tabanlı no alanı. Konum düzenlenmiş kaynağın satırı ve bir tabanlı bayt sütunu. Kitapta # sıra sayısı o bölümdeki çalıştırılabilir örneği gösterir.

| No | Kaynak | Konum | İlk kod | Önerilen metin |
|---:|---|---|---|---|
| 1516 | `stdlib/kesir.kem` | 96:62 | P010 | İlk kesrin geçersiz olduğu dalı kesir_gecersiz() dönüşünden sonra } ile kapatın. İkinci eğer ayrı bir denetim. |
| 1649 | `stdlib/dizi.kem` | 165:30 | P010 | m = x; ifadesinden sonra } eksik. Sonraki ayraç için döngüsünü kapatıyor. |
| 1745 | `test/ornekler/06_secimlik.kem` | 38:38 | P010 | karsila işlevi iki kez açılmış. Eşleşmeden önceki ikinci { işaretini kaldırın. |
| 1488 | `stdlib/bit.kem` | 132:1 | P010 | Sağa döndürme işlevinden önceki işlev kapanmadı. Son ver ifadesinden sonra } ekleyin. |
| 1565 | `stdlib/regex.kem` | 522:5 | P010 | Artık karakter denetimini } ile bitirin. a.hatali denetimi bu koşulun dışında kalmalı. |
| 1901 | `test/ornekler/kem_os_algoritma.kem` | 1001:39 | P010 | y değerini denetleyen koşulu ver 0; sonrasında kapatın. ver 1; başarı yoluna ait. |
| 1614 | `stdlib/yigin.kem` | 45:1 | P010 | Yığını oluşturan işlevin sonunda ver y; satırından sonra } eksik. |
| 1509 | `stdlib/json.kem` | 89:41 | P101 | JsonDeger::Bos kolunu ver "null"; ifadesinden sonra } ile kapatın. |
| 1873 | `test/ornekler/03_kontrol.kem` | 33:1 | P010 | ver sonuc; satırından sonra işlevi } ile kapatın. Döngü zaten kapanmış. |
| 1782 | `test/ornekler/programlar/desen/ana.kem` | 62:5 | P010 | i sayacını artırdıktan sonra döngüyü } ile kapatın. Uzunluk denetimi döngüden sonra gelmeli. |
| 1383 | `belgeler/kitap/02-akis.md#1` | 4:45 | P010 | tutar = tutar + n; ifadesinden sonra eğer bloğunun } ayracı eksik. |
| 375 | `test/cg_korpus/cg_lambda_karsilastirma.kem` | 4:94 | P010 | ver 1; ile ver 0; arasına } ekleyin. İkinci dönüş koşulun dışına ait. |
| 428 | `test/cg_korpus/cg_kapsam_shadow.kem` | 14:9 | P110 | (v, 2) önünde işlev adı eksik. Dizi öğesini döndürmek için ver dizi_al(v, 2); yazın. |
| 1019 | `test/cg_korpus/cg_rho_sahip_kacis.kem` | 18:9 | P101 | hata(e) kolundan önce bir önceki kolu } ile kapatın. |
| 15 | `test/cg_korpus/cg_esles_tamsayi.kem` | 7:24 | P211 | Varsayılan eşleşme kolunda ver 77; sonrasına } ekleyin. |
| 893 | `test/cg_korpus/cg_nitelikli_cesit_deger.kem` | 14:37 | P211 | Renk::Mavi kolu kapanmadı. ver 12; ifadesinden sonra } ekleyin. |
| 102 | `test/cg_korpus/cg_gorev_metin.kem` | 27:120 | P220 | görev_birleştir sonucunu ekledikten sonra kolu } ile kapatın. Sonraki } eşleşmeyi bitiriyor. |
| 106 | `test/cg_korpus/cg_gorev_baslat.kem` | 4:14 | P220 | tamam deseninde açılış ayracı eksik. tamam(a) => yazın. |
| 197 | `test/cg_korpus/cg_generic_yapi.kem` | 6:5 | P101 | k yerel değişkeninin tipinden önce bildirim gerekiyor. değişken k: Kutu<tam32> yazın. |
| 1135 | `belgeler/kitap/10-hata.md#1` | 8:38 | P101 | Hata iletisi çağrısında açılış ayracı eksik. yazdir_metin(neden); yazın. |
| 2038 | `test/ornekler/kem_pointer.kem` | 52:15 | P101 | İşlev adı ve argüman birleşmiş. yazdir_tam(magic); biçiminde ayırın. |
| 522 | `test/cg_korpus/cg_ozellik_dagitim.kem` | 46:58 | P211 | koy yönteminin sonunda kendin.v = x; sonrasında } eksik. Sonraki } uygulamayı kapatıyor. |
| 240 | `test/cg_korpus/cg_kanal_omru.kem` | 20:53 | P001 | Sayaç artışından sonra iki } var. Yalnız döngüyü kapatın ve ver 0; ifadesini işlev içinde bırakın. |
| 8 | `test/cg_korpus/cg7b_karisik.kem` | 1:58 | P101 | k bağlamasının başında değişken eksik. değişken k: K = K ile başlayın. |
| 827 | `test/cg_korpus/cg_ciplak.kem` | 15:5 | P101 | İkinci tahsisin başına değişken ekleyin. değişken b: tam64 = tahsis(); yazın. |
| 632 | `test/cg_korpus/cg_yazdir_hata.kem` | 14:26 | P071 | main gövdesinde ikinci { fazladan bir blok açıyor. İkinci ayracı kaldırın. |
| 590 | `test/cg_korpus/cg_sonuc_dizi_isaretsiz.kem` | 8:104 | P122 | değer çağrısında bir fazla ( var. ver değer(b); yazın. |
| 596 | `test/cg_korpus/cg_sabitsure_kaydirma_dtam8.kem` | 20:9 | T020 | Dönüş ifadesi boş. Hesaplanan değeri döndürmek için ver sonuc; yazın. |
| 1332 | `belgeler/kitap/cozumler.md#31` | 3:17 | P122 | yazdir_tam çağrısında iç işlevden önce iki ( var. yazdir_tam(ilk(4, 9)); yazın. |
| 1472 | `stdlib/obek.kem` | 71:26 | P121 | Dizin ifadesinde ikinci [ gereksiz. Öğeyi o[i] ile okuyun. |

## C98-020 · Orta · Ayrı modüllerde tekrarlanan yol taraması

En küçük yapısal örnek `kullan sol; kullan sag;` ve iki farklı modül. Yeni yolu yüklerken önceki yolların tamamını her seferinde yeniden taramadan yakın doğrusal toplam süre bekleniyor. `modul_yukle` içindeki `kullan_gorulen` taraması yeni ve ayrı n yol için n(n−1)/2 karşılaştırma yapıyor. Bu sayı 10.000 yol için 49.995.000.

İlk seride duvar süresi üssü 1,167, ikinci seride 1,271. Aynı altı boyutta beşer tekrarlı çocuk CPU süresi medyanları 11,75, 23,23, 70,81, 106,80, 510,64 ve 1.684,59 ms verdi. Üs 1,42. `perf` örneklerinde `modul_yukle` altında süre payı %75,54, bunun içinde bölgeye ekleme de önemli. Artışın tamamını yol karşılaştırmasına yüklemek mümkün değil. Dağılım eşik çevresinde değiştiği için kısa kapı iki gerçek ithali ve tarama döngüsünün kaynak biçimini denetliyor. Bu yapısal denetim, işlev yeniden adlandırıldığında da inceleme gerektirir.
