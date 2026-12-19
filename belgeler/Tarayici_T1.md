# Okuyucu T1

Bu aşama bayt dizisinden belge ve stil üretir. Ağ erişimi, JavaScript,
çizim ve yazı tipi yükleme yoktur. Kaynaklar
[test/kullanici/tarayici](../test/kullanici/tarayici) altındadır.

## Veri akışı

1. `kaynak.kem` önce bayt bütçesini uygular. Ortak UTF-8 çözücü
   bozuk baytta bir adım ilerler. Bozuk bayt ve NUL, U+FFFD olur.
2. `html.tara` veri, etiket, öznitelik, yorum ve DOCTYPE durumlarını
   ayırır. title ve textarea içinde yalnız uygun kapanış etiketi
   ve karakter başvuruları özeldir. script ve style gövdeleri
   atlanır. CSS ayrıca verilmelidir. Yorumlar ve DOCTYPE saklanmaz.
3. `dom.belge` doğrudan bayt alır. Belirteçleri saklayan çağıran
   `dom.kur` kullanabilir. 0 html, 1 head, 2 body. Diğer düğümler
   karşılaşma sırasındadır. `ust` ebeveyn indisi, `kat` derinliktir.
   `dokum.dokum` önce head, sonra body alt ağacını verir.
   Örneğin `<p>A` için satırlar aşağıdadır.

   ```text
   0<html>
   1<head>
   1<body>
   2<p>
   3[A]
   ```

4. `css.css` kural listesini üretir. Tür, evrensel seçici, sınıf,
   kimlik, [öznitelik], çocuk ve torun desteklenir. `sec.ozgulluk`
   sağdan sola gider. Kimlik, sınıf/öznitelik ve tür ağırlıkları
   10000, 100 ve 1. Seçici boyu basamak taşmasını engeller.
   Eşitlikte son geçerli bildirim kazanır.
5. `stil.hesapla` her düğüme aynı indiste bir stil verir. Önce kalıtım
   ve okuyucu varsayılanları, sonra yazar kuralları uygulanır.
   `stil_dokumu` alanları sırayla display, color, background-color,
   font-size, font-weight, font-style, text-align, margin, padding,
   border-width, width, white-space ve list-style-type. Renk, üç
   yazı özelliği, hizalama, boşluk ve liste imi kalıtılır.
   Yüzde yazı boyu üst öğeden tam piksele aşağı yuvarlanır.

## Kaynak sınırları

Tek kaynak [sinir.kem](../test/kullanici/tarayici/sinir.kem).
Her iki girdi için ayrı bütçe vardır. Kırpma veya reddetme `tani`
sayacını artırır. Tanınmayan CSS özellikleri `bilinmeyen` içinde
sayılır. Çağıran kısmi belgeyi gösterip göstermemeye karar verir.

| Sabit | Sınır | Birim |
|---|---:|---|
| BAYT | 65536 | Girdi baytı |
| AD | 64 | Ad kod noktası |
| ALAN | 512 | HTML değerinde kod noktası, CSS değerinde bayt |
| NITELIK | 16 | Etiket başına öznitelik |
| BELIRTEC | 4096 | HTML belirteci |
| DUGUM | 2048 | Örtük kökler dahil düğüm |
| DERINLIK | 48 | Kökten uzaklık |
| BICIM | 8 | Bir kapanışta yeniden açılan biçim |
| CSS_SOZ | 8192 | CSS belirteci |
| KURAL | 128 | Virgül ayrımından sonra kural |
| BILDIRIM | 32 | Kural başına bildirim |
| SECICI | 32 | Seçici belirteci |
| ESLEME | 256 | Bir zincirde düğüm denemesi |
| OLCU | 16384 | Sayısal büyüklük |
| STIL_IS | 65536 | Yazar kuralı ve düğüm çifti |
| URL_BOY | 2048 | URL baytı |

## Bilinen eksikler

- HTML5'in tam ağaç kurucusu yoktur. Biçim listesi kapanan öğenin
  üzerindeki açık biçimlerden çıkarılır. Blokları taşıyan tam
  adoption agency ve tablo dışına içerik taşıma uygulanmaz.
  Tablo kısmı örtük tbody ve tr ile hücre/satır kapanmalarını kapsar.
  SVG, MathML, şablon kipleri ve quirks yoktur.
