- x86_64 çekirdeğinde tam TcpBag yükleyen veya yazan işlev sayısı 20’den 8’e, ARM64’te 24’ten 22’ye indi.
- 1000 kısa istekte yön başına 61613 → 30152 komut. Dalga 230 öncesi ortanca 62883 idi.
- 1, 8 ve 32 açık bağda yankılanan paket başına TCP maliyeti 8649–78981’den 6549–6554 komuta indi.
- VirtIO 16 MiB alışta 3,9340 ve gönderimde 5,7406 komut/bayt kullandı. Kayıtlı Linux değerlerine oranı 0,9595 ve 0,6199.
- Yuva ve halka bellek sınırları korundu. Kayıp, sıra, tekrar, aygıt reddi ve iki mimaride ağ sınamaları geçti.

# Dalga 236 · TCP bağ tablosu ve kısa bağlantılar

## 1. Kopyalar

Taban `10cf87887`, görev `3f2ab6808`. [Döküm aracı](../../tests/ag236/dokum.py)
LLVM çıktısında bütün `%TcpBag` değerini taşıyan her load ve store için işlevi
ve satırı kaydeder. Aynı derlemenin ELF dosyasını `llvm-objdump -d` ile açıp
işlevin giriş adresini ve statik komut sayısını ekler. Ayrı simgesi kalmayan
işlevde adres yerine çizgi var. Derleyici yerel geçicileri silebilir.
Tablodaki sayılar IR noktalarını gösterir. Çalışan komutlar aşağıda ayrı ölçüldü.

| Çekirdek | İşlev | Volatile yükleme / yazma | Diğer yükleme / yazma |
|---|---:|---:|---:|
| [x86_64 ilk](codex236_ilk.tsv) | 20 | 43 / 17 | 37 / 36 |
| [x86_64 son](codex236_son.tsv) | 8 | 9 / 8 | 17 / 15 |
| [ARM64 ilk](codex236_arm.tsv) | 24 | 10 / 11 | 40 / 39 |
| [ARM64 son](codex236_arm_son.tsv) | 22 | 7 / 10 | 38 / 37 |

Örneğin `ag_tcp_girdi` içinde beş volatile yüklemeden biri kaldı.
`ks_tcp_oku` içindeki tam erişimlerin hepsi kalktı. `ag_tcp_adim` içinde
yerel yükleme/yazma 6/5 → 4/3 oldu. Bu işlevin statik gövdesi 1773’ten
1951 komuta çıktı. Boş yuvaları atladığı için çalışma maliyeti düştü.

## 2. Yerinde güncelleme ve hata sırası

Alan okumaları salt okunur başvuru üzerinden, tekil yazmalar doğrudan
yuva üzerinde yapılır. Soket hazır mı, bağlantı kuruldu mu, seçenekler,
yarım kapatma ve durum raporu için tüm bağı taşımak gerekmez. Kullanıcı
okumasında sahip, halka ve adres denetlenir. Sarılmış iki kısım kopyalandıktan
sonra tüketim ve gerekirse pencere ilanı yayımlanır. `tcp_rx_ilan` ortak
eşik hesabını yapar. Dolu TX ve boş RX beklerken geçici veri taşınmaz.
Geçersiz adres, kapalı yazı ucu ve EOF önceliği ayrıca sınandı.

Gönderimde uygulamanın tamamladığı halka işlemi korunur. Yankı ve veri
üretimi yalnız rx_ilk, rx_boy, tx_boy, onay ve kapat alanlarını değiştirir.
Taşıma adımı yerel değer üzerinde çalışır. Aygıt kabul ederse sıra ve
zamanlayıcı yayımlanır. Ret durumunda son başarılı taşıma durumu üzerinden
tekrar denenir. Paket çıkarmayan saat geçişleri de kaydedilir. 127/8 yolu
eşzamanlı geri çağrıdan önce durumu yazar. Bu yol başarı döndürür.
[Ret sınaması](../../tests/ag236/ret.kem.in) ilk çıkışı ve ilk zaman aşımı
tekrarını sırayla reddeder. Aynı baytın yeniden çıkmasını ve sayaçların
yalnız kabulde ilerlemesini arar.

