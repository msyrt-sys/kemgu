# Dalga 180 · Eşlem, tablo, özet, akış ve matris ölçümleri

ARM64 Linux, 29 Aralık 2026. Taban `93a415e7c`.
[İlerleme ve kapı sonuçları](../../otomasyon/chatgpt/codex180_ilerleme.md)

## Yöntem

```sh
make -j2 -f Makefile -f tests/drivers/mk/180-hiz.mk calistir_hiz180 calistir_ct_bariyer
python3 -B tests/hiz180/kapi.py --derleyici build/kurucu
python3 -B tests/hiz180/kapi.py --taban 93a415e7c
python3 -B tests/hiz180/sure.py 93a415e7c
```

Üçüncü komutun 13 sayaç reddiyle bitmesi beklenir. Kapı Git geçmişi, ağ veya
ek Python paketi gerektirmez. [Deney aracı](../../tests/hiz180/kapi.py)
gerçek kütüphane kaynaklarından üretilen LLVM IR'ye yalnız ölçüm ikilisinde
sayaç ekler. Dal sayısı çalıştırılan `br` ve boy sorgularıdır. Dizi işlemleri,
bölme ve kalan, bölge açma ve sığa ayarlama ayrı sayılır. Süre eşik değildir.
Ölçüm dışındaki çıktıların tamamı denetlenir. 29 dizin, 23 kripto ve 24 matris
girdisi ile iki ayrı panik sınaması vardır.

[Süre deneyi](../../tests/hiz180/sure.py) Dalga 172'nin `tools/hiz` derleme,
işlemci sabitleme ve kullanıcı süresi ölçme yolunu kullanır. Üç örneğin en küçüğü
alındı. Hazırlık ve sonuç toplama dahil. Eşlem ve tablo için aynı komut değişiklikten
önce ve sonra çalıştırıldı. Taban parametresi ayrıca matris ve kripto kaynaklarının
iki sürümünü aynı işlemcide karşılaştırır. Paylaşımlı makinede küçük süre farkları
değişebilir. Örnekler süre iddiasını, sayaçlar ise yapılan işteki değişimi gösterir.

## 1. Eşlem ve tablo

`eslem_indeks` anahtarları ekleme sırasıyla tarar. 4, 8, 16, 24 ve 32 öğelik
denemelerden 16 seçildi. 32'ye çıkmanın kazancı her işlemde tekrarlanmadı.
İlk eşleşmede çıkış ve tek tek kuyruk taraması korunur. 128 anahtarda olmayanı
arama, sonuncuyu bulma ve sonuncuyu güncelleme için dal sayıları sırasıyla
647 → 409, 645 → 405 ve 644 → 404. Yeni testler Türkçe metin anahtarını ve
tekrarlı girdide ilk konumu da doğrular.

| İş | Önce ns | Sonra ns | Hız oranı |
|---|---:|---:|---:|
| Eşlemde yok | 65,72 | 41,14 | 1,60 |
| Eşlemde bul | 34,72 | 22,75 | 1,53 |
| Eşlemde güncelle ve oku | 34,34 | 23,17 | 1,48 |
| Tablo 64/128, yok | 2,73 | 2,25 | 1,21 |
| Tablo 64/128, güncelle | 2,68 | 2,23 | 1,20 |
| Tablo 120/127, yok | 2,82 | 2,50 | 1,13 |
| Tablo 120/127, güncelle | 2,68 | 2,34 | 1,14 |
| 128 çakışma, yok | 136,48 | 94,30 | 1,45 |
| 128 çakışma, güncelle | 148,11 | 88,92 | 1,67 |
| 127 mezar, son anahtarın önünden ara, yok | 121,76 | 72,45 | 1,68 |
| 127 mezardan sonra güncelle | 128,13 | 77,13 | 1,66 |

1,5 kat hedefi tüm satırlarda karşılanmadı. İlk denemede tek kovada güncelleme
yavaşladı. Anahtar kova aralığındaysa kalan işlemini kaldırmak bu kaybı giderdi.
Aynı çekirdekte 33.554.432 güncellemenin işlem başına süreleri yarı dolu tabloda
2,82 → 3,19 → 2,42 ns oldu. Aralık dışında hâlâ bir kalan işlemi var.
Negatif anahtarlar aynı şekilde normalleştirilir. 128 çakışmada başarısız arama,
koyma ve silme için 1418 → 1170, 1673 → 1173, 1416 → 1171 dal sayıldı.

