# Dalga 66 ilerleme günlüğü

Başlangıç 54121cff, aarch64, 19 Aralık 23.19. Her bölümde
önceki bölümün son commit'i üzerinden `make test_secili TABAN=…`.
Sürücü hedeflerinde `make -f tests/drivers/Makefile.drivers` kullanıldı.
1–3, 6, 10–12 ve durum sorgusunda `test-dalga66`, 4–5 ve 7–9'da
`dalga66-ilkel` çalıştı. Belge ve hibrit deneylerin kapıları ayrıca
belirtilmiştir. Saatler İstanbul yerel saatidir.

## 1. Ortak ChaCha20-Poly1305

Kütüphane çekirdeği zaten ortaktı. Sözcük dönüşümü, akış, tek kullanımlık
etiket ve AEAD tel biçimi ortak modüle taşındı. RFC 8439 §2.3–2.8,
TLS ve SSH şifre testleri iki derleyicide geçti. Sayaç +1 mutasyonu
ilk vektörü kırdı (çalıştırma rc=1).
Seçici 139 hedef, rc=0 · 23.59

## 2. HKDF ve eşitlik

RFC 5869 A.1–3 ara ve son değerleri, SHA-256 abc, farklı boy,
ilk/orta/son bayt, 8161 bayt reddi ve yapı denetimi geçti.
Fark birikimini silince çalıştırma rc=7, erken dönüş eklenince yapı rc=1.
Vektör testleri artık ağ köprüsünün otomatik listesinde.
Seçici 6 hedef, rc=0 · 00.03

## 3. Donanım rastgeleliği

İki derleyici, her biri için x86 RDSEED, RDRAND, kaynaksız ret ve
ARM cortex-a72 kaynaksız ret, virtio-rng, max RNDR. Seri raporlar
QEMU işlemci seçeneklerine göre sınandı. ARM üzerinde kaynak yokken
sıfır döndürülünce kaynaksız ret sınaması kırıldı.
Seçici 11 hedef, rc=0 · 00.12

## 4. Kalıcı imleç sözleşmesi

KGDEFTER1, iki bağımsız bölge, sürüm, kimlik, boy, CRC ve imleçler.
Kayıt öncesi ve sonrası kesinti modelini iki derleyici geçti. Kalıcı
yazma geri çağrısını atlayınca rc=3. Bu kapı disk sürücüsünü ölçmüyor.
Lint ilk çalışmada Dalga 66 görev dosyasını tanımadı. Önceki dalgalardaki
gibi envantere yalnız bu yol ve özgün 54121cff eklendi. Görev metni korunuyor.
Seçici 6 hedef, rc=0 · 00.16

## 5. Tüketim

İki yönde kullanılan alanı sıfırlama, ikinci eşitleme hatası, yüzde on
uyarısı, tam dolum ve tükenme reddi geçti. Sıfır yerine bir yazınca rc=11.
Seçici 5 hedef, rc=0 · 00.20

## 6. Defter üretimi

Python os.urandom ve x86 donanım kaynağından 1 MiB çift üretildi.
Konak FAT okuyucusu iki rolü, CRC, boy, yönler ve rastgele bölgenin
eşitliğini ölçtü. İki rolü de A yapınca biçim denetimi rc=1.
Seçici 9 hedef, rc=0 · 00.30

## 7. Çerçeve

Her iki kipte 40 bayt başlık, 16 bayt etiket, 1024 bayt yük sınırı,
ileri pencere ve tekrar reddi iki derleyicide geçti. Bir eski sıraya
izin verince tekrar sayacı testi rc=8.
Seçici 5 hedef, rc=0 · 00.34

## 8. Kip ve kimlik

Kip ve kimlik değişikliği, geçerli başka bir içerik türü ile başlığı
değiştirme ve sıra sayacının korunması geçti. Kip denetimi kaldırılınca rc=10.
Seçici 4 hedef, rc=0 · 00.38

## 9. PSK oturum türetimi

İki nonce, kimlik, yön ve 1024 çerçevelik dönemler Python HKDF
sonuçlarıyla karşılaştırıldı. 2048 çerçeve mutasyonu rc=6.
Bu birim kapısı UDP alışverişini ölçmüyor.
Seçici 5 hedef, rc=0 · 00.41

## 10. Kabuk

