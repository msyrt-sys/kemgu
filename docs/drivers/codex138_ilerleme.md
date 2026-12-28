| Girdi | Kip | 130 öncesi µs / KiB | 138 tabanı µs / KiB | Son µs / KiB | Son / taban CPU |
|---|---|---:|---:|---:|---:|
| kabuk | check | 323768 / 90744 | 287341 / 118272 | 283456 / 97304 | 0,9788 |
| kabuk | llvm | 568646 / 120780 | 508341 / 219712 | 487409 / 108960 | 0,9449 |
| çekirdek | check | 355948 / 113432 | 325618 / 134860 | 326115 / 123552 | 0,998 |
| çekirdek | llvm | 551922 / 112548 | 507451 / 220516 | 490330 / 134892 | 0,9448 |
| tls_kripto_test | check | 36780 / 15164 | 30501 / 22560 | 31191 / 22428 | 1,0107 |
| tls_kripto_test | llvm | 56841 / 20860 | 50828 / 29696 | 51135 / 29264 | 1,0082 |
| zamanlayici | check | 5043 / 5296 | 4647 / 5440 | 4645 / 5296 | 1,0129 |
| zamanlayici | llvm | 8820 / 6620 | 8607 / 7936 | 8700 / 7936 | 0,9981 |
| depo | check | 5406 / 5464 | 5199 / 5696 | 5021 / 5616 | 1,0034 |
| depo | llvm | 9363 / 6940 | 9000 / 8416 | 9324 / 8480 | 1,0118 |
| renk | check | 3205 / 4656 | 2919 / 4640 | 2884 / 4448 | 0,9641 |
| renk | llvm | 5416 / 5340 | 5311 / 6236 | 5265 / 6236 | 0,9905 |
| bicim | check | 5026 / 5296 | 4836 / 5376 | 4745 / 5248 | 1,0011 |
| bicim | llvm | 9247 / 6620 | 8607 / 7936 | 8733 / 7936 | 0,9935 |
| codegen | check | 173371 / 56208 | 173321 / 57040 | 174647 / 56928 | 0,9983 |
| codegen | llvm | 349589 / 85696 | 340111 / 118712 | 335392 / 72928 | 0,9778 |
| klavye_tr_test | check | 7955 / 5932 | 7341 / 6432 | 7171 / 6368 | 0,9768 |
| klavye_tr_test | llvm | 12341 / 7100 | 11766 / 9752 | 11657 / 9744 | 1,0128 |
| klavye_us_test | check | 8090 / 5932 | 7271 / 6908 | 7036 / 6848 | 1,0015 |
| klavye_us_test | llvm | 11955 / 7156 | 11849 / 10064 | 12106 / 10016 | 0,9961 |
| harf_test | check | 5125 / 5300 | 4076 / 5792 | 4100 / 5728 | 1,0352 |
| harf_test | llvm | 9361 / 7152 | 7612 / 8416 | 7574 / 8416 | 0,9929 |
| fs_fat32_dizin_test | check | 7060 / 6100 | 6626 / 7136 | 6702 / 7064 | 1,0112 |
| fs_fat32_dizin_test | llvm | 11006 / 7900 | 10952 / 10656 | 10807 / 10708 | 0,993 |
| sıfır | check | 724 / 3324 | 656 / 3200 | 610 / 3200 | 0,9203 |
| sıfır | llvm | 743 / 3948 | 694 / 3964 | 784 / 4192 | 1,0245 |
| tek | check | 807 / 3532 | 708 / 3520 | 732 / 3384 | 1,0076 |
| tek | llvm | 942 / 4060 | 971 / 4308 | 1011 / 4256 | 0,9216 |
| yelpaze | check | 13269 / 14588 | 25677 / 39392 | 20270 / 24980 | 0,8138 |
| yelpaze | llvm | 18467 / 15152 | 28662 / 42048 | 23918 / 26656 | 0,8276 |
| ortak | check | 19266 / 15324 | 31134 / 51840 | 23250 / 29304 | 0,7524 |
| ortak | llvm | 25391 / 15740 | 35780 / 55008 | 28801 / 30496 | 0,7886 |
| yıldız | check | 31761 / 33624 | 67920 / 59200 | 61010 / 34576 | 0,8886 |
| yıldız | llvm | 38942 / 34192 | 75396 / 62976 | 66240 / 36096 | 0,8832 |

