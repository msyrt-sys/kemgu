- x86_64 üzerinde 16 MiB SSH için komut/bayt alışta 2287’den 361’e, gönderimde 2210’dan 376’ya indi.
- ARM64 üzerinde TLS AES-GCM gönderimi 1735’ten 207’ye, x86_64 üzerinde 2280’den 261’e indi.
- Dört bloklu AES ile geniş GHASH iki mimaride aynı vektörleri geçti. Poly1305 zaten geniş çarpım kullanıyordu.
- Düz TCP gönderiminde %3,6 daha az komut ölçtüm. Alış farkı %3 eşiğinin altında kaldı.
- TCP bağ kopyası kapsam dışındaki x86 kabuğunda kaldı. Mevcut gecikmeli ACK ve pencere ölçekleme davranışlarını sınadım.

# Dalga 227 şifreli ağ aktarımı

## 1. Konuk ölçümü

Taban `c80b60498`. Üretim değişiklikleri öncesinde ve üçüncü turun sonunda aynı
[ölçüm programını](../../tests/ag227/olc227.py) koştum. QEMU TCG, tek vCPU,
KVM kapalı. Dalga 207 sayacı, başlangıç ve bitiş işaretleri arasındaki çekirdek ve
kullanıcı komutlarını ayrı sayıyor. Toplamı 2048 veri baytına böldüm. Araya giren
kesmeler de sayılıyor. Aşağıdaki değerlerde küçük oynamalar bundan kaynaklanabilir.
Tablo, son beş yanıt denetimini eklemeden önceki eş ölçümlere dayanıyor.
Son denetimlerle iki mimaride de bütün tavanlar yeniden sınandı.

| İşlem (komut/bayt) | ARM64 önce | ARM64 sonra | x86_64 önce | x86_64 sonra |
|---|---:|---:|---:|---:|
| AES-128 tek blok × 128 | 1392,32 | 283,19 | 1885,88 | 422,86 |
| CTR, 128 ayrı SSH başlığı | 1554,17 | 362,94 | 2053,63 | 509,74 |
| Genel AES-128-GCM | 1625,23 | 498,04 | 2170,67 | 684,90 |
| Poly1305 | 5,23 | 5,54 | 8,35 | 7,68 |
| ChaCha20-Poly1305 | 41,65 | 41,65 | 46,47 | 47,14 |
| SSH gönder | 1658,54 | 294,88 | 2182,78 | 359,19 |
| SSH al | 1784,47 | 301,88 | 2295,87 | 363,42 |
| TLS AES-GCM gönder | 1735,10 | 207,46 | 2279,74 | 260,83 |
| TLS AES-GCM al | 1694,26 | 207,10 | 2243,50 | 260,76 |
| TLS ChaCha20 gönder | 141,66 | 100,89 | 140,12 | 103,26 |
| TLS ChaCha20 al | 96,51 | 96,46 | 100,47 | 100,47 |

CTR başlık kesitini, SSH ise AES-CTR ve HMAC-SHA256 işlemlerini içeriyor.
SSH ve TLS yönleri ölçümden önce kuruldu. Genel GCM çağrısı anahtar açılımını da
yapıyor. Bunlar ağsız kayıt ölçümleri. Soketli aktarım aşağıda ayrı verildi.

### Linux karşılaştırması

ARM64 Linux CPU 15, `taskset`, OpenSSL 3.0.13, `OPENSSL_armcap=0`.
[Linux aracı](../../tests/ag227/linux.py) KEMGU için beş koşumun en kısa
süresini alıyor. Her koşumda 512 × 2048 bayt, süreç başlangıcı, ayırmalar ve
yön kurulumu var. OpenSSL için aynı CPU'da üç adet birer saniyelik
`speed -elapsed -evp … -aead -bytes 2048` koşumunun en yüksek hızı kullanıldı.
TLS satırlarında karşı taraf yalnız AEAD yapıyor. Oran OpenSSL hızının KEMGU
hızına bölümüdür. Paylaşımlı makinedeki bu değerler konuk komut sayısıyla
karşılaştırılamaz.

| Yol | KEMGU MB/sn önce → sonra | OpenSSL MB/sn önce → sonra | Oran önce → sonra |
|---|---:|---:|---:|
| AES-128-GCM | 4,75 → 33,70 | 191,49 → 199,59 | 40,30 → 5,92 |
| TLS AES-128-GCM | 4,61 → 75,47 | 191,49 → 199,59 | 41,50 → 2,64 |
| ChaCha20-Poly1305 | 222,66 → 210,97 | 723,46 → 736,43 | 3,25 → 3,49 |
| TLS ChaCha20 | 77,85 → 102,39 | 723,46 → 736,43 | 9,29 → 7,19 |

