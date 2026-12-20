# Dalga 70 ilerleme kaydı

Başlangıç 20.12.2026 05.19 TRT, görev 62248610, kod tabanı 93e31631.
Ayrı kapı `make -f tests/drivers/Makefile.drivers test-dalga70 BOLUM=<ad>`.
Seçim her bölümün önceki commit'ine göre `make test_secili TABAN=…` ile yapılır.
Sonuçlar izleyen kayıtta tamamlanır. Ara takım güncel talimata göre 10'dan sonra.

## 1. Keccak

`keccak` geçti. Boş, abc, 200 × A3 ve 200 sözde rastgele ileti,
dört işlevde hashlib, ayrıca SHA3-256 için 200 JDK 25 karşılaştırması.
C ve self aynı. Alan ayırıcı 6 → 7 değişince çalıştırma rc 1.
Köprüde ayrı abc testi var. JDK tek dosya kipinde, javac yok.

## 2. X25519

`x25519` geçti. RFC 7748 §5.2 iki örnek, 1 ve 1000 yineleme,
32 ek JDK girdisi, kısa ve sıfır girdi reddi. 121665 → 121666 rc 1.
Merdiven maske ile değiştiriyor. Bu ölçüm işlemci düzeyinde sabit süre kanıtı vermez.

## 3. Polinom işlemleri

`polinom` geçti. 12 kodlama genişliği, 1–11 bit sıkıştırma için tüm
katsayılar, Barrett ve Montgomery, ters dönüşüm ve doğrudan negasiklik
çarpım karşılaştırıldı. SHAKE öneğini uzatan sayaç 6. CBD bit kayması
rc 2, kök 17 → 18 rc 3. İki derleyici aynı sonucu üretti.

## 4. ML-KEM-768

K-PKE ve iç algoritmalar, modül ve karma denetimi, örtük ret.
`dogrula.sh tests/drivers/ag/pq_kem_test.kem` iki derleyicide geçti.
Maske sıfırlanınca bozuk kapsül deneyi rc 4. C70-001 kayıtlı.
Bölüm 1 seçimi 5 kapı rc 0.

## 5. JDK ML-KEM kâhini

`kem` iki derleyicide 100/100. JDK kapsülü KEMGU'da açıldı.
KEMGU kapsülü JDK'nın açtığı diziyle bayt bayt aynı. Aynı bozuk
kapsül için iki taraf da aynı örtük ret değerini verdi. PKCS#8 içindeki
d ve z, ek, c, K doğrudan karşılaştırıldı. Genişletilmiş dk hesabı
Python'da köklerde doğrudan değerlendirme ile yapıldı.
Tek kök z[12] ve CBD bozulunca ayrı ayrı rc 2, ret maskesi rc 7.
Bölüm 2 seçimi 4 kapı rc 0.

## 6. ML-DSA-65

Anahtar, boş bağlamlı imza ve doğrulama. 512 denemelik sınır ve tanı.
`dogrula.sh tests/drivers/ag/pq_dsa_test.kem` iki derleyicide geçti.
Kısa imza, ipucu taşması, değişik ileti, açık anahtar ve imza reddedildi.
Son karma kontrolü kaldırıldığında rc 6. Bölüm 3 seçimi 4 kapı rc 0.

## 7. JDK ML-DSA kâhini

`dsa` iki derleyicide 50 tohum × 3 ileti (0, 31, 257 bayt).
İlkinde sıfır rnd, diğerlerinde belirlenmiş rastgelelik. JDK doğrulamasından
geçen 150 imza ile tam eşitlik, KEMGU doğrulaması ve 450 ret. JDK tohumundan
genişletilmiş sk bağımsız Python dönüşümüyle karşılaştırıldı.
İmza içinde ileti yerine rnd kullanıldığında rc 5. Bölüm 4 seçimi 4 kapı rc 0.

## 8. Hibrit Gizli Hat