İki mimaride kip ve taraf seçimi, UDP alıcı ve gönderici, PSK karşı
uç doğrulaması, dosya ve sayaçlar eklendi. FAT üzerinde önce başlık,
sonra silme eşitleniyor. İki derleyicide üretim, seçim, geçersiz giriş,
kalan iki bölge ve kaynaklar sınandı. Üst sınır 65536 yapılınca x86
hatalı portta dinlemeye geçti ve QEMU denetimi rc=1 oldu.
Yeniden üretim aynı USB dizininde reddedildi. Üretici her 16 baytlık
donanım örneğinden sonra geçici alanı bırakır. Akış yanıtındaki etiket
de tam taramalı karşılaştırmadan geçer.
Seçici 14 hedef, rc=0 · 00.52

## Ara tam takım 10

`5ff3bf79` üzerinde `make -k -j10 --output-sync=target test_tumu_olcum`
20 Aralık 00.52.07–01.35.32 arasında çalıştı. 43 dk 25 sn duvar,
3 sa 34 dk 05 sn kapı toplamı. 264 kapı, 263 başarılı, rc=2.
Yeni geçici dizin 0. Günlükte 18 büyük harfli ATLANDI, harf
duyarsız 46 satır. ARM ağ, x86 boru ve çekirdek önbelleği süre
bütçelerini aştı.

Tek hata `calistir_kapi_yuzey` oldu. Üretilen belgede
`tests/drivers/gizli` satırı eksikti. `python3 tools/kapi/yuzey_haritasi.py --yaz`
sonrası `make calistir_kapi_yuzey` tek başına rc=0, 2076 .kem dosyası.
Bu dizinin seçimine yüzey denetimi de eklendi. İkinci tam takım
birleşme sonrasına ayrıldı.

## 11. İki QEMU

x86_64 e1000 ile ARM64 virtio-net birbirine yerel soket çiftiyle bağlı.
C ve self için her iki kipte farklı iletiler ve 1 MiB dosyalar FAT'ta
birebir karşılaştırıldı. Her koşuda 2054 veri çerçevesi ve akış yanıtı
konakta yeniden üretildi. PSK dönem sınırı geçildi. İki imleç 1.081.457,
kullanılan alan sıfır, kalanı özgün. Konukta alınan gövde sıfırlanınca
'GIZLI alindi' çıktısına rağmen FAT testi rc=1 oldu.
Seçici 6 hedef, rc=0 · 01.46

## 12. Ret nedenleri ve kesinti

Yalnız geçici ARM CAT kopyasında UDP okuma ve akış yanıtına örnekler
bağlandı. Kesik paket, kip, kimlik, ileri sıra, tekrar, eski konum,
bozuk etiket, tükenme sırasıyla denendi. Her adımda toplamı, son nedeni,
sekiz sayacı ve kalan iki bölgeyi seri porttan okuduk. Etiket sayacına
iki eklenince rc=1. İki ayrı diskle eşitlemenin hemen öncesi ve
sonrasında QEMU kapatılıp tekrar açıldı. FAT ve kabuk imleçleri 0 ve 37,
henüz kullanılmamış baytlar aynı. Fiziksel güç kaybı modellenmedi.
Seçici 6 hedef, rc=0 · 01.56

## 13. Eğitim belgesi

Tasarım, güven varsayımları, kayıp ve tehdit modeli, ret kodları,
disk ve tel biçimi yazıldı. İmleci geri almama uyarısını kaldırınca
belge denetimi rc=1. Gizli içeriğin çıkarılması gösterimi kapsam dışında
bırakıldı. Ayrıntı C66-004'te.
Seçici 5 hedef, rc=0 · 02.00

## 14. Teslim hazırlığı

G6 ve Spark planındaki IP ve bölüm adları örnektir. Gerçek aygıt
kullanılmadı. İleti ve dosya maliyetlerinden beklenen sayaçlar
tekrar hesaplandı. Son kalan değeri bir azaltınca belge denetimi
rc=1. Birleştirme ve son takım ek havuzdan sonra kaydedilecek.
Seçici 2 hedef, rc=0 · 02.03

## Ek 1. Hibrit konak deneyi

JDK 25 JSSE ile TLS 1.3, yalnız X25519MLKEM768, iki taraflı
sertifika ve oturumdan türetilen 48 bayt. Başka eş sertifikasıyla
iki süreç de reddetti ve dosya oluşmadı. İstemci sertifikası zorunluluğu
kaldırılınca sınama rc=1. FIPS 203 resmî vektörleri bulunmadı.
Seçici 6 hedef, rc=0 · 02.06

## Ek 2. Tek izinli durum sorgusu