Belgedeki `1+3K` düzeni, kapasite, karma, doğrusal adım, mezar işareti ve ilk
uygun yuvanın kullanılması korundu. Sarmayı iki ardışık aralığa ayırmak aynı
yuvaları aynı sırada en fazla K kez yoklar. 128 dolu çakışmada toplam 257 okuma
(başlık ve iki dizi), 127 mezardan sonra bulmada 131 okuma iki sürümde de aynı.
Mezarlar hâlâ birikebilir. Yerleşimi değiştirecek sıkıştırma yapılmadı.
Beş kapasitede 5120 karışık işlemin her dönüşü Python sözlüğüyle denetlendi.
`calistir_hiz172` içindeki karma işinin kendi tablosu var. Oradaki 1,72 K/C
oranı bu modülün hız oranı değildir. Dalga 175'in küme işlemleri yinelenmedi.

## 2. Özet ve akış

| İş | 4096 baytta dizi | 40960 baytta dizi | 256 KiB kullanıcı ms | Hız oranı |
|---|---:|---:|---:|---:|
| SHA-256 | 198 → 5 | 1926 → 5 | 3,364 → 1,502 | 2,24 |
| BLAKE3 | 1085 → 7 | 10985 → 7 | 5,186 → 3,133 | 1,65 |
| ChaCha20 | 129 → 2 | 1281 → 2 | 2,168 → 1,938 | 1,12 |
| Poly1305 | 517 → 7 | 5125 → 7 | 2,028 → 1,419 | 1,43 |
| SHA-384 ve SHA-512, her biri | 4 → 4 | 4 → 4 | ölçülmedi | değişmedi |

Süreler örnek başına 96 sürecin toplamının 96'ya bölümüdür. SHA-256 sabitleri ve
64 sözcük tek kez hazırlanır, yalnız son bir veya iki blok için dolgu kopyalanır.
Seçim işlevinde SHA-384 ile aynı bit eşitliği kullanılır. 40960 baytta bölge açma
42307'den 1'e indi. Tabanın 32 bitlik bit uzunluğu hesabı korundu. 512 MiB ve
üstü bu deneye dahil değildir. BLAKE3 permütasyonu iki diziyi dönüşümlü kullanır.
Ağaçta bekleyen sol çocuklar için en fazla 21 × 8 sözcük ayrılır.
ChaCha20 başlangıç durumunu, Poly1305 beş uzuv ile geniş çarpım alanını tekrar
kullanır. Genel tek blok girişleri korunur. SHA-384 ve SHA-512 zaten çalışma
dizisini blok döngüsünden önce ayırıyordu.

[Bağımsız vektör üreticisi](../../tests/hiz180/vektor.py) yalnız yerel doğrulama
içindir. SHA ailesinde Python hashlib, BLAKE3'te blake3, akış ve etikette
cryptography kullanıldı. Akışın bütün baytları SHA-256 ile karşılaştırılır.
Boş, dolgu sınırı, eksik ve tam blok, çok parçalı ağaç ve girdi bütünlüğü denetlendi.
Sabit süreli türler korundu. Eklenen indis ve dallar açık uzunluk, sabit permütasyon
ve sayaç kullanır. Üründe yeni ifşa yok. Kök yapımda eski bariyer adı bulunmadığı
için [alt hedef](../../tests/drivers/mk/180-hiz.mk) mevcut altın IR ölçücüsünü
kullanır. Açılmış dizi sabitleri ve yinelenen kurulumlar azalınca statik sarma
ve açma noktaları 141'den 71'e indi. Her noktada ARM64 CSDB ve x86_64 LFENCE
sayıları eşit (özet 38, akış 33). Kontrol örneği makine kodunda da 10 LFENCE.
Bu yapısal ölçüm bütün işlemciler için bir zamanlama kanıtı sağlamaz.

## 3. Matris

`mat_carp` yalnız tam32 alıyor. Dalga 172'deki ayrı kesirli deney zaten i-k-j
sırasındadır. Kütüphanede iki sütunluk iç çarpımı sekiz sütuna genişlettim.
Her satırda sekizli blok içinde k artarken sağ satırın bitişik sekiz öğesi okunur.
Her hücrenin k sırası, iki sözcüklü geniş toplamı ve soldan sağa taşma denetimi
aynı kaldı. Kalan sütunlar ikişer ve tek tek işlenir. Ek satır tamponu yok.