# Dalga 138 · H0 yükleyici

Tabloda süreç CPU ve tepe RSS ortancaları var. Son sütun her
çiftin süre oranlarının ortancası. 130 öncesi değerler A bölümündeki
9 çiftten. Taban ve son sürüm [ayrı kopyalarla 11 çift](codex138/ayri.tsv).
Önceki [ortak ikili ölçümü](codex138/son.tsv) de saklandı. Codegen
girdisi her kampanyada o andaki çalışma ağacıdır. Tarihsel sütunla
süre kıyaslarken bu dosyanın değiştiğine dikkat edilmeli.

Kabuk IR'ı 219712 → 108960 KiB. En yüksek tepe 108960 KiB,
111575040 bayt. Sayacı olmayan ikililerde 11 çiftin 10'unda süre
azaldı. [130 öncesi ile doğrudan 11 çift](codex138/eski2.tsv)
571693 → 480326 µs ve 120712 → 108896 KiB verdi. Eskiye göre
CPU kazancı ilk kampanyada %9,50, son kampanyada %16,85. Kabuk
denetiminde bu oranlar %13,90 ve %15,84 oldu. Her iki kipte de
kazancın dörtte üçü korundu. Tarihsel farklara başka derleyici
değişiklikleri de giriyor. İlk ve son kampanyanın zamanları farklı.

400 kollu yelpaze, ortak ve yıldız denetiminde 11 çiftin tamamı
daha hızlı. Bu grafikler yine de 130 öncesinden yavaş. Sıfır ve tek
modül için [kontrollü ölçüm](codex138_bulgular.md) kullanıldı.
Kapasite değişikliğini tek başına sınayan [B2 / B6 LTO çiftlerinde](codex138/b6.tsv)
yelpaze IR 29056 → 26656, ortak 33056 → 30368, yıldız 38524 → 35968 KiB.

## A · Ölçüm

29 Aralık, 00.58–01.05 TSİ. ARM64 Linux, işlemci 17, aynı çalışma zamanı,
tohum ve Clang 18 `-O2 -flto`. Dalga 130 öncesi `9ef6234a`, bu dalganın
tabanı `2a4bbc52`. Tohumdan yeniden üretilen IR ile hazır taban IR'ı
`cmp` ile eşleşti. Önceki derleyicinin izlenen kaynağını `git show` ile
`build/` altına çıkarıp aynı `konak.kem` ile kurdum. Ölçümler 2 GiB
systemd kapsamında. Girdiler değişmeden [9 AB/BA çifti](codex138/ilk.tsv)
çalıştı. 0 eski, 1 taban. 17 girdi × 2 kip × 18 süreç, 612 başarı.
CPU kullanıcı ve sistem toplamı, bellek `wait4` tepe RSS. Küçük programda
Python başlatıcısının 28504 KiB tabanını gördükten sonra `olc.c` içindeki
küçük başlatıcıyla bütün ölçümleri yeniledim. İki aracın geçmişleri farklı.
Örneğin renk IR'ında tabanda `kdl_yazdir_puts` bildirimi var. Tarihsel
IR eşitliği teslim ölçütü değil. Yeni sürüm `2a4bbc52` ile karşılaştırılır.

Kabuk ve çekirdek sırasıyla UEFI kabuk ve ARM64 Makefile birleşimleri.
Geri kalanlar Dalga 130'un `kullan stdlib::` kullanan en büyük beş
programı, iki birleşik giriş hariç `main` ve `kullan` içeren en büyük
beş kaynak (bayt sırası), sıfır ve tek modül, 400 kollu üç sığ grafik.
`olcum138.py` bunları izlenen girdilerden seçer. Birleşik girdilerde
`--mimari x86_64-none` ve `--mimari arm64` kullanıldı.

