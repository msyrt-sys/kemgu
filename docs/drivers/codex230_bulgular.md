- x86_64 VirtIO ortancasında 16 MiB alış %3,55 daha az, kısa bağlantılar %4,75 daha çok komut kullandı.
- 1400 baytlık TCP alımında ARM64 11928 → 3405, x86_64 9575 → 3250 komut/paket kullandı.
- 100.000 kesitte eski, tek ve iki tamponlu toplam eşit. 100.000 TCP başlığının her birinde tek bit bozması reddedildi.
- G672 açık. Türlü yuva deneyi daha hızlı, ancak gerçek bağ tablosunun bulunduğu kabuk kapsam dışında.
- VirtIO zaten toplu çalışıyor. ARM64 ağ testi geçti, üst kapıda [C230-001](codex230_yamalar/README.md) açık.

# Dalga 230 ağ yığını

## 1. Paket ve kayıt ölçümü

Taban `699d706f7`, görev `b778dbaed`. Tek vCPU, QEMU TCG, KVM kapalı.
[Ölçüm programı](../../tests/ag230/olc230.py) Dalga 207'nin sayaçlarını
kullanıyor. Her pencerede çekirdek ve kullanıcı toplamını ve en çok
komut çalıştıran beş simgeyi ayrı yazıyor. İçeri açılan işlevler çağıranda
sayılır. Zamanlayıcı kesmeleri de toplamda. İşlerin sırası ve miktarı sabit.
Aşağıdaki ilk üç turda da aynı kullanıcı programı çalıştı.

[İşlev başına tam döküm](codex230_komut.tsv) son imajın ayrıca alınmış
bir ölçümüdür. Her iki mimaride 12 pencerenin her birinde tüm simgelerin
toplamı çekirdek ve kullanıcı sayaçlarının toplamıyla eşleşti. 379 satır,
pencere başına bir işlevin tüm çağrılarını gösteriyor. `_y` gönderim,
`_a` alış, `tls` AES-GCM ve `cha` ChaCha20 kayıtlarını belirtir.
Sıfır o mimaride o simgeye komut yazılmadığı anlamına gelir. Kesmeler
nedeniyle bu tekrarda TCP alışına ARM64'te 639, x86_64'te 1371 ek
çekirdek komutu girdi.

| Komut/paket | ARM64 taban | 1 | 2 | Son | x86_64 taban | 1 | 2 | Son |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ARP yaz | 496 | 496 | 394 | 394 | 559 | 559 | 429 | 429 |
| ARP oku | 290 | 290 | 290 | 256 | 329 | 329 | 329 | 289 |
| UDP yaz | 5872 | 2976 | 2976 | 2316 | 5265 | 4339 | 4338 | 2142 |
| UDP oku | 5768 | 2872 | 2872 | 2212 | 5096 | 4213 | 4214 | 2018 |
| TCP yaz ve çıkar | 17352 | 14456 | 5291 | 4048 | 13256 | 12384 | 6712 | 3973 |
| TCP başlığı ve al | 11928 | 9012 | 4395 | 3405 | 9575 | 8746 | 5758 | 3250 |

[İş yükü](../../tests/ag230/olc.kem.in) ARP için 128 çerçeve,
UDP ve TCP için 32 × 1400 bayt. TCP gönderimi uygulama verisini halkaya
alıyor ve tel tamponuna çıkarıyor. Alımda sıra, onay, bayt sayısı ve
sonuçtaki 44.800 bayt doğrulanıyor. Bu yolun iki kopyası ve tam toplamı
var. Gerçek x86 soketi büyük veride zaten ayrı bir DMA yolunu kullanıyor.
Bu yüzden paket ölçümündeki kazancın tamamı uçtan uca aktarıma yansımıyor.