513 × 513 çarpımda iki çalışmanın ortalaması 62,916 → 47,908 ms (1,31 kat).
8 × 16 ile 16 × 16 çarpımında 3072 → 2304 okuma, 6707 → 4131 dal.
80 satırda 30720 → 23040 okuma. Tüm tam32 sonuçları ve iki girdi Python
tamsayılarıyla öğe öğe eşit. İlk üç çarpım toplamının tam64 sınırını aştığı
ve sonra sadeleştiği örnek de dahil. Sekizinci sütunda taşma ve hatalı boyut
ayrı süreçlerde beklenen panik iletisini verdi.

## 4. Bellek

[Dalga 175 ölçücüsü](../../tests/hiz175/sayac.c) her aralığın başında canlı
bölge baytını kaydeder. Tepe, aralık içinde bu düzeyin üstüne çıkılan en
büyük bayt miktarıdır. Kalan, ölçümün yapıldığı bölgedeki kullanım artışıdır.
Önceden ayrılan blokta yer varsa sıfır tepe görülebilir. Bu değer süreç RSS'i
değildir. Girdiler ve akışın çıktı dizisi aralıktan önce hazırlanır.

| İş | Tepe N önce → sonra | Tepe 10N önce → sonra | Kalan 10N önce → sonra |
|---|---:|---:|---:|
| Eşlem ve tablo işlemleri | 0 → 0 | 0 → 0 | 0 → 0 |
| Matris | 0 → 0 | 0 → 0 | 5152 → 5152 |
| SHA-256 | 196608 → 65536 | 327696 → 65536 | 64 → 448 |
| BLAKE3 | 196608 → 65536 | 786432 → 65536 | 637968 → 1120 |
| ChaCha20 | 65536 → 0 | 65536 → 0 | 96 → 192 |
| Poly1305 | 65536 → 0 | 196608 → 0 | 164144 → 432 |
| SHA-384 | 65536 → 65536 | 65536 → 65536 | 176 → 176 |
| SHA-512 | 65536 → 65536 | 65536 → 65536 | 192 → 192 |

İlk iki satırda N = 128 öğe, kriptoda N = 4096 bayt. Matrisin N'de kalan
544 baytı ve 10N'de kalan 5152 baytı tek sonuç dizisidir. SHA-256 ve ChaCha20'de
çağıranın bölgesinde biraz daha çok sabit alan kalıyor. N ile 10N arasında
altı kripto işinde de kalan bayt, dizi, büyüme, kapasite ayarlama ve bölge açma
sayısı eşit. BLAKE3 tek parçada ağaç yığınına yer ayırmaz. 128 → 1280 baytta bu
yüzden kalan alan bir kez 448 → 1120 bayta çıkar.

## 5. Tohum ve entegrasyon

Eski tohum ve güncel derleyiciyle 76 girdi ve iki panik örneği geçti. Altı
modülün taban ve son sürümünde `build/codegen --arayuz` aynı çıktıyı verdi.
Sabit nokta ve modül çifti sonuçları ilerleme notunda.

**C180-001** · `calistir_belge154` 386 örnekten birini reddetti. Dil tanımının
731. satırındaki `&&S` alıcıda açık tip argümanlı çağrıya eski tohum T044,
güncel derleyici T007 veriyor. Belge T044 bekliyor. Bu örnekte kütüphane
kullanılmıyor. [Üç satırlık örnek ve iki tanı](../../otomasyon/chatgpt/codex_bulgular.md#c180-001--çift-başvuruda-açık-tip-argümanlı-yöntem-çağrısının-tanısı)
kaydedildi. Derleyici, dil tanımı ve kabul ölçütü korundu.

**Entegrasyonda donuk tablolar yenilenmeli.** Ek olarak çalıştırılan
`calistir_altin_cikti` 4533 satırda 77 fark verdi. 62 kaynak özeti ve iki
tc227 girdisi tabanda da farklı. Dört modülden 13 yeni kaynak özeti farkı
geldi. Matris ve tablo tabanda da farklıydı. `calistir_altin_sonuc` ilk
değişen kaynak özetinde durdu. Şifre çekirdeği ve karma modülünün iki mimaride
yeni bariyer sayıları sırasıyla 33 ve 38. Donuk `test/altin/` beklentileri
dalganın kapsamı dışındadır. İki kapının beklentileri değiştirilmedi.
