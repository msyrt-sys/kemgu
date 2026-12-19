# Dalga 59 · Spark · codex/dalga59

Başlangıç 19 Aralık 00.37 TSİ. Metindeki 10 ana maddeyi Dalga 58
gibi 17 bölüme ayırdım. Sıra SOL, WS-Man, G6 belgeleri, HTML tarama,
DOM, döküm, HTML bulanık sınama, CSS sözdizimi, seçiciler, basamaklama,
stil dökümü, CSS bulanık sınama, envanter, yük, T1 belgesi, kapsam
denetimi, ardışık teslim koşuları. Sonra üç ek. Tam takım yalnız Spark'ta, 5/10/15 sonrasında da
ayrı ölçülür. Fiziksel aygıt veya kullanıcı parolası kullanılmaz.

## 1 · SOL Digest ve nabız · 00.39

Yerel sunucu 3/3 (5,41 sn). Tür 1 ret, tür 4 Digest doğrulaması,
parçalı veri ve nabızsız zaman aşımı. Nabız aralığı 2 → 5 sn
mutasyonu veri yerine EOF üretti (rc 1). Eski amtterm ortam değişkeni
beklentisi kaldırıldı, hedef kısıtı ve gerçek soket sınaması eklendi.

## 2 · WS-Man açılış rolü ve parola kaynağı · 00.41

dalga59-g6 geçti (9+3+2). Mevcut CIM güç yolu, Get/Put/SetBootConfigRole,
SOL öncesi rol seçimi ve 0600 denetimi. UseSOL=false mutasyonu rc 1.
Parola komut satırından kaldırıldı. Sadece yerel test verisi kullanıldı.

## 3 · G6 ilk açılış ve ağ kılavuzları · 00.41

İki belgede giriş, klavye ve SOL uyarısı denetlendi. F6 → F9
mutasyonu yakalandı. Üç komutun --help çıktısı parola seçeneği içermiyor.

## 4 · HTML belirteçleri ve Unicode · 00.43

dogrula.sh html_test iki derleyicide geçti. Bozuk UTF-8, NUL, geçersiz
ve taşan sayısal başvuru, ilk öznitelik, eksik tırnak, RAWTEXT, RCDATA
ve yorumlar sınandı. 21 adın kodu Python html.unescape ile denetlendi.
Sıfır başvurusunu kabul eden mutasyon çıkış 2 verdi.

## 5 · DOM kurma ve sınırlar · 00.44

dalga59-html iki araçta geçti. Örtük elemanlar ve kapanma,
tablo, biçim onarımı, derinlik, düğüm, öznitelik sayı ve boy sınırları.
li kapanmasının kaldırılması rc 2. Tam adoption agency yok.

## Ara tam takım 5

Spark, `make -k -j10 --output-sync=target test_tumu_olcum`, f02b1d0d,
00.44–01.08. İlk koşu 24 dk 36 sn, 265 kapı, rc 2, 18 ATLANDI.
İki hata da bağlantı eksikliğiydi. Sıfır tavan kayıtlarını öne aldım
ve testleri mevcut uygulama jokerine taşıdım. calistir_kapi_yuzey
(1983 dosya), calistir_u045_tavan ve dalga59-html geçti.

Düzeltme sonrası f2d1e8e8, 01.09–01.31, 22 dk 49 sn, 264 kapı,
rc 0. 18 ATLANDI satırının 12'si artımlı derleme, beşi düşük RAM'de
üst bellek, biri Lean kapısının açıklaması. Geçici dizin 0 → 0.

## 6 · HTML ağaç dökümü · 01.33

164 ayrı elle yazılmış WHATWG örneği iki derleyicide aynı tam dökümü
verdi. Beklenen her satır derlemeden bağımsız, başında bölüm adı var.
Body dalını atlayan mutasyon ilk boş belgede rc 3.

## 7 · HTML bozuk girdi taraması · 01.33

59001 tohumu, 10.000 girdi ve 65.537 baytlık sınır aşımı.
Her iki araçta dalga59-html 4/4. Ağaç ebeveynleri, derinlik, boy ve
dış döngü adımları denetlendi. İki adım sayan mutasyon rc 1.

## 8 · CSS tarama ve kural ayrıştırma · 01.34

İki derleyicide css_test geçti. Yorum, alıntı, çoklu seçici, harf
katlama, bildirim kurtarma, bilinmeyen sayaç ve yarım blok sınandı.
Bilinmeyen sayacını donduran mutasyon rc 1.

## 9 · CSS seçici eşlemesi · 01.35

17 seçici × öğe ve metin, iki araç. Çocuk kısıtını kaldırınca div>p
yanlış eşleşti (indis 5, rc 2). Zincir geri dönüşü aynı bütçeyi kullanıyor.

## 10 · Hesaplanmış stil ve kalıtım · 01.36

dalga59-css iki araçla 3/3. Tarayıcı varsayılanları, özgüllük,
kaynak sırası, geçersiz değer, yüzde boy ve kalıtım sınandı. Eşit
özgüllükte ilk bildirimi tutan değişiklik rc 2.

## Ara tam takım 10

Spark, 8328d7a4, 01.36–01.59, 22 dk 44 sn, 264 kapı, rc 0.
Aynı ölçüm komutu, 18 ATLANDI satırı. ARM ağ 423,008 sn ve x86 boru
345,5 sn süre uyarılı. Tavan değiştirilmedi.

## 11 · Stil dökümü ve bağımsız beklentiler · 02.03

131 ayrı HTML/CSS çifti, son düğümün 13 alanı iki derleyicide
Python'da hazırlanan beklentilerle aynı. Yüzde boy hesabına bir piksel
eklenince rc 3.