Tam değer hâlâ kuruluşta, DNS TCP yolunda, genel soket aktarımında ve
karmaşık TCP durum geçişlerinde var. Ham göstericiden değişebilir başvuru
alma denemesi mevcut T022 kuralına takıldı. ARM64 ortak VFS değişikliklerini
alıyor. Mimariye özgü tablo `runtime/kem_ag_arm.kem` ve
`runtime/mimari/arm64/kem_vfs_hw.kem` yollarında. Görevin dosya kalıpları
bunları kapsamıyor. İki dosya da korundu.

## 3. Kısa bağlantı ve zamanlayıcı

[Çağrı ölçümü](../../tests/ag236/evre.py) 16 ayrı bağlantıda her iş için
bir TCG penceresi açar. Sayılar çağrı başına çekirdek ve kullanıcı toplamının
aritmetik ortalamasıdır. Kapama dönüşünden sonra işlenen FIN bu pencerenin
dışında. 1000 istekli uçtan uca deney ayrıca yapıldı.

| İş | İlk | Son |
|---|---:|---:|
| Kurulum | 59151 | 37199 |
| Tek bayt gönder ve al | 40665 | 15683 |
| Kapat | 8206 | 6936 |
| 1000 isteğin tümünde ag_tcp_adim, üç turun ortancası | 30667600 | 5426850 |

Yeni paket, soket işlemi veya komşu çözümü ilgili yuvanın bitini kurar.
`tcp_cikis_zamani` hemen iş için 0, yalnız dış olay için −1, diğer
durumlarda ilk vade zamanını verir. Gecikmiş ACK, tekrar, sıfır pencere,
canlılık ve kapanış süreleri korunur. En erken saat dolunca tüm yuvalar
tekrar değerlendirilir. Silinen veya ertelenen işin eski vadesi en fazla
bir erken tarama doğurur. Gönderim sırası ve kesit bütçesi korunur.

## 4. Eşzamanlı bağlar

IPv4 adresleri ve portları 32 kovadan birini seçer. Her kova aday
yuvaların bitlerini tutar. Tam dörtlü ve adres ailesi eşleşmeden paket
teslim edilmez. En düşük uygun yuva önceliklidir. Silme ve yeniden kullanımda
eski bit temizlenir. Yuva başlığında 672 ve 680 bit değeri ve kova adresi,
ilk yuvada 688 ve 696 hazır kümesi ve ilk vade, 704–959 kovalar içindir.
İlk halka 1024’te başlar. Başlangıçta 8, en çok 32 yuva, yuva başına
1052672 bayt, her yönde en çok 131072 öğe. Yeni tahsis yok.

[Çoklu ölçüm](../../tests/ag236/coklu.py) E1000 ve özel Unix soketi
üzerinden döngüsel sırayla 256 ayrı 64 baytlık veri paketi gönderir.
Her eş bir önceki yankıyı yeni veriyle onaylar. QMP ile açık bağlar ve
RX farkı okunur. İçerik, port, sıra, ACK, kapanış ve sonda sıfır açık
yuva doğrulanır. TCG sayacı her gelen veri paketi ve yankısı için
`ag_tcp_*` ve `drivers.ag.tcp.*` simgelerini toplar. Giriş ve adım bu
toplamın alt kümeleridir. Aygıt ve diğer çekirdek işleri bu sayıya dahil
değildir.

| Açık bağ | Giriş ilk → son | Adım ilk → son | TCP toplamı ilk → son |
|---:|---:|---:|---:|
| 1 | 1235 → 992 | 2941 → 1153 | 8649 → 6554 |
| 8 | 2226 → 992 | 12844 → 1148 | 21902 → 6549 |
| 32 | 5622 → 992 | 56276 → 1152 | 78981 → 6553 |