[Arşiv dökümü](codex138/dokum.tsv) yalnız ölçüm IR'ında ana
`kontrol_program` dönüşünde alınır. Birden fazla geçiş varsa en büyük
toplam seçilir. Eski derleyicide bu arşiv yoktur, tüm sütunları sıfırdır.
Dizi başlığı ve ayrılmış kapasite, adres başına bir kez, önce ham ağaca
sonra imzaya yüklenir. Dizin sütunu kalan dizileri içerir. Dizgiler ayrı,
NUL dahil. Son iki sütun toplamın içindeki boş kapasite ve farklı adreslerde
yinelenen metindir. Diziye çevrilmiş kaynak baytları ağaca dahildir.
Erişilemeyen eski tamponlar, ayırıcı gideri ve geçici çalışma alanı bu
sayıma girmez. Kabukta ağaç 20319327, imza 6971232, dizin 18272, metin
1948178 bayt. Sayaçlı ve sayaçsız çıktılar 34 ölçümde eşleşti.
A bölümünde seçici eşlenmeyen yeni dosyalar için tam takım istedi.
Paralel koşum eki gereği çalıştırılmadı.
Harita parçası eklendikten sonra aynı seçici QEMU kullanan
`calistir_bm_x86_belge15` hedefini içerdi. QEMU yasağı nedeniyle bu
seçim de koşulmadı. İstenen konak kapıları teslimde doğrudan koşulur.

## B1 · LLVM geçişlerinin ömrü

01.13. [11 çift](codex138/b1.tsv), taban ve birinci aday. Kabuk IR
499050 → 480010 µs, 219776 → 129760 KiB (en yüksek 129920 KiB).
Çekirdek IR 488691 → 470728 µs, 220520 → 146100 KiB. 374 çiftin
çıkış kodu ve iki akışı eşleşti. İlk turda dosya okunur, ikinci turda
aynı arşivle denetim ve kaynak çözümü tamamlanır. Üçüncü tur taze Ayr
ile IR üretir. Mevcut döngü tahliyesi eşik aşılınca ikinci turun geçici
verilerini bırakabilir. Küçük girdilerde ve yüksek eşikte bu geri
kazanım garanti edilmez. Tohumun izlenen yoldan ürettiği IR ölçülen
kopyayla eşleşti. Döngüyü sıradan koşullu döngüye çeviren deneyde
birleşik aday 199296 KiB ile kapıyı düşürdü.

## B2 · Gövde kümeleri

01.15. [9 çift](codex138/b2.tsv), B1 ve ikinci aday. Küme tavanı
24 → 64. İlk tur en çok 12 gövde alır, birikmiş kaynak 16 KiB'ye
ulaşınca yeni gövde almaz. İkinci tur kalan üyeleri sırayla denetler.
Böylece çok küçük modüllerde ilk tur mevcut tahliye eşiğine daha sık
ulaşır. Büyük modüllerin tümünü ilk turda tutma riski de azalır.
Küme sayısı ve boyutu performans ayarlarıdır.

306 çift eşleşti. Kabuk IR 479721 → 473073 µs ve 129760 → 108960 KiB.
Çekirdek IR 474563 → 476886 µs ve 146108 → 134944 KiB. 400 kollu
yelpaze, ortak, yıldız denetim sürelerinin çift oranları sırasıyla
0,8465 / 0,7899 / 0,8877. Her biri 9 çiftin 9'unda hızlı. İlk turu
tek gövdeye indiren sabotaj çağrı zincirinde 67392 KiB ile 64 MB
sınırını aştı. Tohumdan çıkan IR ölçülen kopyayla eşleşti.

## B6 · Doğrudan yol sayısı