| Simge ve pencere, tüm çağrılar | ARM64 önce → sonra | x86_64 önce → sonra |
|---|---:|---:|
| `eth_mac`, ARP al | 19200 → 14848 | 22528 → 17408 |
| `ag_saglama`, UDP al | 181856 → 68064 | 160000 → 61472 |
| `ag_kopyala`, TCP al | 180832 → 24736 | 125472 → 25952 |
| `ag_kopyala`, TCP yaz | 361664 → 49600 | 250944 → 52032 |
| `ag_saglama`, TCP yaz | 183392 → 69600 | 161344 → 63200 |

[Dalga 227 kayıtları](../../tests/ag227/olc.kem.in) 2048 bayt, yön kurulumu
pencere dışında. SSH gönderiminde ve alımında en pahalı işlev
`sha256_bayt` (234060/294576 komut). TLS AES-GCM gönderiminde
`tls_kayit_yaz` (117468/113363), alımında ARM64 `gcm_genis` (70560),
x86_64 `aes_turlar` (95846) ilk sırada. Bu dosyalarda değişiklik yok.

| Komut/bayt | ARM64 önce → sonra | x86_64 önce → sonra |
|---|---:|---:|
| SSH yaz | 294,89 → 294,89 | 359,20 → 359,20 |
| SSH al | 300,98 → 300,98 | 363,20 → 363,20 |
| TLS AES-GCM yaz | 207,08 → 207,39 | 260,84 → 260,84 |
| TLS AES-GCM al | 207,04 → 207,04 | 260,77 → 260,77 |
| TLS ChaCha20 yaz | 100,89 → 100,89 | 103,26 → 103,93 |
| TLS ChaCha20 al | 96,46 → 96,46 | 100,47 → 100,47 |

ARM64 Linux üzerinde [yerel karşılaştırma](../../tests/ag227/linux.py),
CPU 15, taskset, beş koşumun en kısası ve OpenSSL'in üç denemesindeki
en yüksek hız. Donanım hızlandırması kapalı. TLS AES-GCM gönderimi
71,70 MB/sn, OpenSSL AEAD 200,60 MB/sn (2,80 kat). ChaCha20 için
93,74 ve 667,39 MB/sn (7,12 kat). OpenSSL yalnız AEAD çalıştırıyor.
Bu oranlar konuk komut sayısı veya tam TLS oturumu ölçüsü değildir.

## 2. G672 ve bağ tablosu

Kapsamdaki `test/ornekler/kem_os_*ag*`, `test/ornekler/kem_os_x86_ks_ag*`
ve `runtime/mimari/arm64/kem_ag*` bu tabanda hiçbir dosya seçmiyor.
[Gerçek giriş](../../test/ornekler/kem_os_x86_kabuk.kem) IPv4 için
`ag_tcp_girdi` içinde `s: TcpBag = *p` ile okuyor, sonunda `*p=s` yazıyor.
`ag_tcp_adim` gönderim hatasında önceki duruma dönmek için ayrıca kopya
tutuyor. İki yolu da değiştirmedim. ARM tarafında `runtime/kem_ag_arm.kem`
ve `runtime/mimari/arm64/kem_vfs_hw.kem` de izinli alan dışında.

[Yuva deneyi](../../tests/ag230/yuva.kem.in) bir yapının alanındaki
`TcpBag` üzerinde 256 adet 16 baytlık dilimi iki şekilde işliyor. Gerçek
`tcp_al` çağrısı, pencere, sıra ve dolu halka sonucu aynı. İlk ölçümde
alanı yerel değişkene alıp geri yazma ve doğrudan alana başvurma
ARM64'te sırasıyla 524 ve 333, x86_64'te 591 ve 352 komut/dilim tuttu.
Son sürümde aynı çiftler 535 → 342 ve 592 → 365 oldu. Deney, ham adresli
gerçek tablonun maliyetini ortadan kaldırmıyor.

Aşağıdaki küçük denemede `build/codegen --llvm` T022 döndürdü. Doğrudan
`artir(p)` T001, `artir(p olarak &değişken Bag)` E002 verdi. Önceki
dalgalarda belgelenen dil kısıtı tekrarlandı. Yeni bir derleyici hatası
gözlemedim.

