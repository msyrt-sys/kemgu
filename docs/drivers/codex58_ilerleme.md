# Dalga 58 · Spark · codex/dalga58

Başlangıç 18 Aralık 2026, 18.40 (TSİ). Görev metni 12 ana madde ve 3 ek içeriyor.
17 bölüm için sıra 1, 2, 3, 4a (güç), 4b (SOL), 4c (döngü), 5, 6, 7a
(göster), 7b (masaüstü), 8, 9a (bulgular), 9b (sabit nokta), 10, 11,
12a (teslim denetimi), 12b (tam takımlar). Ek havuzdan sonra son ölçüm ve
taslak PR. Ara takım hem bu sırada 5/10/15 hem ana madde 5 ve 10 sonunda.
Dosya ve dal adlarında teslim maddesindeki 58 kullanıldı.

## 1 · İmzalı PXE

OVMF ve VirtIO ağ kartı ile iki ayrı EFI ve kabuk derlemesi. Her birinde
sağlam KEMUPD2 kabukta echo verdi, sıfır imza, imza biti ve gövde biti
reddedildi. 8/8, 8,46–11,40 sn (build/d58/pxe1.log). İmza hatasını yok
sayan koşul değişikliği kâhinde kırmızı verdi (m1.log). USB ve eski
gömülü ELF girişleri ayrı kaldı.

## 2 · OVMF geri dönüşü

Sunucu sunulmayan ağda OVMF, IPv4 sonrasında IPv6 ve HTTP girdilerini
de deniyor. İlk 120 sn'lik duvar saati denemesi bu yüzden yetersizdi.
Yalnız bu şekilde QEMU konuk saatini hızlandırdım. İki derleyici de
PXE-E16 ardından USB diski açtı ve echo yanıtı verdi (29,30 ve 29,37 sn,
usb.log). İmaj içeriğini Python okuyucusu ve fsck doğruladı.
USB'yi ilk sıraya alan mutasyon PXE denemesini atladığı için kırmızı
(m2.log).

## 3 · Doğrudan kablo şablonu

Birleşik dalga58-pxe 10/10 geçti (pxe3.log). G6_Ag_Acilis ve ayrı dnsmasq
örneği eklendi. dalga58_sablon.py 1 kabul, 3 ret. Arayüzü eth0 yapan
mutasyon interface hatası verdi. Gerçek hizmet çalıştırılmadı.

## 4 · WS-Man (4a)

dalga58_g6.py Guc 3/3. Yerel Digest sunucusu üç CIM durumunu ve
başarısız dönüşü sınadı. 0644'ü kabul eden izin maskesi mutasyonunda
test_izin kırmızı. Parola yalnız dosyadan okunuyor.

## 5 · SOL kaydı (4b)

dalga58_g6.py 6/6. Yerel soket, UTC zaman damgası, 0600, kapalı uç,
yanlış sıra, süre sınırı ve amtterm çağrısı. İlk denemede soket
yerine fileno() gerekti. Açılış denetimini kaldırma mutasyonu düzeltme
sonrasında test_eksik üzerinde kırmızı. Gerçek AMT bağlantısı yok.

## Ara tam takım 5

Spark, 18.50–19.14. Geçici dizinleri ve Python önbelleklerini temizledikten
sonra `make -k -j10 --output-sync=target test_tumu_olcum` 2 döndü
(ara5, 265 kapı, 18 ATLANDI satırı). Yüzey haritası düzeltildi.
USB ağ ve self çerçeve kapıları ayrı ayrı 3/3 geçti. Aynı koşuda
ag_saglamlik_tel'in 6023 numaralı çerçevesi USB kaydında çıktı.
Koşuma özel soketlerle birlikte iki kapı geçti (ag2.log, 8 USB senaryosu).

Tekrar ara5b, 19.20–19.43, çıkış 0, 22 dk 44 sn, 264 kapı,
18 ATLANDI satırı, geçici dizin 0 → 0. ARM ağ, boru, önbellek,
APIC ve çocuk süreç süre uyarıları. Tavanlar değiştirilmedi.

## 6 · Yayın ve yeniden başlatma (4c)

dalga58_g6.py 8/8. Gerçek derleme, geçici dizine yayın, yerel WS-Man
ve soket üzerinden SOL raporu geçti. Var olan sonuç dizini ikinci güç
isteğinden önce reddedildi. Satır sayısı denetimi kaldırılınca test_yarim
kırmızı. Anahtar ve parola yalnız geçici test verisiydi.