Dalga 66 #496 açık ve main ile çakıştığından gereken kripto, UDP,
kabuk, yardım ve test bağımlılıkları yerel 2789842d kaydından alındı.
SSH, TLS kayıt sürücüsü ve UART değişmedi. KGH1, iki ML-DSA imzası,
iki yönlü HKDF onayı, tek eş güven dosyası ve parmak izi eklendi.
Mevcut AEAD çerçevesi ve dönem yenilemesi kullanılır.
Beş Dalga 66 testi ve pq_hibrit_test iki derleyicide geçti.
Onay anahtarını tüketme kaldırıldığında rc 8. ARM çekirdek kapısı geçti.

Bölüm 5 ve 7 seçimleri 4 kapı rc 0. Bölüm 6 seçimi 4 kapı rc 2.
Koşum sırasında bölüm 8'in kılavuzu eklendiği için eski dizinle uyuşmadı.
Değişiklikler ayrılıp 8abc7bd5 tabanından yinelenince 4 kapı rc 0.

## 9. Ret koşulları

`pq_hibrit_test.kem` iki derleyicide geçti. Başka bir geçerli açık
anahtar, KGN1, değişmiş kapsül, X25519 katkısı, değiştirilmiş yerel
sırlar, transkript, imza, onay ve tüketilmiş aday reddedildi.
Yalıtılmış kopyada onay karşılaştırması kaldırıldığında rc 25.

## 10. İki QEMU ve JDK

`python3 -Bu tests/drivers/d70/iki.py build/kemgu` ve aynı komut
`build/codegen` ile geçti. x86_64 → ARM64, QEMU TCG, socketpair.
İki diskten güven kaydı, alıcıdan 7 bayt ve 1048576 bayt okundu.
1025 çerçeve sonunda iki uçta ret yok. `jdk` kapısı aynı JDK eşine
iki derleyiciden eşit selam ve imza verdi, karşılıklı onaylar ve kök
karmaları eşit. Java HKDF etiketi değiştiğinde KEMGU rc 4.
Bölüm 8 seçimi 15 kapı rc 2, C70-002 yüzünden ARM ağ kapısı.
Bölüm 9 seçimi 4 kapı rc 0.

## Ara tam takım 10

8. bölüm tekrarı (f0be687c tabanı) 15 kapı rc 0. 10. bölüm
20a02b63 tabanından 6 kapı rc 0. Kökteki kripto kapısına Dalga 70
kâhini eklendikten sonra cbf30a2c üzerinde
`make -j10 --output-sync=target test_tumu_olcum` çalıştı.
05.53.21 sıraya giriş, 06.03.30 ilk zaman kaydı, 06.28.29 bitiş.
267 kapı, 24 dk 59 sn, rc 0. Yeni geçici dizin 0.
Bütçe uyarıları ARM ağ 460,678 sn, x86 boru 360,805 sn, çekirdek
önbelleği 187,121 sn. Tavanlar aynı. 18 ATLANDI satırının 12'si
artımlı derleyici sayacı, biri açıklama, beşi düşük RAM'de üst
bellek deneyi. Yeni kâhinlerde atlama yok.

## 11. Ölçüm ve kaynak denetimi

İki derleyiciyle x86 TCG, ARM TCG ve ARM KVM üzerinde 36 süre ölçüldü.
`olcum.py`, `yigin.py` ve `yapi.py` geçti. Tablolar ve dinamik yığın
sınırı belgeler/Gizli_Hat.md içinde. Örtük ret seçimine koşul ekleme
kaynak kapısında rc 1. ExpandS sabit taramaya geçti. İmza ipuçları
yalnız kabulden sonra paketleniyor. JDK ayrıca KEMGU'nun gerçekten
gönderdiği kapsülleri açıp imzaları doğruluyor. Fiziksel deney
yapılmadı, plan g6_dalga70_sinama.md dosyasında.

## Ek 1. SLH-DSA-SHAKE-128s

