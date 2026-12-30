- 1 KiB sayfa için ortanca toplam komut 407679 → 353840, azalma %13,21.
- Aynı sokette art arda sekiz istekte istek başına 192911 → 165617, azalma %14,15.
- 32 açık bağlantılı istemcide istek başına 60095 → 41832 komut, azalma %30,39.
- 1 MiB dosyada kullanıcı memcpy çağrısı 923 → 866. Toplam komut farkı %2,72 ile kazanç eşiğinin altında.
- 100000 girdide yanıt başlıkları ve bekleme kararları aynı. HTTP249 boş önbelleklerle 50,55 sn sürdü.

# Dalga 249 · HTTP sunucusu ve istemcisi

## 1. Ölçüm

Taban `99e128891`, onun öncesi `3043b446a`. [Ölçüm aracı](../../tests/http249/olc249.py)
Dalga 236'nın dosya önbellekli x86_64 çekirdeğini, tek sanal işlemciyi,
TCG ve VirtIO ağını kullanır. KVM kapalı. Diskler geçici FAT32 imajları.
QEMU kullanıcı ağı kısıtlı, konak uçları yalnız 127.0.0.1 üzerinde.
Sunucu ve istemci deneyleri ayrı ayrı açılır.

[Sunucu](../../test/kullanici/sunucu.kem) kendi tahliyeli ELF'iyle çalışır.
İlk üç satırda sayaç, konak ilk istek baytını göndermeden hemen önce
okunur. İkinci okuma, son gövde baytı doğrulanınca yapılır. İlk isteğe
kuruluşun konukta henüz tamamlanmamış bölümü girebilir. Ardışık yükte
sekiz istek tek yazımda gönderilir. İstemci satırında 32 bağlantının
kurulması ölçüm dışıdır. Sayaç, başlatma işaretinden tüm gövdelerin
geri gelmesine kadar açıktır. İki deneyin pencereleri farklıdır.

| İş | İlk üç toplam | Son üç toplam | Kullanıcı ortancası önce → sonra | memcpy ortancası önce → sonra |
|---|---|---|---:|---:|
| 1 KiB | 407679 / 414554 / 396522 | 355660 / 353740 / 353840 | 81381 → 54087 | 127 → 64 |
| 1 MiB | 10556164 / 10670469 / 10560534 | 10278059 / 10237452 / 10273360 | 2540754 → 2519408 | 923 → 866 |
| Ardışık | 192911 / 192912 / 186075 | 165617 / 165618 / 165614 | 71260 → 43965 | 126,25 → 63,25 |
| İstemci × 32 | 60251 / 58970 / 60095 | 41376 / 42937 / 41832 | 34259 → 17556 | 34 → 17 |

Toplamlar istek başına konuk komutu, en yakın tam sayıya yuvarlandı.
Yüzdeler yuvarlamadan önceki ortancalardan hesaplandı. TCG eklentisi
çevrilen blokların komutlarını ve simge girişlerini aynı sayaçta ayrı
32 bit alanlarda tutar. Kopya sayısı kullanıcı ELF'indeki `memcpy`
girişleridir. Satır içine alınan taşıma, tekil bayt yazımı, çekirdek
kopyaları ve DMA bu sayının dışında. Sayaç kopyalanan bayt sayısını
vermez. Duvar süresi yalnız kapı bütçesi içindir.

[İstemci](../../tests/http249/istemci.kem.in) dört konuk sürecinde sekizer
soket açar. 32 bağlantıyı hem QMP'deki `ag_tcp_etkin` hem konakta
kabul edilen soket sayısı doğrular. Hepsi bağlanmadan başlama işareti,
32 GET gelmeden de ilk yanıt verilmez. Üretimdeki `http_indirme_istegi`,
`kh_baslik` ve `kh_govde` çalışır. Her bağlantı 1024 baytı doğrulama
için geri gönderir, bu dönüş de maliyete dahildir. Üretim sunucusunun
sekiz istemcilik sınırı değişmedi. 32 ölçümü istemci tarafındadır.

## 2. Ayrıştırma ve üretim

[HTTP modülü](../../drivers/ag/http.kem) ilk satırdaki hedef boşluklarını
karakter denetiminde yakalar. Alan değerlerinde ilk ve son dolu bayt,
denetim karakterleri ve ASCII kararı tek taramada bulunur. Ad karşılaştırması
önce doğrulanmış uzunluğu kullanır. Saklanan ASCII değerler bir defada
kesilir. Yüksek baytlarda eski kod noktası dönüşümü korunur. Sayı, tarih ve
kodlama tercihleri kendi kurallarıyla ayrıca yorumlanır.

İstek üretiminde tek metin biriktiricisi kullanılır. İç içe birleştirmeleri
dörderli gruplama deneyi 3953 → 3933 komutta kaldı ve çıkarıldı. Tek
biriktirici ilk denemede 3533 komut kullandı. Tarih yazımı doğrulanmış
takvim alanlarından doğrudan GMT üretir. Sunucunun genel yanıt birleştirme
döngüsü görev kapsamı dışındadır.

## 3. Dosya yolu