Yalnız PSK, iki tarafta da açıkça onaylanan tek bir `durum` sorgusu.
Her yönde ayrı anahtar ve tür 3 çerçevesi konakta üretildi.
Genel komut çalıştırılmaz. OTP, farklı ad ve ek argüman reddedildi.
İzin kontrolünü kaldırınca ARM yanlış adla dinlemeye geçti, test rc=1.
Seçici 8 hedef, rc=0 · 02.18

## Ek 3. Defter tüketimi

Üstbilgi, gövde, parça başına 32 bayt, etiket ve akış yanıtları
ayrı sayıldı. Sınırların iki yanında ve 1 MiB için belge tablosu
denetlendi. 32 yerine 31 bayt hesaplayan mutasyon rc=1.
Seçici 6 hedef, rc=0 · 02.21

## Son tam takım

`git merge origin/main` ile `568e5250` alındı, birleşim `ae8b8cf7`.
Bu commit'te `make -f tests/drivers/Makefile.drivers lint`,
`make calistir_kapi_yuzey calistir_kapi_secici` ve
`make -j4 -f tests/drivers/Makefile.drivers test-dalga66 dalga66-hibrit`
geçti. İki tam takımdan önce geçici dizin ve Python önbellek temizliği
çalıştı.

`make -k -j10 --output-sync=target test_tumu_olcum`, 20 Aralık
02.24.53–03.11.19, rc=0. 264 kapı, 46 dk 26 sn duvar, 3 sa 51 dk
15 sn kapı toplamı. Yeni geçici dizin 0. Günlükte 18 büyük harfli
ATLANDI, harf duyarsız 46 satır. Sürücü köprüsünde kart ve 303 test
geçti. Kabuk self-host `--check` belleği 133.380 KiB, tavan 140.000 KiB.
Süre bütçesi aşan altı kapı ARM ağ, paralel ARM SMP, x86 boru, ARM SMP,
çekirdek önbelleği ve ASan oldu. Rapor 13 süre gerilemesi bildirdi.
Sınırlar değiştirilmedi. Özel olarak dışlanan eski SSH kimliği üreten
hedefleri çağırdığı için toplu `test-drivers` çalıştırılmadı.

### Koşum sırasında main güncellemesi

02.45'te main'e giren klavyesiz açılış değişikliği `c2129005`,
son tam takımdan sonra `382bc7d8` ile alındı. Eşlenmeyen
`tests/qemu/klavye16_kahin.py` kendi klavye kapısına bağlandı.
`make test_secili TABAN=ae8b8cf7` ile klavye, günlük, PCI, UEFI
ve seçici olmak üzere beş hedef rc=0. Sürücü ve hibrit kapıları
yeniden geçti. İki tam takım sınırı korundu. Birleşimden sonraki
onay takımını entegrasyon betiği çalıştıracak.

`git diff --name-only origin/main` 40 izinli yol içeriyor.
Görev dosyası `54121cff` ile, korunan sekiz işlev güncel main ile
birebir aynı. `git diff --check origin/main` ve lint geçti.

## Bölüm tabanları ve seçici sonuçları

Her satırda `make test_secili TABAN=<taban>` bölüm commit’inin ardından çalıştırıldı. Hedef sayısı seçicinin doğrudan seçtiği kümedir.

| Bölüm | Taban | Bölüm commit’i | Hedef | rc |
|---|---|---|---:|---:|
| 1 | `54121cff` | `8e90797a` | 139 | 0 |
| 2 | `eb8675f1` | `92566d2e` | 6 | 0 |
| 3 | `a495c76b` | `463e962e` | 11 | 0 |
| 4 | `9cb8077e` | `f54032a0` | 6 | 0 |
| 5 | `7e26ae9f` | `82a45406` | 5 | 0 |
| 6 | `79187f66` | `40dcb73d` | 9 | 0 |
| 7 | `926a789e` | `56022ff3` | 5 | 0 |
| 8 | `bd507e59` | `d7a48746` | 4 | 0 |
| 9 | `cab9ac20` | `19c29bcd` | 5 | 0 |
| 10 | `0b11031c` | `8f598316` | 14 | 0 |
| 11 | `2abf4da6` | `fbb7111c` | 6 | 0 |
| 12 | `a97e8ecd` | `3f80bc52` | 6 | 0 |
| 13 | `d977a0f9` | `b7c799d4` | 5 | 0 |
| 14 | `9d73ecfa` | `030fd46c` | 2 | 0 |
| Ek 1 | `673994ea` | `b4d1e950` | 6 | 0 |
| Ek 2 | `347b7ca5` | `40c30376` | 8 | 0 |
| Ek 3 | `0ccad774` | `2c9034f8` | 6 | 0 |