JDK 25 Signature listesinde SLH sağlayıcısı yok. FIPS 205 doğrulayıcısı
ve test için Python'da ayrı ağaç kuran imzalayıcı eklendi.
`BOLUM=slh` C/self geçti. Bir imza, beş konumda bozma, kısa imza ve
ileti değişikliği. WOTS sağlama toplamı mutasyonu rc 1.
Bu yerel öz-tutarlılık sınamasıdır. Resmî vektör kullanılmadı.

## Ek 2. Diğer parametreler

`BOLUM="kem1024 dsa87"` iki derleyicide geçti. 100 ML-KEM-1024
ve 50 × 3 ML-DSA-87 için aynı JDK gidiş dönüşü, genişletilmiş
özel anahtarların ayrı hesabı ve olumsuz testler kullanıldı.
du 11 → 10 değişimi rc 4, tau 60 → 59 değişimi rc 5.
Gizli Hat kipinin parametreleri 768 ve 65 olarak kaldı.

## 12. Teslim

11. bölüm cbf30a2c tabanından 6, ek 1 22684828 tabanından 6,
ek 2 6e28377b tabanından 5 kapı seçti. Üçü de rc 0.
`make -f tests/drivers/Makefile.drivers test-dalga70` dokuz sınamayı
iki derleyiciyle geçti. Aynı dosyadan `qemu-dalga70` ve `lint` rc 0.
İki QEMU çifti de 7 ve 1048576 baytı alıcı diskinde doğruladı.
`git fetch origin main` sonrası `git merge origin/main` zaten güncel
(2307d043). Görev dosyası 62248610 ile aynı. O kayda göre 59,
origin/main'e göre Dalga 68 dahil 88 yol, kapsam dışı 0.
`git diff --check origin/main...HEAD` temiz.

## Son tam takım

d4d95d6a üzerinde `make -j10 --output-sync=target test_tumu_olcum`
06.34.56–06.56.02 TRT, raporda 21 dk 05 sn, 266 kapı, rc 0.
Başlangıç ve bitişte geçici dizin 0. Ara takıma göre yalnız
`calistir_uart_merhaba_bare_metal` eksik. Ara takımın oluşturduğu
build/kernel.elf günceldi (06.03.30). Bu hedef ayrıca çalıştı, rc 0.
Dalga 70 kâhinlerinin tamamı geçti. Ara takımla aynı 18 ATLANDI
satırı görüldü. Beş düşük RAM denemesinde üst bellek sınanmadı.

Bütçe uyarıları ARM ağ 424,610 sn, x86 boru 325,257 sn ve çekirdek
önbelleği 173,800 sn. Ek parametre kümelerini de çalıştıran kripto
kapısı 48,920 sn, geçmiş ortanca 27,343 sn, 1,79 kat. Tavanlar
değiştirilmedi. İki tam takım tamamlandı. Sonraki onay entegrasyon
betiğine ait.

12. bölümün teslim notu için `make test_secili TABAN=d4d95d6a`
2 kapı seçti, rc 0. Belge kapısı 9/9, x86 BELGE15 6 kaynak ve
173 komut. Son sürücü lint denetimi uyarısız geçti.

### Teslim sırasında main güncellemesi

06.58.07 TRT'de #498 main'e birleşti. 7da72351, son tam takımdan
sonra c619a4e4 ile alındı. Tek çakışma üretilen kapı haritasındaydı.
`python3 -B tools/kapi/yuzey_haritasi.py --yaz` ile yeniden üretildi.
Son fark 60 dosya (değişmemiş görev kaydı dahil), kapsam dışı 0.
Makefile değişikliği nedeniyle 98a03913 tabanından seçici tam takım
önerdi. İki takım kuralı gereği üçüncü takım çalıştırılmadı.

Doğrudan sekiz kapı rc 0. `calistir_bm_x86_dayaniklilik` iki
derleyicide 2000 komut ve fsck, ayrıca `calistir_kapi_secici`,
`calistir_kapi_yuzey`, `calistir_bm_x86_uefi_pc`, `calistir_bm_x86_log`,
`calistir_belge_kapisi`, `calistir_bm_x86_belge15` ve
`calistir_kripto_kosum`. Kripto kaynakları son takım ile aynı.