Bu yükte en yüksek ve en düşük son değer arasındaki fark %0,07.
Aynı kovada toplanan dörtlülerde aday araması ve vade taraması 32
yuvaya kadar çıkabilir. Çakışma ve 31. bit ayrı programda sınandı.

## 5. VirtIO uçtan uca

[Ölçüm](../../tests/ag236/olc236.py) [Dalga 213 sunucusunu](../../tests/aktarim213/olc213.py)
kullanır. q35, tek vCPU, TCG, KVM kapalı. Yalnız 127.0.0.1’e iletim,
kısıtlı kullanıcı ağı. Konuk önce kalıcı bağda 16 kez bir bayt gönderip
alır, ardından her yönde 16777216 bayt taşır. Sonra 1000 ayrı bağlantıda
birer baytlık istek ve yanıt gelir. Sunucu tüm dönüş verisini karşılaştırır.
Altı koşuda düşen paket yok, SHA-256 aynı
`788bc765f96b207f32c2af15cc0691070e58ed4fadaf2a1ee403876d238aaec2`.
Çekirdek ELF SHA-256 önekleri `08dafbeb3da78b21` ve `2472bd40f8e140d1`.

| Ölçüm | Alış | Gönderim | Kalıcı | Kısa |
|---|---:|---:|---:|---:|
| [230 öncesi ortanca](codex230_bulgular.md) | 4,5423 | 7,4243 | 9054 | 62883 |
| 236 taban 1 | 4,3798 | 7,2515 | 8726 | 61855 |
| 236 taban 2 | 4,3798 | 7,2797 | 8929 | 60520 |
| 236 taban 3 | 4,3818 | 7,3294 | 8929 | 61613 |
| Taban ortanca | 4,3798 | 7,2797 | 8929 | 61613 |
| Son 1 | 3,9340 | 5,7433 | 5987 | 30152 |
| Son 2 | 3,9327 | 5,7406 | 5888 | 30231 |
| Son 3 | 3,9346 | 5,7398 | 5888 | 29853 |
| Son ortanca | 3,9340 | 5,7406 | 5888 | 30152 |
| Tabana göre azalma | %10,18 | %21,14 | %34,06 | %51,06 |
| [Linux VirtIO, Dalga 213](codex213_bulgular.md) | 4,10 | 9,26 | 18320 | 92559 |
| Son / Linux | 0,9595 | 0,6199 | 0,3214 | 0,3258 |

İlk iki sütun komut/bayt. Son ikisi gidiş veya dönüş başına komut.
Çekirdek ve kullanıcı toplamı sırasıyla 32 ve 2000’e bölündü. Kısa isteğin
iki yönü birlikte 60304 komut. Aynı iş yükünün kayıtlı Linux değerleri
kullanıldı. Yerel x86 Linux imajı yoktu, dışarıdan indirilmedi.
Kısa bağlantılarda [Dalga 230](codex230_bulgular.md) son ortancası
65870 idi. Aynı ELF ile burada 61613 ölçüldüğü için değişimin yüzdesi
yerel tabandan hesaplandı. Süre ve gerçek donanım hızı karşılaştırılmadı.

## 6. Dakikalık kapı

[calistir_ag236](../../tests/ag236/kapi.py) üretim işlevlerini kullanan
altı programı önce olduğu gibi, sonra [34 tekil bozmayla](../../tests/ag236/boz236.py)
derler. Her birinin kesin çıkışı aranır. VirtIO’da 512 KiB/yön, 16 kalıcı
yankı ve sekiz kısa istek, ardından E1000’de üç bağ sayısı çalışır.
Ölçüm sınırları ilk başarılı örnekler ile son değerlerin üzerine pay
bırakır. 15 ek bozma boş, sıfır, sınır üstü ve orantısız sayaçları sınar.