Tek başına ChaCha20-Poly1305 kodu değişmedi. Linux örneğinde hızı düştü,
konuk komut farkı %3’ün altında. Bu yola veya Poly1305'e kazanç yazmadım.

## 2. AES ve anahtar ömrü

[AES](../../drivers/blok/aes_xts.kem) yazılım yolunda 64 bitlik sekiz bit
düzlemi, 64 baytı yani dört bloğu birlikte taşır. AES-128 ve AES-256 için
Boyar–Peralta mantık devresi, sabit yer değiştirmeler ve bit işlemleri kullanılır.
Tek başlık aynı devreden geçer. SSH sayacı dört sözcüğün tamamında taşıma
hesaplar. Son grupta yalnız gerçek blok sayısı kadar artar. Anahtar çizelgesi
yön başına bir kez hazırlanır, yenilemede yeniden kurulur. CTR çizelgesi artık
88 veya 120 adet 32 bit sözcüktür. XTS'nin kendi çizelgesi değişmedi.

## 3. GHASH ve Poly1305

[TLS kayıt yolunda](../../drivers/ag/tls_gcm.kem) AES-128 anahtarı ve H
yönle birlikte saklanır ve silinir. Girdi 12 bayt nonce, beş bayt başlık,
en çok 16624 bayt içerik ve 16 bayt etikettir. 32 bit parçaların çarpımını
iki düzey Karatsuba ile birleştirip sabit kaydırmalarla indiriyorum. Alıcı
16 etiket baytının farkını biriktirir ve doğrulama başarılı olursa veriyi açar.
Genel GCM'nin bit bit GHASH yolu kapsam dışında kaldı. Poly1305 zaten 44/44/42
bit parçalarla geniş çarpım yapıyor.

Yeni AES ve GHASH hesaplarında gizli tablo indisi yok. Dal ve tur sayıları
açık boy, kip ve blok sırasına bağlı. İşlemciye özel komut eklenmedi.
Vektör ve komut sayısı denetimleri fiziksel zamanlama güvencesi sağlamaz.

## 4. TCP

[Gövde](../../drivers/ag/tcp.kem) zaten ikinci tam dilimde veya 25 ms dolunca
onay veriyor. Boşluk, yinelenen dilim ve boşluğun kapanması anında onaylanıyor.
[Yeni test](../../tests/ag227/tcp.kem.in) 1460 bayt dilimlerle 24 ve 25 ms
sınırlarını, SYN'de ölçek uygulanmamasını, iki farklı yön ölçeğini ve telde
sağlama toplamı dahil başlığı denetliyor. x86 kabuğunda gecikmeli onay açık,
alış halkası 131072 bayt ve ölçek 2. ARM tarafında `arm_ag_tcp_secenek`
gecikmeli onayı kapatıyor. Bu ayar kapsam dışındaki `runtime/kem_ag_arm.kem` içinde.

`test/ornekler/kem_os_x86_kabuk.kem` içindeki `ag_tcp_girdi` her pakette
`s: TcpBag = *p` ile okuyup `*p=s` ile geri yazıyor. Bu dosya izinli
`kem_os_*ag*` kalıbına girmiyor. Sürücü bağa zaten değişebilir başvuruyla
erişiyor. Kopyayı kaldıramadım. Önceki [Dalga 213 bulgusu](codex213_bulgular.md)
T022'yi anlatıyor. Bu kopya için yeni bir derleyici kusuru saptamadım.

Sabit TCP başlığını beş sözcükle yazdım. Zaman damgası seçeneğinin sabit
baytlarını birleştirdim. Yalnız okuma ve yazma yardımcılarıyla 4,523 / 7,515,
başlıkla birlikte 4,492 / 7,387 komut/bayt ölçtüm. Alış kazancı %3'ü
bulmadığı için okuma değişikliğini çıkardım. Kayıp ve sırasız paket sınamaları
Dalga 213 kapısında geçti.

## 5. İki yönde 16 MiB