## 12 · CSS bozuk girdi taraması · 02.03

59002 tohumu, 10.000 girdi. İki araçla 2,03 sn. Ayrıştırılan
kurallar ayrıca küçük DOM'a uygulanıyor. 256 kurallı girdide 129.
kuralı kabul eden mutasyon rc 5 verdi.

## 13 · T1 sıfır tavan kapısı · 02.03

Sekiz modülün hepsi envanterde sıfır. İki lexer ile doğrulandı.
kaynak.kem içine boş güvensiz blok koyunca rc 1. Bütçeler sinir.kem
içinde. Genel envanter toplamı 91 kaynak, 133 blok.

## 14 · Dört kapı ailesinde yük ölçümü · 02.05

build/d58-yuk-quv4oew6, CPU 0 ve 1, iki QEMU TCG yük konuğu,
doluluk %100. G6 15,28 sn, HTML 3,80 sn, CSS 10,72 sn, envanter
0,61 sn. Tümü geçti. Her günlükte ilk OK işaretinin silinmesi reddedildi.

## 15 · T1 kılavuzu ve sınır tutarlılığı · 02.05

15 bütçenin tamamı belge ile eşleşti. BAYT satırını 65535 yapan
mutasyon rc 1. Lint eski Dalga 43 listesinde yeni görev dosyasını
tanımadı. Teslim denetiminde değişmez başlangıç kaydı eklenecek.

## Ara tam takım 15

Spark, 94db59be, 02.05–02.28, 22 dk 41 sn, 264 kapı,
çıkış 0. Dokuz T1 köprü testi görüldü. 18 ATLANDI satırı.
Geçici dizin 0 → 0. Aynı yerel ölçüm komutu.

## 16 · Teslim kapsam denetimi · 02.28

Dalga 43 listesinde başlangıç görevi 2e17f5f8'e sabitlendi.
Bir önceki commit mutasyonu reddedildi. 42 yol, lint, diff --check
ve test-dalga59 geçti. Teslim doğrulamasının ilk kısmı bu denetim,
ikinci kısmı 17. bölümdeki iki ardışık takım.

## 17 · Ardışık tam takımlar · 03.15

Spark 343d713d. Ölçüm komutu her iki koşu öncesinde temiz başlangıçla
sırayla uygulandı. Her ikisinde 264 kapı, 18 ATLANDI satırı,
geçici dizin 0 → 0, köprüde 246 test ve 9 T1 satırı. Her günlükten
bir T1 başarı satırı kaldırılınca teslim kontrolü reddetti.

| Koşu | TSİ | Süre | Çıkış |
|---|---|---|---|
| teslim1 | 02.28–02.51 | 22 dk 42 sn | 0 |
| teslim2 | 02.51–03.14 | 22 dk 47 sn | 0 |

## Ek1 · Görünür kutu ağacı · 03.15

İki araçta yedi kutu, gizli alt ağaç, yüzde genişlik, blok/satır içi
ve gizli kök doğrulandı. Gizli ata kontrolünü atlayan mutasyon rc 1.

## Ek2 · Bağlantı listesi ve göreli URL · 03.16

İki araçla 19 URL ve base/bağlantı listesi geçti. 11 ortak örneği
urljoin ile çapraz denetledim. Üst dizine çıkışı kaldırmak rc 1.

## Ek3 · Büyük sentetik sayfanın süre ve RSS ölçümü · 03.17

dalga59-olcum, iki araç × dört kip × beş tekrar. 62.720 HTML ve
4.614 CSS baytı. Stil dahil ortanca 53,10 / 64,22 ms, tepe 18.308 KiB.
Kalıtılan rengi değiştiren mutasyon rc 3. İki TCG yük konuğuyla
dalga59-ek 3,66 sn ve dalga59-envanter 0,71 sn geçti (%100).

## Ek havuz sonrası doğrulama

Yanlış Digest yanıtının reddi, CSS bildirim ve seçici tavanları,
geri dönüş bütçesi eklendi. Bütçeyi düşürmeyen mutasyon rc 3.
G6 9+4+2 test, T1 12 köprü programı, 10 kaynak sıfır tavan,
16 belge sınırı, lint ve test-dalga59 geçti. Son yük turunda
d58-yuk-0ammn326, iki TCG konuğu ve %100 dolulukta G6 15,28 sn,
HTML 3,79 sn, CSS 10,70 sn, envanter 0,69 sn ve ekler 3,67 sn.

## Son iki tam takım

Spark, 29e80ab0, `make -k -j10 --output-sync=target test_tumu_olcum`.
Koşular sıralı ve her birinden önce geçici dizinler temizlendi.

| Koşu | TSİ | Süre | Kapı | Çıkış | Geçici dizin |
|---|---|---|---:|---:|---|
| son1 | 03.19–03.42 | 22 dk 42 sn | 264 | 0 | 0 → 0 |
| son2 | 03.42–04.04 | 22 dk 43 sn | 264 | 0 | 0 → 0 |

İki günlükte de 249 köprü testi ve 12 T1 programı ayrı ayrı doğrulandı.
Eksik işaret mutasyonu reddedildi. 18 ATLANDI satırı ara takım 5'teki
dağılımla aynı. ARM ağ ve x86 boru süre uyarıları sürüyor.
Tavan değiştirilmedi.

19 Aralık 00.37–04.05 TSİ, yaklaşık 3 sa 28 dk. 17 bölüm, üç ek,
bölüm başına en az bir olumsuz denetim. 164 HTML ve 131 stil örneği,
20.000 tohumlu girdi. 48 yolun biri 2e17f5f8'deki değişmemiş görev.
Derleyici, kök Makefile ve fiziksel aygıtlara müdahale edilmedi.