```kemgu
yapı Bag { n: tam32; }
işlev artir(s: &değişken Bag) { s.n=s.n+1; }
işlev dene(p: *Bag) {
    güvensiz { artir(&değişken *p); }
}
işlev main() -> tam32 { ver 0; }
```

## 3. Sağlama toplamı ve bellek sınırı

[Bayt işlemleri](../../drivers/ag/bayt.kem) gerçek hücre boyu bir olan
dizide dört sekizli grubu tek vektörde okur. Üst ve alt baytlar ayrı
toplanır. İki ara toplam da en çok 16 × 255 = 4080. En büyük pozitif
tam32 boy ve 32 bitlik ilk toplamda bile birikim 2^47 altında kalır.
Son 0–31 baytta önceki çiftli döngü ve tek üst bayt kuralı geçerlidir.
Geniş hücreli ve diğer gösterimlerin toplam yolu değişmedi.

`ag_saglama_iki` birinci parçanın uzunluğu tekse ikinci parçanın
katlanmış sonucunun baytlarını yer değiştirir. İki parçayı da kendi
dizisinin sınırıyla denetler. [64 farklı bölme](../../tests/ag230/bol.kem.in)
için 1400 baytı önce birleştirmek yerine iki toplamı kullanmak ARM64'te
3075 → 2291, x86_64'te 2937 → 2125 komut tuttu. Yeni yardımcı henüz
çekirdek çağrısına bağlanmadı.

Sürücüde ek kalıcı bellek ve paket başına yeni tahsis sıfır. En büyük
geçici vektör 64 bayt. Sağlama vektörü 32 bayt. Yığın çerçevesinin tam
boyu derleyiciye bağlı. Gerçek x86 bağ yuvası 1.052.672 bayt, 8 veya 32
yuva (en çok 33.685.504 bayt), veri halkaları yön başına 131.072 öğe.
Değişiklik halka boyunu artırmıyor. Ölçüm süreçleri alt süreçleriyle
birlikte sinirli.sh kapsamında 8 GiB ve sıfır takas sınırıyla çalıştı.

## 4. VirtIO halkası

[Ölçüm](../../tests/ag230/aktar230.py) gerçek konuğun sayaçlarını iki
QMP okuması arasında karşılaştırır. İlk tabanda 28.025 RX ve 16.916 TX
için 183 RX ve 4064 TX bildirimi vardı. Alıcı hazır iadeleri bir halka
bütçesi içinde yayımlıyor, ardından NO_NOTIFY denetliyor. Gönderim
grubu dolunca veya TCP turu bitince bekleyenleri yayımlıyor. Sıfır
alım bildirimi geçerli. Boş TX, her paket için bir bildirim veya
düşen paket kabul edilmiyor.

Geçici UEFI imajında TX dizinini yayımlayıp ikinci bariyerden sonra
used.flags içindeki NO_NOTIFY bitini de denedim. Bit bir ise bekleyen
sayısını temizleyip zili atladım. 16.917 gönderimde 3988 bildirim.
Aynı sürücünün bu deneme olmadan ölçümü 16.917 gönderimde 4065.
Fark %1,89. Sağlama değişikliğinin tek başına olduğu imaja karşı
alım 4,5286 → 4,5295, gönderim 7,3921 → 7,3922. Deneyi tutmadım.

## 5. Uçtan uca aktarım

x86_64 q35, VirtIO, tek vCPU TCG ve kısıtlı QEMU kullanıcı ağı. Sunucu
yalnız 127.0.0.1 üzerinde. [Dalga 213 karşı ucu](../../tests/aktarim213/olc213.py)
16 tek baytlık yankı, her yönde 16.777.216 bayt ve her biri yeni TCP
bağlantısında 1000 tek baytlık istek/yanıt çalıştırıyor. Konuk her sözcüğü,
karşı uç bütün içeriği denetliyor. Veri SHA-256 özeti
`788bc765f96b207f32c2af15cc0691070e58ed4fadaf2a1ee403876d238aaec2`.
Okuma ve yazma sütunları komut/bayt, yankı ve kısa bağ ise yön başına
komut. Tek bir isteğin iki yönü için kısa bağ sütunu ikiyle çarpılır.