01.21. B3–B5 [denemeleri elendi](codex138_bulgular.md). Bağ sayısının
256 ile sınırlı tahminini yalnız farklı doğrudan yolların sayısı da
256'yı aşınca büyütüyorum. En çok 512 yol, bir ortak yaprak ve ağaç
dizisinde varsa önceki kök için yer ayrılıyor. Yeni dosyalar gelirse
normal büyüme sürüyor. Birleşik adayda ağaçlar ve imzalar LLVM kaynak
çözümünden sonra birlikte bırakılabilir.

[B2 ile 9 çift](codex138/b60.tsv) aynı tohum ve `-O0`, 72 karşılaştırma,
sıfır fark. 400 kollu yelpaze, ortak ve yıldız IR tepeleri sırasıyla
29056 → 26592, 33120 → 30592 ve 38716 → 36032 KiB. Tek modül
4192 → 4192 KiB. [Son arşiv ölçümünde](codex138/son_dokum.tsv) kabuk
boş kapasitesi yeniden 6346904 bayt. Yelpazede 1662356 → 573076,
ortakta 1780268 → 690988, yıldızda 2134036 → 1044756 bayt.
`kapi_secici.py --taban 2a4bbc52` derleyici için `test_tumu` seçti.
Paralel koşum eki gereği bölüm kapıları doğrudan çalıştırılıyor.

## C · Doğruluk ve kapı

[Çalıştırma tarifi](codex138/TEKRAR.md). Tohumla derlenen geçici
kopyalar üzerinde 11 bozmanın 11'i kırmızı. Her birinde değiştirilecek
parçanın tek oluşu ve değişmesi doğrulandı. Kalıcı test kaynaklarına
yazılmadı. 8 MiB yığında son sürümle, donmuş tabana karşı 12 olumlu
ve olumsuz ölçüm 7,05 saniye. Kabukta 109664 KiB, 181 okuma,
182 sözcükleme, 182 ayrıştırma, 647 imza aktarımı, 1291 yükleme ve
180 hazırlık. Aşağıdaki tabloda boyut 400. Tanı örneğinde boyut 4.

| No | Geçici değişiklik | İlk kırmızı |
|---:|---|---|
| 1 | LLVM geçişlerini sıradan döngüde tut | Kabuk 199136 KiB > 135 MB |
| 2 | İlk turda yalnız bir gövde al | Çağrı 67008 KiB > 64 MB |
| 3 | Alt yüklemede kaynak isabetini yok say | Okuma 401 → 800 |
| 4 | Gövdeyi ham ağaçtan açma | Sözcükleme ve ayrıştırma 401 → 801 |
| 5 | LLVM ön geçişinde dosyayı yeniden oku | Okuma 401 → 801 |
| 6 | Hazır yolları bırak, yeniden tara | LLVM sözcükleme 402 → 802 |
| 7 | Alt yüklemede imza isabetini yok say | Hazırlık 400 → 799 |
| 8 | Hazır imzayı aktarırken yeniden hazırla | Hazırlık 400 → 799 |
| 9 | Tanılı gövdeyi yeniden ayrıştır | Sözcükleme ve ayrıştırma 5 → 6 |
| 10 | Geniş arşiv payını kaldır | Yelpaze 400 imzada 512 yuva |
| 11 | Farklı yol yerine tüm bağları say | Kabuk 180 imzada 513 yuva |

ASan 01.18. 1990 işlev işaretlendi. Nesnede hem okuma hem yazma
denetimi doğrulandı. Çalışma zamanı da ASan ile derlendi. 377 modül ×
3 kip, 6 grafik × 2 kip, artımlı örnekler ve kabuk denetimi geçti.
Sıfır eşikte 8 grafik, ayrıca 600000 baytlık yorumla büyütülmüş 400
modüllü çağrı ve yelpaze IR'ı geçti. Olağan eşikte kabuk IR'ı da
eşleşti. Sızıntı denetimi kapalıydı. Ek sıfır eşik kabuk deneyinin
sınırı [C138-001](codex138_bulgular.md) altında.