## 7 · Seri donanım raporu (ana madde 5)

İmzalı PXE veya PCI SOL yolunda kd_donanim_tam çıktısı dosya yazmadan
satır sayısıyla gönderiliyor. Normal USB ekran akışı aynı. dalga58-g6
ve iki OVMF kabuğu geçti (sol2.log). JSONL ve ham UART içerikleri aynı,
ilk C kaydında 6941 bayt ve 6 PCI aygıtı. Okuyucunun sürümünü 2 yapan
mutasyon 1 sürümlü kaydı çıkış 2 ile reddetti.

## Ara tam takım 5 (ana madde)

19.46–20.09, madde5, 23 dk 18 sn, 264 kapı, 18 ATLANDI satırı, çıkış
0. Geçici dizin 0 → 0. Süre uyarıları var, tavanlar değişmedi.

## 8 · Çerçeve arayüzü (6)

Yuzey ödünç BGRX tahsisinden doğrulanmış adım, yükseklik ve genişlik
alıyor. Sahibi gerçek tahsis boyunu ve geçerli tabanı sağlamakla
yükümlü. Satır kodu yalnız güvenilen uygulama içi geri çağrılar içindir.
yuzey_test.kem iki derleyicide geçti, sağ sınırı açmak bekçi pikselini
değiştirdi (çıkış 7). Kapsam ve köprü 237 test geçti. Geri çağrı satırı
eklenince iki derleyicide hedef yeniden geçti.

## 9 · Görüntüleyici (7a)

goster.kem 8 → 4 blok. Kalan dört blok pencere bağlamı taşır.
calistir_dalga29_bmp ve calistir_dalga35_resim her iki derleyicide
geçti. Aynı görüntünün 24 ve 32 bit biçimleriyle iki derleyicinin
QMP kareleri birebir aynı. JPEG bağımsız modele göre mevcut toleransta
(tepe 3, ortalama 0,105). Yatay bir piksel kaydırma BMP kâhininde
kırmızı. [Kare](dalga58_ekranlar/09_goster.png).

## 10 · Masaüstü (7b)

masaustu.kem 93 → 89 blok. Piksel yazma, dolgu, gri glif, ölçekleme,
galeri, ilk açılış ve sunum adresi yüzeyden geçiyor. Yüzey sınırları,
dalga42-cizim, dalga43-galeri ve dalga45-profil iki derleyicide geçti
(t10y.log, t10b.log). 12 karede 45440, %150 ölçekte 102240 piksel.
Sekiz terminali içeren 1280×776 çalışma alanı sürükleyip geri getirince
hem ilk kareye hem Python modeline eşit. Dolgunun bir bitini çevirmek
(0, 0) konumunda yakalandı. [Kare](dalga58_ekranlar/10_masaustu.png).
Profilde işlemci grafiğinin etkisi bulgu 4'te.

## Ara tam takım 10

20.21–20.44, Spark, ara10, 23 dk 00 sn, 264 kapı, 18 ATLANDI
satırı, çıkış 0. Geçici dizin 0 → 0. Süre tavanları değişmedi.

## 11 · Dosya başına güvensiz tavanı (8)

| Ölçüm | ed65e03d | Bölüm 11 |
|---|---:|---:|
| goster.kem | 8 | 4 |
| masaustu.kem | 93 | 89 |
| Doğrudan 74 uygulama, 27'sinde blok var | 142 | 134 |
| 7 parça ve 2 şablon dahil 83 kaynak | 145 | 137 |

İki sürümde iki derleyicinin belirteç akışı aynı sayıları verdi.
`make calistir_u045_tavan` artık her dosyayı `tools/kapi/guvensiz.tsv`
ile karşılaştırıyor. Azalışları ve yeni sıfırları kaydetmek için
`python3 tools/kapi/guvensiz.py --yaz` kullanın. Artış varsa yazmaz.
`--derleyici build/codegen` ikinci sayımı yapar. Python testi iç içe
yorumları, ham metni, yeni şablonu ve azalışı sınadı. Artış reddini
kaldırınca test kırmızı. Yüzey ve seçici kapıları da geçti.

## 12 · Dalga 57 bulguları (9a)