| İmaj | Al | Yaz | Yankı | Kısa bağ |
|---|---:|---:|---:|---:|
| Taban | 4,5401 | 7,4243 | 8854 | 62883 |
| İlk sağlama | 4,5286 | 7,3921 | 8825 | 61134 |
| Üçüncü tur | 4,4186 | 7,3250 | 8755 | 61726 |
| TCP başlığı dahil | 4,3802 | 7,2824 | 8727 | 65870 |
| Linux, kayıtlı | 4,10 | 9,26 | 18320 | 92559 |

İlk taban ve son ölçüme aynı ELF'lerle iki çift daha ekledim. İkinci
çiftte son imaj önce çalıştı. Taban ve son çekirdek SHA-256 önekleri
`95df31dc0aa2` ve `08dafbeb3da7`. Altı koşumda da düşen paket yok ve
veri özeti aynı. Ara denemeler ortancaya girmedi.

| İmaj | Al | Yaz | Yankı | Kısa bağ |
|---|---:|---:|---:|---:|
| Taban tekrar 1 | 4,5439 | 7,5561 | 9393 | 69836 |
| Son tekrar 1 | 4,3810 | 7,3558 | 8728 | 69774 |
| Son tekrar 2 | 4,3824 | 7,2879 | 8833 | 64200 |
| Taban tekrar 2 | 4,5423 | 7,4143 | 9054 | 60692 |
| Taban ortancası | 4,5423 | 7,4243 | 9054 | 62883 |
| Son ortancası | 4,3810 | 7,2879 | 8728 | 65870 |
| Komut değişimi | −%3,55 | −%1,84 | −%3,61 | +%4,75 |

Alışta son imajın en yüksek değeri bile tabanın en düşüğünden %3'ten
fazla aşağıda. Gönderimdeki fark %3 eşiğinin altında. Kısa bağlantılarda
ortanca **geriledi**. İki yön birlikte 125.767 → 131.740 komut/istek.
Dağılımlar örtüşüyor. 1000 kısa bağ boyunca `ag_tcp_girdi` her taban
koşumunda 10.074.500, son imajda 9.999.500 komut kullandı. Buna karşılık
`ag_tcp_adim` tabanda 29,64–37,58 milyon, son imajda 32,90–37,70 milyon
arasında değişti. Üç çiftle gerilemenin nedenini ayıramadım.

Bu çalışma ağacının `build/` dizininde x86 Linux imajı yoktu. Ağdan
imaj indirmedim. İlk tablonun son satırı [Dalga 213 ölçümü](codex213_bulgular.md).
Son ortancanın bu tarihsel Linux değerine oranı sırayla 1,069 / 0,787 /
0,476 / 0,712. Aynı koşumda yeni Linux ölçümü veya ARM64 Linux konuk
oranı elde edilmedi.

## 6. Kapı ve ek turlar

[Kapı](../../tests/ag230/kapi.py) ARM64'te altı paket penceresini, yuva
ve bölünmüş tampon karşılaştırmalarını denetler. Sıfır, tavanın bir fazlası,
eksik küme ve iki karşılaştırmada sıfır veya eşit maliyet olmak üzere
17 sayaç bozması var. `--pc` ikinci mimariyi ve gerçek kısa VirtIO
aktarımıyla dört bildirim sayacı bozmasını ekler. TLS ve SSH tavanları
`calistir_ag227` içinde korunuyor.

[Eşlik](../../tests/ag230/eslik.py) sabit tohum ve geri dönüş kodlarıyla
çalışıyor. 100.000 kesitte tek ve iki tamponlu toplamı eski çiftli yöntemle
karşılaştırıp kopyalanan her baytı denetliyor. Ayrıca [100.000 TCP
başlığında](../../tests/ag230/baslik.kem.in) eski alan okuması, gönderilen
değerler ve yeni çözümleme eşit olmalı. Ardından her başlığın pencere
alanında bir bit değiştirilince -2 bekleniyor. Konak denetimine ek olarak
`--eslik` ile aynı iki gövdeyi ARM64 ve
x86_64 kullanıcı ELF'lerinde de çalıştırdım. Her iki konukta hem başlık
hem tampon deneyi 100.000 örnekle geçti. Üretim gövdelerinin ayrı
kopyalarında şu bozmalar derlendi ve beklenen kodu verdi.