01.28. İzlenen 5162 KEMGU dosyasının her birinde üç kipin çıkış kodu,
stdout ve stderr baytları tabanla eşleşti. Hem `-O0` hem üretim LTO
derleyicisinde ayrı ayrı 15486 karşılaştırma yapıldı. Yığın 8 MiB.

| Kip | Çıkış 0 | Çıkış 1 | stderr dolu | Fark |
|---|---:|---:|---:|---:|
| `--check` | 3045 | 2117 | 2117 | 0 |
| `--checkdump` | 5162 | 0 | 13 | 0 |
| `--llvm` | 3038 | 2124 | 2124 | 0 |

Her iki derleyicide de 400 modüllük yedi grafikte üçer kip, iki
tahliye eşiğinde 12'şer sınır örneği eşleşti. Kendini derleme sabit
noktasında 332336 satır IR birebir, 630 dosyada tanılar aynı
(538 hatalı girdi). Üretim kapısı `calistir_yukleyici138` 12 ölçümü
5,76 saniyede bitirdi. Sayaçlı kabuk 109440 KiB. Kapı süreyi yalnız
raporluyor. C sonunda seçici yine `test_tumu` istediği için paralel
koşum ekine göre izinli hedefler ayrı çalıştırıldı.

## D · Teslim

29 Aralık 01.30 TSİ. ARM64 Linux, kullanıcı systemd kapsamında 2 GiB.
Kapılar sırayla `make -j1` ile geçti. `calistir_yukleyici138`,
`calistir_modulhiz130` ve `lint` için
`-f Makefile -f tests/drivers/Makefile.drivers` kullanıldı. Bağımsız
`make -j1 -f tests/drivers/Makefile.drivers calistir_yukleyici138`
tekrarı da 6,01 saniyede geçti (kabuk 109312 KiB).

| Hedef | Sonuç |
|---|---|
| `calistir_yukleyici138` | 12 ölçüm, 5,76 s, bellek ve iş sınırları içinde |
| `calistir_modulhiz130` | 8 grafik × 2 boy × 2 kip, adaş ve tanı, 3,62 s |
| `calistir_codegen_bootstrap` | Sabit nokta ve tanılar aynı |
| `calistir_modul_cifti MODUL_CIFTI="--is 2"` | 1119 programdan 208 atlandı, 867 bölündü, 44 bölünmez. 5178 ölçümde 12 bilinen fark ve 0 hata |
| `calistir_check_kapisi` | 662 dosyada 637 geçti, 25 muaf, 0 ret |
| `calistir_chatgpt_kopru` | Kart ve 322 test geçti |
| `calistir_kapi_kayit` | 944 kapı, 94 gerekçeli istisna |
| `calistir_kapi_kapsam` | 631 çağrı kalıbına 631 giriş |
| `calistir_uretilenler` | Yenileme sonrası 65 dosya güncel |
| `calistir_belge_baglari` | 136 belge, 58 tarihsel veya dış ad, 40 açıklanmış kısa ad |
| `lint` | Çıkış 0, uyarı yok |

İlk üretim denetimi `tools/kapi/surucu_kapilari.tsv` ve
`belgeler/KAPI_YUZEY_HARITASI.md` farklarını gösterdi.
`make -j1 uretilenler_yenile` bir kez çalıştı. Yalnız bu iki harita
değişti. Üretilen sürücü tablosu Dalga 127'nin günlük kapılarını da
içeriyor. Haritalar ayrı son commit'te. `git diff --check 2a4bbc52`
ve 35 yolun görev kapsamı denetimi geçti.

D sonunda `python3 -B tools/kapi/kapi_secici.py --taban 2a4bbc52`
yine tam takım seçti. Paralel koşum eki gereği bu seçimi çalıştırmadım.
Tam takım, QEMU ve ağ erişimi yok. Dal `codex/dalga138` yerelde kaldı.
Görevde ayrıca bir ek havuz tanımlanmamış. Ek doğrulamalar ikinci
derleme düzeyi, sıfır eşik stresi, sığ girdilerde kontrol kopyaları
ve toplam 11 sabotajı kapsıyor.