| Sınama | Taban | Son, sıcak | Son, soğuk | Üst sınır |
|---|---:|---:|---:|---:|
| Alış | 4,4583 | 4,0055 | 4,0018 | 4,45 |
| Gönderim | 7,2182 | 5,7805 | 5,7805 | 6,7 |
| Kalıcı | 8728 | 6085 | 5888 | 8000 |
| Kısa | 54862 | 29767 | 30785 | 45000 |
| TCP en yüksek | 80863 | 6554 | 6541 | 8000 |
| TCP en yüksek / en düşük | 9,47 | 1,0007 | 1,0052 | 1,08 |

Taban ELF ile aynı sayaç denetimi beklenen rc=1 döndürdü. Kapı hazır
önbellekle 19,46 sn, iki boş ELF önbelleğiyle 44,92 sn sürdü. 60 sn
sınırı araç girişinden geçici dosyalar silinene dek ölçülür. Make
önkoşulları bunun dışında. Komutların toplam süresi 21 ve 46 sn.
[İlerleme notu](../../otomasyon/chatgpt/codex236_ilerleme.md) diğer
kapıların sonuçlarını içerir.

## Ek havuz

İlk turun üç ölçümünde ortanca alış 3,9990, gönderim 7,0934, kalıcı 5976,
kısa 29946 idi. Aşağıdaki simge sayıları aynı 16 MiB pencerelerindeki
tüm çağrıların toplamıdır. Deney başına tek ölçüm alındı. Son karar için
kalan değişiklikler birlikte üç kez daha ölçüldü.

| Tur ve iş | Önce → deney | Karar |
|---|---|---|
| 2 · Dolu halkada sk_veri | 6882054 → 34528 | Geçici kopyayı atla. Gönderim 5,8133 komut/bayt oldu. |
| 2 · ag_kopya_topla | alış 11801834 → 10767509, yazma 13542992 → 12610647 | 32 baytlık son sınırı bir kez hesapla. |
| 2 · Rota ve girdi | ag_tcp_paket 1393436 → 886578, ag_tcp_girdi 13598812 → 13334457 | Rota okuması kaldı. Girdide %1,94 geri alındı. |
| 3 · Sağlama döngüsünde iki adresi ilerletme | 10767509 → 10859544, 12610647 → 12772938 | İkisi de arttı, çıkarıldı. |
| 3 · IPv4 başlık ve parça çözümünü birleştirme | girdi, çözüm ve ag_be16 toplamı 17127504 → 16838889 | %1,69 geri alındı. |
| 3 · IPv4 ilk 12 baytı üç sözcükte yazma | ip4_yaz ve yaz_le16 toplamı 5998794 → 4501974 | %24,95 azaldı, kaldı. |

Son satırda ip4_yaz tek başına 1312596 → 1519848, ortak yaz_le16
4686198 → 2982126 oldu. Ortak işlevin diğer çağrıları da sayıya dahildir.
Bu satırın yüzdesi tüm aktarıma uygulanamaz. İkinci turdan son ölçüme
uçtan uca fark %3’ün altında. Kalan yüksek maliyetler TCP girdisi ve
sağlamayla birlikte veri kopyası. Yeni derleyici kusuru gözlenmedi.

## Tekrar

Depo kökünde mevcut araçlarla, tek tek çalıştırılır. Yerel Linux çekirdeği
varsa son ölçüm komutuna `--linux build/bzImage` eklenebilir.

```sh
unset PYTHONPATH
export KEMGU_HIZLANDIRICI=tcg KEMGU_ARM_HIZ=tcg KEMGU_ELF_ONBELLEK=1
s=/home/msyrt/sinirli.sh
$s make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_ag236
$s make -j1 calistir_kem_os_arm
$s python3 -B tests/onbellek197/imaj197.py build/pc236
$s python3 -B tests/ag236/dokum.py build/pc236/k.ll build/pc236/k.elf
$s python3 -B tests/ag236/dokum.py build/kem_os.ll build/kem_os.elf
$s python3 -B tests/ag236/evre.py build/pc236
$s python3 -B tests/ag236/coklu.py build/pc236
$s python3 -B tests/ag236/olc236.py build/pc236
```