C56-001/002 en küçük tekrarları, dalga56-oz ve dalga51-acpi.
[C56-003 ve C53-002 dahil sonuçlar](codex58_bulgular.md).
ACPI tek başına önce 3/3, AP kimliklerini ayırdıktan sonra 3/3 geçti.
Olmayan dördüncü AP koşulu iki araçta da zaman aşımıyla yakalandı.

## 13 · Konuk aracın simge tablosu (9b)

`dalga56-oz dalga57-arm-oz` iki araçta geçti (t13.log). Yardımcı
işlev sınırı 128 → 320, ek tahsis 4608 bayt. İlk ve son simgeyi
çağıran ELF iki mimaride 42 döndü. 321. yardımcı işlevin konumu ve
tanısı denetlendi, yarım çıktı yok. Sınırı 319 yapınca ARM olumlu
örneği reddetti. Tam IR için [kalan engel](codex58_bulgular.md).

## 14 · Yük taraması (ana madde 10)

İki TCG yük konuğu ve CPU 0,1 ile birer tur, doluluk %100. Kök
yuk-taramasi --tur 1 ile dört --kapi (tara-m913z730), 19 QEMU.
Dokuz ek kapı için [komut](../../belgeler/Test_Kosucu.md) ve
d58-yuk-t9drvjg7, iki düzeltmenin tekrarı d58-yuk-5r20q_l4.

| Kapı | Saniye | Sonuç |
|---|---:|---|
| AG18 çerçeve C / self | 50,6 / 50,9 | geçti |
| UEFI | 93,5 | geçti, 65 sn bütçe aşıldı |
| USB ağ | 116,6 | geçti |
| PXE / G6 | 377,54 / 8,74 | geçti |
| BMP / galeri / ölçekli profil | 26,37 / 41,13 / 41,46 | geçti |
| ACPI / ARM öz | 37,16 / 218,62 | geçti |
| Masaüstü geri dönüş | 33,99 → 19,91 | tekrarda geçti |
| x86 öz | 83,85 → 159,05 | tekrarda geçti |

İlkinde dönüş adımı kayboldu, ikincisinde C konuğunda tam kaynak
15 sn içinde bitmedi. İkisi de tek başına 3/3. Konum onaylı dönüş ve
yük altında iki derleyiciyi sırayla ölçme sonrası ikisi de geçti.
Atlama satırı denetimini kaldırınca sahte başarı testi kırmızı.

## Ara tam takım 10 (ana madde)

21.18–21.40, madde10, Spark, 22 dk 46 sn, 264 kapı, 18 ATLANDI
satırı, çıkış 0. Geçici dizin 0 → 0. Süre uyarıları korunuyor.

## 15 · G6 kılavuzları (11)

İki kılavuzda numaralı hazırlık ve geri dönüş, sudo ayrımı, kablo ve
SOL işaretleri. dalga58-g6 geçti (şablon, iki belge ve 8 test).
G6 yönetim adresini tek belgede değiştirmek denetimi kırdı.
Fiziksel ağ, AMT ve konak hizmetleri üzerinde işlem yapılmadı.

## Ara tam takım 15

21.41–22.04, Spark, ara15, 22 dk 40 sn, 264 kapı, 18 ATLANDI
satırı, çıkış 0. Geçici dizin 0 → 0. On iki satır artımlı derleme
sayacı, biri Lean açıklaması, beşi küçük RAM'deki üst bellek deneyi.

## 16 · Teslim denetimi (12a)

Görev dosyasını değişmez başlangıç commit'i ed65e03d ile Dalga 43
envanterine ekledim. Bir önceki commit'i karşılaştırma noktası yapınca
denetim reddetti. `make -f tests/drivers/Makefile.drivers lint` ve
`git diff --check origin/main` geçti. 48 yol kapsam içinde. SSH
kimliği üreten eski hedefler nedeniyle toplu test-drivers çalıştırılmadı.

## 17 · Ardışık takımlar (12b)

16a11c55 üzerinde temiz başlangıçla Spark, 22.05–22.28 (teslim1,
22 dk 44 sn) ve 22.28–22.51 (teslim2, 23 dk 18 sn). İkisinde
264 kapı, 18 ATLANDI satırı, çıkış 0, geçici dizin 0 → 0. Koşu
sırasını ters veren denetim reddedildi. ARM ağ, boru ve çekirdek
önbelleği süre uyarıları sürüyor. Ek havuz sonrası tekrar ölçülecek.