| Bozma | Çıkış |
|---|---|
| Yerinde alımı kaldır | 41 |
| MAC üst sözcük yazımı, son bayt okuması | 51, 52 |
| TCP boy, port, bayrak, pencere | 60, 61, 62, 62 |
| İleri örtüşme, hedef kayması, ağ sırası | 36, 35, 38 |
| Toplam şeridi, tek sınır, iki kez ön ek | 33, 34, 34 |
| İlk değer tavanı, ikinci aralık hatası | 30, 31 |

Mevcut `tcp_kayip_test`, `tcp_sack_test`, `tcp_akis196_test`,
`tcp_secenek_test` ve `tcp_test` köprüde geçti. Dalga 213 ayrıca E1000
kayıp ve sıra deneyinde içeriği doğruladı. Dalga 105'te 16 açık akışın
biri yarıda kapanırken diğer 15 yanıt doğru geldi.

İkinci turda TCP halkası kopyası, alan okuması ve Ethernet yazımı öne çıktı.
Sıkışık kopyayı önce 32 bayta çıkardım. Hedef kaynak içinde ilerideyse
sonraki okuma daha önce yazılan baytı görmeli. Bu örtüşme için eski döngü
korundu. 16 bitlik okuyucuyu değiştirme ve MAC'i iki ortak okuyucu ile
çözme denemeleri yeterli kazanç vermedi. [MAC yazımı](../../drivers/ag/eth.kem)
dört ve iki baytlık iki işlemle tamamlanıyor.

Üçüncü turda toplam, kopya ve MAC okumasını yeniden ölçtüm. 32 bayt
toplama ve 64 bayt kopya iki mimaride de daha az komut kullandı. Küçük
kopyalarda örtüşme hesabını atladım. Altı baytlık MAC okumasında
döngüyü açtım. İki vektörlü MAC okuma ARM64'te gerilediği için kaldırıldı.
Son olarak [TCP](../../drivers/ag/tcp.kem) sabit alanlarında iki port
birlikte, başlık boyu, bayrak ve pencere birlikte okunuyor. Bu işlemde
önce en az 20 bayt bulunması koşulu, sağlama ve seçenek denetimleri
korundu. İlk sekizli toplam denemesi x86_64 UDP alışını 5096'dan 5446'ya
yükseltmişti. İki 32 bit okumalı genel yardımcı daha da pahalıydı.
İkisi de çıkarıldı.

### Yeniden çalıştırma

Depo kökünde hazırlanmış araç zinciriyle aşağıdaki adımlar sıralı çalışır.
`D84_ARM_HAZIR=1` yalnız aynı kaynaklardan ARM imajı üretildikten sonra
kullanılır.

```sh
export KEMGU_HIZLANDIRICI=tcg KEMGU_ARM_HIZ=tcg KEMGU_ELF_ONBELLEK=1
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/hizos186:tests/onbellek197
s=/home/msyrt/sinirli.sh
$s make -j2 -f Makefile -f tests/drivers/Makefile.drivers onbellek197_pc calistir_kem_os_arm build/kdl_runtime.o build/kdl_runtime_mmio.o
$s make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 calistir_ag230
$s python3 -B tests/ag230/kapi.py --pc
OLC_N=65536 $s python3 -B tests/ag230/olc230.py --kayit
$s python3 -B tests/ag230/olc230.py --eslik
$s python3 -B tests/ag230/olc230.py --yuva --bol
$s python3 -B tests/ag230/aktar230.py
$s python3 -B tests/ag227/linux.py 15
```

[Kapanış sonuçları](../../otomasyon/chatgpt/codex230_ilerleme.md)