QEMU q35 x86_64, tek vCPU, TCG, VirtIO, kısıtlı kullanıcı ağı ve yalnız
127.0.0.1 sunucusu. Her yönde 16.777.216 veri baytı. [SSH deneyi](../../tests/ag227/aktar.py)
KEX sonrasında sabit test anahtarları ile başlar. Üretimdeki `ssh_oku_ham` ve
`ssh_yaz_ham` ile her yönde 1024 adet 16384 baytlık kanal verisi taşır. Karşı uç
Python ile bağımsız şifreleme ve HMAC yapar. İki taraf da aldığı verinin
her baytını denetler. Oturum açma, anahtar değişimi ve SFTP bu ölçüme dahil
değil. Veri oluşturma ve denetleme maliyeti dahil.

| Komut/bayt | Önce | İlk tur | Son | Azalma |
|---|---:|---:|---:|---:|
| SSH al | 2287,012 | 479,546 | 361,034 | %84,2 |
| SSH gönder | 2210,045 | 402,129 | 375,766 | %83,0 |
| TCP al | 4,5493 | 4,5399 | 4,5399 | %0,2 |
| TCP gönder | 7,7022 | 7,4243 | 7,4243 | %3,6 |

Son iki turda TCP değişmedi. SHA-256 değerleri önce ve sonra aynıydı.

- SSH `76f11fbd92588f52a7717ac12b612d4ab1cd802ed5eb73c0706e5af11d5e7ffb`
- TCP `788bc765f96b207f32c2af15cc0691070e58ed4fadaf2a1ee403876d238aaec2`

## 6. Kapı ve ek turlar

[Kapı](../../tests/ag227/kapi.py) ARM64 için 11 alt ve üst sınır çiftini
denetler. Her sayacı sıfırla ve tavanın bir fazlasıyla sınar. x86_64 için
aynı programın `--pc` seçeneği vardır. [Vektörler](../../tests/ag227/vektor.py)
AES-128/256 için ilk kutuya 256 farklı bayt, SSH sayacına taşma, GCM'ye
0 ile 16624 arasında 12 farklı boy verir. 28 ayrı bozmada derlemenin başarılı
olması ve programın yalnız beklenen çıkış kodunu vermesi gerekir. Derleme hatası
başarı sayılmaz. Eski SSH, TLS ve XTS örnekleri de kapıda çalışır.

İkinci turda en pahalı üç yol genel GCM, CTR başlığı ve SSH alımıydı.
Anahtar ve tur düzlemlerini `sabitsüre` türünde tuttum. Kısa başlığı tek blok
hazırladım ve kesitleri topluca ekledim. ARM64 üzerinde bu üç değer
514/523/445'ten 498/419/319'a, x86_64 üzerinde 675/642/484'ten 686/565/376'ya
geldi. Genel GCM'nin ikinci turunda x86_64 kazancı yoktu.

Üçüncü turda genel GCM'yi de etkileyen iki aşamalı satır kaydırmayı denedim.
Her iki mimaride AES komut sayısı yükseldiği için çıkardım. CTR ve SSH için
kalıcı sözcük sayacı ve sözcük başına XOR kaldı. TLS gönderiminde ara kopyayı
kaldırdım. Son SSH ölçümünde en fazla komutu SHA-256 harcıyor.

### Yeniden çalıştırma

Depo kökünde, Dalga 207'nin Python yolları ve hazırlanmış araç zinciriyle
aşağıdaki komutları sırayla çalıştırdım. Tüm komutlar aynı bellek sınırına tabi.

```sh
export KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1
export PYTHONPATH=tests/qemu:tests/drivers/uart:tests/drivers/disk:tests/drivers/ag:tools:tools/codex:tests/hizos186:tests/onbellek197
s=/home/msyrt/sinirli.sh
$s make -j2 -f Makefile -f tests/drivers/Makefile.drivers onbellek197_pc calistir_kem_os_arm build/kdl_runtime.o build/kdl_runtime_mmio.o
$s make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_ag227
$s python3 -B tests/ag227/kapi.py --pc build/onbellek197_pc
$s python3 -B tests/ag227/linux.py 15
$s python3 -B tests/ag227/aktar.py
$s python3 -B tests/aktarim213/olc213.py --pc build/onbellek197_pc
```

## Kapanışta kalan iki hata

`calistir_kem_os_arm_ag` TCP ve HTTP aktarımından sonra bağımsız LLVM
aracının yerleşim sınırında kaldı. `calistir_chatgpt_kopru` ortak UTF-8
testindeki yerel işlev çağrısında durdu. [C227-001 ve C227-002](codex227_yamalar/README.md)
içinde küçük tekrarlar, taban karşılaştırmaları ve yama önerileri bulunuyor.