## Ek 1 · İmaj aktarımı ve önbellek

dalga58-pxe 20/20 (cache3.log). İlk KGU aktarımı 605 / 673 ms
(C / self, seri alım zamanı). Sunucudan KGU kaldırılınca EFI iki
derleyicide de aynı ayrılmış FAT dosyasından doğrulayarak açtı.
Bozuk gövde ve değişmiş özet yeniden indirildi. İşareti değişmiş dosya
korundu. Her açılış sonrası Python FAT okuyucusuyla içerik, iki FAT
kopyası ve boş alan sayıldı. Boy koşulu bir bayt azaltılınca yazma
beklentisi kırmızı. Önbellek yalnız isteğe bağlı deney imajında açık.

## Ek 2 · SOL aşama süreleri

`sure.py` ve döngünün sure.json çıktısı alım zamanı ile konuk
çevrimlerini ayrı ölçüyor. Gerçek OVMF kaydında KGU aktarımı 517 ms,
ACPI → PCI 22,981 ms, PCI → USB 156,105 ms. İki araçla sağlam yol
ve beş önbellek şekli geçti. dalga58-g6 9/9. Parçalı satır, ters zaman,
gerileyen sayaç ve yarım son açılış sınandı. Sayaç farkı yerine son
sayacı bölme mutasyonu kırmızı verdi.

## Ek 3 · Kalan piksel yazımları

| Uygulama | Önce | Sonra | Kare |
|---|---:|---:|---|
| ciz | 1 | 0 | [Çizim](dalga58_ekranlar/ek03_ciz.png) |
| dosyalar | 6 | 5 | [Gezgin](dalga58_ekranlar/ek03_gezgin.png) |
| tablo | 3 | 2 | [Grafik](dalga58_ekranlar/ek03_tablo_grafik.png) |
| yilan | 1 | 0 | [Yılan](dalga58_ekranlar/ek03_yilan.png) |
| 83 kaynak | 137 | 133 | Başlangıç 145 |

Dört uygulamada QMP piksel modeli ve her iki aracın geçiş öncesi /
sonrası PPM eşitliği doğrulandı. Gezgin için son hareket sırasında
alınan görüntü değişkendi. İlk tam pencereyi alt kenar çizildikten sonra
karşılaştırdım. Delete komutu fare seçiminin önüne geçebildiğinden
seçili satır da komuttan önce doğrulanıyor. Tek başına 3/3 geçti.
Çizimde bir piksel kaydırma iki araçta da yakalandı. Kullanıcı
kaynaklarında doğrudan *tam32 veya *dtam32 piksel yazımı kalmadı.
`make -k -j3 --output-sync=target -f tests/drivers/Makefile.drivers test-dalga58`
ELF önbelleğiyle geçti (tum58.log).

Ek yük taraması d58-yuk-mgtw3jik, iki CPU ve iki TCG konuğu, doluluk
%100. Çizim 14,92 sn, yılan 19,51 sn, tablo 17,01 sn, gezgin 39,03 sn,
G6 araçları 8,76 sn ve 20 PXE açılışı 643,15 sn. Altısı da geçti.

## Ek havuz sonrası teslim

Spark, e0639b8e, her koşudan önce geçici dizinler temizlendi.
`make -k -j10 --output-sync=target test_tumu_olcum` iki kez sırayla çalıştı.

| Koşu | TSİ, 18–19 Aralık | Süre | Kapı | Çıkış | Geçici dizin |
|---|---|---:|---:|---:|---|
| sonTakim1 | 23.17–23.39 | 22 dk 42 sn | 264 | 0 | 0 → 0 |
| sonTakim2 | 23.39–00.02 | 22 dk 42 sn | 264 | 0 | 0 → 0 |

Her iki günlükte 18 ATLANDI satırı var. Dağılımı ara takım 15 ile aynı.
Son raporda ARM ağ 424,895 sn, x86 boru 353,519 sn, çekirdek önbelleği
158,382 sn. APIC ve çok süreç çocuk üst toplamları da süre uyarısı
verdi. Tavanlar korunuyor. Lint, görev dosyası ve kapsam denetimi geçti.
58 yolun biri başlangıçtaki değişmemiş görev dosyasıdır.