- 21 yaygın adlandırılmış başvuru noktalı virgülle tanınır. Sayısal
  başvurularda C1 eşlemesi yoktur. Döküm inceleme amaçlıdır.
  Alan ayırıcılarını kaçışlamaz ve HTML olarak tekrar yüklenmez.
- CSS içinde at kuralları, kaçışlar, sözde sınıflar, kardeş
  seçiciler, !important, satır içi stil, değişkenler ve işlevler
  desteklenmez. Ölçüler tamsayı px, sıfır ve belirli alanlarda yüzde.
  Renkler sınırlı adlar, #rgb ve #rrggbb. Border kısaltmasının
  yalnız genişliği saklanır. Kenar dizileri ve yüzde genişliği
  yerleşime kadar metin olarak korunur.

## Tekrar ölçme

Depo kökünde önce `make -j8 build/kemgu build/codegen build/kdl_runtime.o build/kdl_runtime_mmio.o`
çalıştırın. `make -f tests/drivers/Makefile.drivers test-dalga59`
yerel AMT taklidini, çift derleyici kapılarını ve sıfır tavanı çalıştırır.
Yalnız okuyucu için `dalga59-html dalga59-css dalga59-envanter` seçilebilir.
Kök takım aynı KEMGU testlerini ChatGPT köprüsü aracılığıyla alır.

[HTML örnekleri](../tests/drivers/tarayici/html.tsv) elle yazıldı.
Her satır WHATWG bölümünü, girdiyi ve satır sonları kaldırılmış
beklenen dökümü içerir. [Stil örnekleri](../tests/drivers/tarayici/stil_ornek.py)
son düğümün 13 alanını üretir. HTML 59001 ve CSS 59002 tohumlarıyla
10.000'er bozuk girdi denenir. Süre aşımı için dogrula.sh geçerlidir.

## Kutu ağacı

`kutu.kutular` belgeyi ve aynı sıradaki stilleri alır.
`kutu_dokumu` her görünür kutu için ebeveyn kutu indisini,
kaynak DOM indisini, türü ve genişliği yazar. Kök ebeveyni -1.
display:none tüm alt ağacı gizler. Henüz anonim blok, satır
kırma, geometri hesabı veya çizim yoktur.

## Bağlantı listesi

`baglanti.baglar` belgeyi ve HTTP(S) tabanını alır. İlk base[href]
ve her a[href] için `adres_coz` kullanılır. Sonuç DOM indisi ve
mutlak adres içerir. Kabul edilmeyen adresler tanıya eklenir.
Yol, sorgu, parça, //sunucu, nokta ve kodlanmış nokta parçaları
desteklenir. Girdi boşluksuz ASCII olmalı. Kullanıcı bilgisi,
ters bölü, IDNA ve HTTP(S) dışı şemalar desteklenmez. URL çözümü
bir bağlantı açmaz veya bağlantı izni vermez.

## Sentetik sayfa ölçümü

Spark'ta `make -f tests/drivers/Makefile.drivers dalga59-olcum`.
Her satır ayrı süreçlerde beş kez çalıştı. Süre duvar saatinin
ortancası, bellek GNU time ile en yüksek süreç RSS değeridir.
Derleme hariç, süreç açılışı ve girdi üretimi dahil. Değerler
birikimlidir. Ardışık satırların farkı bir aşamanın kesin süresini
vermez. Bu bir konak ölçümüdür.

62.720 HTML baytı, 4.614 CSS baytı, 1.795 düğüm, 64 kural,
57.536 yazar kuralı karşılaştırması.

| Son aşama | C derleyicisi (ms) | Self-host (ms) | Tepe RSS (KiB, ikisi) |
|---|---:|---:|---:|
| Girdi | 1,82 | 2,18 | 1508 |
| HTML ve DOM | 12,09 | 19,95 | 5188 |
| CSS ayrıştırma | 21,17 | 21,26 | 5668 |
| Stiller | 53,10 | 64,22 | 18308 |