Yüzde kodlaması veya yüksek bayt içermeyen yolda ayraçlar, yasak
karakterler, 255 bayt bileşen sınırı, sondaki nokta ve boşluk denetlenir.
Sorgu ve sondaki ayraç dışarıda bırakılarak tek kesit üretilir. Diğer
yollar eski yüzde ve UTF-8 doğrulamasından geçer. Bu adım tek başına
sayfada 91 → 78, dosyada 892 → 877 kullanıcı kopyası verdi.
1 MiB deneyinde son ortanca 10560534 → 10273360 komut. Gövde hâlâ
4096 baytlık okumalarla ilerliyor. Büyük dosyada en pahalı kullanıcı
işleri sekiz istemci kaydını tarama ve olay döngüsündeki yapı taşımaları.
Bunlar kapsam dışındaki sunucu programında kaldı.

## 4. Kalıcı bağlantı

`Connection` sözcükleri, boşluklar ve virgüller tek geçişte işlenir.
Geçersiz denetim baytında bütçe değişmez. Sözdizimi hatasında önceki
geçerli close kararı korunur. Aynı TCP bağlantısında sayfa, dosya, sekiz
ardışık sayfa, son sayfa ve EOF sınanır. İkinci bağlantıda CR ile LF
arasında durulur. TCG'de `hs_iste` girişi görülünce kalan baytlar ve
çift Host taşıyan yeni istek yollanır. Beklenti 200, 400 ve EOF.
İlk deneyde Python yanıt okuyucusunun ileri okuduğu baytlar kayboldu.
Tek tampon tüm yanıtlar boyunca açık tutularak düzeltildi.

## 5. Eski ve yeni yanıtlar

[Eşlik aracı](../../tests/http249/eslik.py) 249 tohumuyla rastgele
baytlar, kısaltmalar, alan bileşimleri ve bayt değişimleri üretir. Her
girdide iki kesim noktası seçer. İlk tamamlanan başlıkta durur.
[Konak sınaması](../../tests/http249/eslik.kem.in) üretimden `hs_iste`,
`hs_aralik_yanit` ve `hs_yanit_tur` gövdelerini alır. Konuk adresleri
yerine bayt dizisi, dosya yerine 1024 baytlık tek salt okunur sayfa
kullanır. PUT yazımı 403 ile modellenir. Karşılaştırma tam yanıt başlığı
veya bekleme işareti üzerindedir. Gövde aktarımı QEMU'da ayrıca doğrulanır.

| Sonuç | Adet |
|---|---:|
| 200 | 14086 |
| 206 | 1144 |
| 304 | 1311 |
| 400 | 58414 |
| 403 | 4623 |
| 404 | 2461 |
| 411 | 2231 |
| 416 | 1148 |
| Eksik, bekle | 14582 |

Ayraçlar dahil 9562916 bayt eşleşti. Kapı git geçmişi gerektirmeden
tabanda doğrulanan özeti kullanır. Yalnız yeni tarafta kapanış kararını
silmek 4307 fark verdi. Derleyici kusuru gözlenmedi.

## 6. Kapı ve ek turlar

[Kapı](../../tests/http249/kapi.py) 60 saniyeyi girişten geçici dizinler
silinene kadar ölçer. Make önkoşulları bunun dışındadır. Boş çekirdek
ve ELF önbellekleriyle 50,55 sn, hazır çekirdek ve yeniden derlenen
kullanıcı ELF'leriyle 23,56 sn. [Sınır programı](../../tests/http249/sinir.kem.in)
sağlamken sıfır, [31 derlenmiş bozma](../../tests/http249/boz249.py)
her biri için belirlenen hata kodunu verdi. 28 eksik, sıfır veya yüksek
sayaç örneği reddedildi. Tabanın üç koşusu da son sınırları aşar.
[İlerleme notu](../../otomasyon/chatgpt/codex249_ilerleme.md) kapı sonuçlarını içerir.

[Mikro ölçüm](../../tests/http249/mikro.py) her işlem için 32 tekrarlı
bir pencere açar. Komutlar tekrar başınadır. Pencereye giren kesme ve
ELF yerleşimi küçük farklar oluşturabilir. Tek penceredeki farklar uçtan
uca sonuca eklenmez.

| İş | Taban | İlk tur | İkinci tur | Üçüncü tur |
|---|---:|---:|---:|---:|
| İlk satır | 11022 | 4117 | 4317 | 4415 |
| Üç alan | 37073 | 13206 | 11444 | 10950 |
| Aralıklı GET yazımı | 3953 | 3490 | 3520 | 3572 |
| Düz dosya yolu | 11038 | 1664 | 1664 | 1664 |
| Tarih | 7653 | 7695 | 4097 | 4126 |
| Connection | 8783 | 4240 | 3096 | 3142 |
| URL | 23715 | 23707 | 4946 | 4375 |
| MIME | 4352 | 4352 | 4360 | 408 |

İkinci turda en pahalı üç işlem URL, alanlar ve tarihti. Doğrulanmış URL
bölümleri doğrudan kesildi. Sözcük işaretleri için metin taraması kaldırıldı
ve 256 bayt ayrı ayrı sınandı. Tarih biçim dizgisinin yorumlanması kalktı.
Üçüncü turda alan adının sınırları yeniden kullanıldı, port bir geçişte
okundu, MIME için yalnız olası uzantı konumları tarandı.

## Tekrar

Depo kökünde, sırayla çalıştırılır. Doğrudan eski sürüm karşılaştırması
için taban commit'inin yerelde bulunması gerekir.

```sh
unset PYTHONPATH
export KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1
s=/home/msyrt/sinirli.sh
$s make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_http249
$s python3 -B tests/http249/eslik.py --taban
$s python3 -B tests/onbellek197/imaj197.py build/pc249
$s python3 -B tests/http249/mikro.py build/pc249
$s python3 -B tests/http249/olc249.py build/pc249
```
