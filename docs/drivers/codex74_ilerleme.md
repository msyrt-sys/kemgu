# Dalga 74 — Yük altında kararlılık

Başlangıç 20.12.2026 11.24 TRT. Dal `codex/dalga74`, görev `b1afc0ca`, üst dal `de2709a2`.
Tek ara takım kullanıcı talimatıyla bölüm 10 sonrasında. Ölçümlü takımlar Spark kilidini paylaşır.

## 1. Üretici ve tekrar aracı

- Bağımsız tohumlu işlemci işçileri, bellek ve döngüsel G/Ç. Kilit, en çok 1180 sn hedef süresi, PID ve çıkış kaydı. İlk üç kırmızının günlükleri, tanı yolları, tüm turların rc ve süreleri JSON'da. Atlamalar başarı sayılmaz.
- Kart doğrulaması ve 5 birim testi geçti. Sahte hedeflerin dizin adlarıyla çakışmasını .PHONY ile giderdim. Tam sayı bölmesi mutasyonu %50 yerine 0 verdi, test_yari kırmızı (make rc 2), geri alma yeşil.
- Makefile doğrudan test_tumu seçtiği için kayıt ayrı hazırlık commit'i. Harita bloğu üretilen satırlardan önceki son sabit blokta. Kayıt (287), kapsam, yüzey (2118) ve seçici denetimleri rc 0.
- Seçici tabanı `780b05dc`, 3 kapı, rc 0. İki derleyicide BELGE15 OK.

## 2. Beş kapıda taban

20.12 11.27–11.54, Spark aarch64, QEMU TCG ve ARM KVM. “Yok” yapay yük yok anlamında. Makine paylaşımlı, kapılar birbirinden bağımsız dizinlerde eşzamanlı çalıştı. Bu sütun sessiz makine süresi değildir. Başarılı turların medyanı saniye cinsinden.

| Kapı | Yok | sn | Paralel | sn |
|---|---:|---:|---:|---:|
| arm_zaman_orani | 10/10 | 56,24 | 18/20 | 63,33 |
| bm_x86_paket | 7/10 | 66,56 | 7/20 | 66,65 |
| bm_x86_tcp_kayip | 10/10 | 136,16 | 20/20 | 130,13 |
| x86_usb_cikar_tak | 10/10 | 149,93 | 17/20 | 43,97 |
| arm_smp_paralel | 10/10 | 53,88 | 20/20 | 84,14 |

- Make dönüşü yanında seri/QMP işaretlerini saydım. ARM zaman turunda 3 oran ve EL2 duman, SMP turunda 16 TCG ve 20 KVM hücresi, x86 kapılarında C ve self sonuçları. Kapı atlaması yok. Tarama kipi (`KEMGU_YUK_TARAMASI=1`) çekişme tekrarını kapatır, SMP hızlanmasını raporlar. Yapay yüksüz 1/10 SMP turu hız eşiğinin altında, tüm parçalar doğru.
- İlk araç sürümü konuğun düşük RAM alt denemesini kapı atlaması saydı. Ham günlüklerde kapı ile alt testi ayırıp yeniden saydım. Altıncı birim testi iki biçimi de kapsıyor. Paket turları 2, 3 ve 10 kapanış karşılaştırmasında düştü. TCP'de 20 derleyici koşumunun 4'ünde rc 0 olmasına rağmen konuk ve eski pcap sayıları farklıydı.
- Tek hedefli yeniden ölçüm (12.13–12.29, yapay yük yok, normal kâhin kipi, ELF önbelleği açık) her kapıda 3/3 rc 0. TCP tekil koşumların ikisinde C/self aktarımlarından biri uyuşmadı (144/142, 143/142). SMP hızlanmaları 2,769 / 3,680 / 3,490. Paket üç turda da geçti.
- Mutasyon, atlama deseninin satır başı koşulunu kaldırdı. Konuk alt testi yanlışlıkla atlama sayıldı, make rc 2. Geri alınınca 6/6.

- Paralel gruplar dört tur/kapı, ortak flock, 12 CPU işçisi + 128 MiB bellek + 4 MiB döngüsel G/Ç, aynı anda en çok on hedef, ELF önbelleği açık. ARM birleşik kaynağı için dört ayrı dizin. İlk 16 turun ardından 74 dk kilit beklemesi nedeniyle son grup değişmemiş taban kopyasında tamamlandı (15.10). 8 soğuk derleme çakışması QEMU öncesinde kaldı. Günlüklerini koruyup kurulumu tekilleştirdim, yalnız bu 8 ölçümü yeniden yaptım. USB üç kez 240 sn dış sınıra ulaştı. TCP 16/40 sayaç farkı, SMP hız 9/20 düşük, parça hatası yok. Süreler önbellek ve paylaşım nedeniyle doğrudan yük çarpanı olarak kullanılamaz.
- Seçici tabanı `b459f501`, 3 kapı rc 0.

## 3. ARM zaman oranı

Seri ve QMP'den eşlenen CNTVCT/CNTFRQ farkı tek oran ölçütü. 75–125 Hz ve 100 Hz yükleme değeri korunuyor. QMP 50 yeni kesmeyi ayrıca gözlüyor, konak oranı tanı amaçlı. TCG'de ikinci pencereye 210 ms QMP stop/cont ekleyince eski kâhin 99,47 / 69,98 Hz ile kırmızı, yenisi 96,05 / 67,09 Hz ile yeşil. Doğal 71 Hz vakasıyla birebir aynı sebep olduğu kanıtlanmadı.
- Birleşik kaynağın build kopyasında `kem_timer_aralik = f / 50` mutasyonu, iki derleyicide gerçek IRQ, yapay yüksüz C 45,40 ve self 48,46 Hz ile rc 1. Normal imajlar ikisinde de rc 0. Yüklü sonuç aşağıda.
- Seçici tabanı `30a2ed15`, 3 kapı rc 0. Beşinci taban grubu iki doğal kırmızı verdi. Konuk/konak değerleri 76,70/74,24 ve 96,45/72,81 Hz. 15.04 yüklü mutasyon C 37,12 / self 42,43 Hz ile rc 1. Aynı deneyde 100 Hz imajları iki derleyicide de yeşil.

## 4. Paketten sonra kapanış

Kaldırılan hesapla komutunun hata satırı, hemen ardından gelen hazır isteminden ayrı yazılıyor. Eski anlık görüntü yalnız hata satırına kadar uzanabiliyordu. Yeni denetim 5 saniyelik aynı sınırda iki satırın tamamını birebir bekliyor. Sonraki S5 çıkış karşılaştırması ve FAT32/HTTP kontrolleri korundu. Depo kopyasından hesapla.elf kaldırılınca C ve self HTTP 404, paket hata -2, make rc 2. Geri alındı.
- Seçici tabanı `7db8fdb8`, 3 kapı rc 0. Gerçek eksik paket mutasyonu geri alınınca hem yerel hem ağ kurulumları iki derleyicide geçti.

## 5. TCP G50

Konuk iki bağlantının veri, SYN ve FIN tekrarlarını topluyor. Yeni pcap denetimi bağlantı ve yön başına sıra tabanı ile bayt kapsamı tutuyor. Isınma ve ölçüm akışlarında iki yönün tam içeriği ve sonu denetleniyor. Sayaç eşitliği zorunlu. 22 tam pcap'te eşitlik geçti. Aynı kayıtta sayımı bir azaltınca (139,138), bir artırınca (139,140) rc 1, geri alınınca 22/22. İki yeni birim testi dahil 8/8.
- Seçici tabanı `0fc63cd4`, 4 kapı rc 0. QEMU 4 MiB çift yönlü veri C 139/139 ve self 131/131.

## 6. USB klavye geçişi G56

Seksen konuk tıkı yerine QMP portu ve gerçek konuk seçimi bekleniyor. PS/2 halka boşluğu ve bir yeni tık doğrulandıktan sonra ilk donanim komutu gönderiliyor. QMP, port, konuk ve komut ayrı ölçülüyor. Tüketim hatasında tık ve halka indisleri basılıyor. `device_del` yerine salt durum sorgusu mutasyonu iki derleyicide port 1.1 beklemesini düşürdü (15 sn, rc 2). Normal C/self gözleminde sökme sonrası konuk seçimi 18/42 ms, donanim komutu 332/309 ms.
- Seçici tabanı `4ac2277f`, 3 kapı rc 0. 16.25 kilitli yükte rc 0. Sökmede QMP 2,5 / 0,2 ms, port 1,8 / 4,1 ms, konuk 37,1 / 6,7 ms, PS/2 donanim 243 / 203 ms. Yeniden takmada konuk 92,3 / 50,5 ms.

## 7. ARM SMP G26

16.26–16.27 kilitli paralel yükte `python3 -B tests/qemu/arm_paralel_tara.py 50 8 4` KVM 50 tur 0 hata, rc 0. D-850 öncesi hep büyük parça imzası görülmedi. Beklenen ilk parçadan bir çıkarma mutasyonunda gerçek parça 564163, fark +1, 1 tur 1 hata rc 1. Geri alındı. Normal kapı 36 hücre + 6 hız örneği rc 0. İlk 1,218 hızlanma çekişmede yeniden ölçüldü, sessizlik sağlanamadı, 2,318 geçti.
- Seçici tabanı `bd98f4f7`, 2 kapı rc 0.

## 8. Yüklü son ölçüm

| Kapı | Taban rc 0 | Son doğrulanmış | Son medyan sn |
|---|---:|---:|---:|
| arm_zaman_orani | 18/20 | 20/20 | 131,36 |
| bm_x86_paket | 7/20 | 20/20 | 97,40 |
| bm_x86_tcp_kayip | 20/20 (eşitlik 4/20) | 20/20 | 141,78 |
| x86_usb_cikar_tak | 17/20 | 20/20 | 63,19 |
| arm_smp_paralel | 20/20 | 20/20 | 160,30 |

- TCG konuk oranı ilk 12 turda üç kez 75 Hz altındaydı (67,02 / 70,78 / 74,30). Göreli TVAL her kesmede yeniden kuruluyor. Yalnız TCG oran deneyini sanal komut saatine aldım. shift=3 ile ikinci 50 kesme 5 saniyeye sığmadı. shift=8 ile 8 grup turu + 12 ek tur geçti. KVM ve duman değişmedi. 100 Hz imajları TCG'de 99,87–99,88 Hz, 50 Hz mutasyonu iki derleyicide yükte de yüksüz de 49,97 Hz ve rc 1.
- TCP 40/40 eşit. USB 20/20 sıcak ELF önbelleğiyle geçti, soğuk hazırlık süresi için garanti yok. SMP 20/20 doğru, tarama kipinde 15/20 hız eşiği dışı. Arka plan dahil son grup bitiş yükleri 36,9–40,9, taban 19,7–42,1. Bunlar hız karşılaştırması değil. Deneyler en uzun 449 sn, 15 günlükte tüm PID'ler toplandı. Sayaç kontrolünü silme mutasyonu `test_sessiz_kirmizi` ile rc 2, geri alma 9/9.
- Seçici tabanı `a0385062`, 4 kapı rc 0.

## 9. Süreler ve beklemeler

- `test/olcum/` yalnız üç örnek bütçe ve dört örnek kapı içeriyor. Sabit kaydı birim testinde kullandım. Gerçek ölçüm için aynı 15 hedefi ve iki bağımlılığı `make -k -j4 --output-sync=target ZAMAN_KAYDI=...` ile iki kez çalıştırdım. Yapay yüksüz 17/17, kilitli paralel 16/17. 17.34–17.41, 434,78 sn, 20 işçi toplandı. Süre bütçeleri değişmedi. İlk on aşağıda, tam eşleşme ve çarpanlar `belgeler/yuk_duyarliligi.tsv` içinde. Bu sıralama yalnız örneklem için geçerli.

| Kapı | Yüksüz sn | Yüklü sn | Fark sn |
|---|---:|---:|---:|
| arm_mcs_ilerleme | 75,908 | 301,650 | 225,741 |
| bm_x86_guc | 45,857 | 109,925 | 64,069 |
| bm_x86_uefi | 34,905 | 96,032 | 61,127 |
| arm_smp_tlb | 16,789 | 72,828 | 56,039 |
| kem_os_arm | 23,181 | 72,354 | 49,174 |
| arm_smp_ipi | 18,693 | 65,101 | 46,408 |
| arm_smp_kilit | 18,839 | 64,815 | 45,976 |
| arm_smp_bellek | 16,971 | 51,022 | 34,051 |
| bm_x86_usb_hub | 46,013 | 79,666 | 33,654 |
| arm_smp_surec | 18,182 | 50,273 | 32,091 |

- Sabit uyku veya kısa sınır taşıyan 218 çağrının 15'i uyku. Kesinti deneyinde yarım saniye yerine eşin yeniden iletimi veya seri istem bekleniyor. Hub, bellek ve farede beş sabit tık beklemesi QMP ve konuk koşullarına bağlandı. Yeni dökümde 14 uyku ve 204 kısa sınır var. Gecikme girdileri ve yoklama aralıkları korunuyor.
- Yük çarpanını ters çevirme mutasyonu rc 2, geri alma 10/10. Kayıtlar birleştirilirken iki taraftan herhangi birinde başarısız kapı sıralamaya girmiyor.
- Eşzamanlı iki dizinde eski → yeni saniye, ağ kesintisi 48,395 → 47,866, hub 76,226 → 70,074, çıkar/tak 60,638 → 57,355. Ortak eşin ikinci tüketicisi USB ağ 98,375 → 98,445 (+0,07). Tek çift ölçüm, gürültü sınırı bilinmiyor. Dört kapı da C ve self ile geçti. Son denetimde QEMU portunda takılan aygıtın sınıfını da açıkça istedim.
- Yüklü `arm_smp_asiri` 9/20. turda konuğun 12 saniyelik sınırında kaldı. 14.460 yazım, kayıp 0. Yüksüz tek başına 3/3 geçti, 60/60 tur 16.384 yazım ve kayıp 0. Ayrıntılar bulgularda.
- Tablet için sınıf 3 yerine 8 beklenince QMP 1.4 portunda iki derleyicide de rc 2. Geri alınca iki derinlikte dört USB_HUB OK. Süre bütçesi ve seçici testleri rc 0.
- Seçici tabanı `2b6772bb`, 8 kapı rc 0.

## 10. Yük altında kararlılık kılavuzu

`belgeler/Yuk_Altinda_Kararlilik.md` yöntem, deney sınırları, araç komutları, geçişler, iki sonuç tablosu ve veri bağlantılarını içeriyor. 100 günlük, beş oran ve on süre satırı ham ölçümle eşleşti. MCS çarpanını 3,974 yerine 1,000 yazma mutasyonu doğrulamada rc 1, geri alma rc 0.
- Belge ve araç kapıları geçti. Seçici tabanı `deec91f4`, 2 kapı rc 0. `687233a5` gönderildi.

## Ara tam takım 10

20.12 17.54 sıraya giriş, 18.06.55–19.01.20 çalışma. `make -j10 --output-sync=target test_tumu_olcum`, 54 dk 25 sn, rc 2. 268 zaman kaydı olan kapının 264'ü sıfırla çıktı. Beş ana kapı geçti. Dört kırmızı ve bunlara ait sekiz tanı dizini var. Yeniden tam takım öncesinde her birini ayrı koştum.

- `arm_smp_asiri` KVM 19. turda 14.307, `arm_smp_kilit` TCG sekiz vCPU 14.378 yazımda konuk zaman sınırına geldi. İkisinde de kayıp 0.
- `bm_x86_boru` Dalga 56 grubunda self 39. süreci bitirdi. Aynı 15 saniye içinde ikinci süreç ve istem gelmedi.
- `bm_x86_acilis_suresi` ilk ölçümde iki derleyici de 650 ms üstündeydi. Tekrarında sessizlik sağlanmadı. C 619,3 / 499,9 ms, self 698,5 / 507,0 ms (konak / konuk).

### Ara takımın kırmızı kapıları

- Aşırı abonelik 3/3 ve 60 tam KVM turu geçti. Boru 3/3, her birinde C ve self 41 program ve bir ret doğruladı. D56 süreçleri tek tek hazır istemine kadar bekleniyor.
- Normal ARM kilit ilk 3 çağrıda 1/3. Konuk zaman aşımında ilerleme ve bilet denetimi ekledim. Karar koşumu da tamamlanmazsa kırmızı. Tüm hataları tekrar kapsamına alma mutasyonu rc 2. Dalga 49'un kısmi bilet ve ilerleme testleri 7/7 geçti.
- Açılışta ölçümler sıraya alındı. İlk iki tekrar kararı hâlâ kırmızıydı. İzinli yüksek kapasiteli CPU'larda yinelenen kapı 3/3, altı ölçümde yeniden koşum yok. C 491,2 / 477,1 / 477,8 ms ve self 543,9 / 539,1 / 538,3 ms. Ters CPU seçimi mutasyonu rc 2, geri alınca araç 14/14, açılış kararı ve Dalga 64 tekrar sınırı geçti.
- Yalnız sıralama yapılan sürümde üçüncü self kararı da 673,8 ms ile kırmızı kaldı. Kapasite seçiminin dayandığı üç ayrı yerleşim deneyi bulgularda. Her yeni açılış ölçümünde seri devir ve hazır istemi arasındaki sürenin tamamı korundu.
- Ortak kilitte son ARM kilit ölçümü 75 / 92 / 90 sn ile 3/3, yeniden koşum gerektirmedi. Altı sekiz-vCPU hücresinin tamamında 16.384 yazım, kayıp 0. Ölçüm bir makine sessizliği garantisi taşımıyor.
- Seçici tabanı `687233a5`, 10 kapı rc 0. Seçici sırasında ilk açılış ölçümünde C ve self sınırı aştı. 1203 sn içinde sessizlik sağlanmadı. Mevcut tek tekrar hakkıyla C 484,3 / 399,7 ms, self 545,9 / 429,9 ms ölçüldü (konak / konuk). Sınır 650 ms.

## Ek havuz

- `--ikiye-bol IYI KOTU` geçici bir Git deposunda, her aday için ayrı kaynak diziniyle çalışıyor. Yedi commit'lik yapay geçmişte iki turdan biri kırmızı olan ilk commit yüksüz bulundu. İndeks, yerel değişiklik ve HEAD korundu. Yanlış imza, eksik hedef, atlama ve hatasız kötü uç aday üretmedi. Kırmızıyı yok sayma mutasyonu make rc 2, geri alma 18/18.
- Yük duyarlılığı tablosu bölüm 9'da üretildi. Araç artık sınıf ekli takım zamanlarını da okuyor. Ara takım kaydını kendisiyle karşılaştırınca 264 kapı tam 1,000, dört başarısız kapı ayrı raporlandı. Ara takımın beş ana kapısında seri/QMP, veri ve sayaç işaretleri tam. Ek PPI satırının eksik CNTV örneğini gizlemediği sınandı. 100 günlük, 5 oran ve 10 süre satırı yeniden doğrulandı.
- Seçici tabanı `cc0d86eb`, 3 kapı rc 0. BELGE15 iki derleyicide 6 kaynak ve 174 komut.

## 11. Birleştirme ve teslim

20.12 22.29, `origin/main` (`c99c72fc`) ile birleşim `59f36e28`. Tek çakışma Dalga 71'in kaldırdığı ortak haritadaydı. Dalga 74 kurallarını `test/kapi_haritasi.d/74-yuk.tsv` içine taşıdım. Kapı kaydı başlangıç tabanındaki kök Makefile'da. Seçici, kayıt (290 kapı), kapsam, yüzey ve yük araçları rc 0. Üretilen 59 dosya güncel. Bekleme envanterinde yalnız bir satır numarası değişti.

## Son tam takım

20.12 22.30 sıraya giriş, 22.57.56–21.12 00.00.42 çalışma. `e3d1a457` üzerinde `make -j10 --output-sync=target test_tumu_olcum`, 1 sa 02 dk 46 sn, rc 2. Zaman kaydı olan 270 kapının 269'u geçti, yeni geçici dizin ve açık atlama yok. İlk takımın dört kırmızısı geçti. Açılışın tekrar medyanları C 479,9 / 400,7 ms, self 521,2 / 417,1 ms. Beş ana kapının tüm işaretleri tam. TCP C 141/141 ve self 140/140. ARM oranları 99,87 / 99,88 / 94,36 Hz.

Tek kırmızı `calistir_arm_smp`. G26 paralel asal kapısı geçti. G37 TCG GICv2 dört CPU'da 74,8 Hz, 1800 sn sessizlik beklemesi sonrası 66,2 / 59,1 / 63,8 / 68,5 Hz. Aynı imajın üç ayrı taramasında 12 hücrenin sırasıyla 4, 2 ve 4'ü bant dışı. Tümü çok CPU'lu TCG. Onarımda ilk MTTCG koşumu aynen kaldı. Yalnız bant dışı ve ölçülen çekişmede tek tekrar, konuk saatine göre aynı 75–125 Hz sınırında. Eşiği 50 Hz'e gevşeten mutasyon make rc 2, geri alma 20/20.
- Onarım sonrası normal `make calistir_arm_smp` tek başına 3/3, 69 / 69 / 67 sn. Her turda 12 hücre, her hücrede DTB/QMP/seri ve tüm CPU'larda en az 50 yeni kesme. Üç turda sırasıyla 3, 3, 2 TCG hücresi tek tekrarla geçti. KVM tekrarı gerekmedi.
- Ek havuzun kilitli `paralel` denemesi de beklenen ilk kırmızı commit'i verdi. Beş aday, on tur. Her turdaki 20 işçinin tümü için çıkış kaydı bulundu.
- Son takım sürerken Dalga 73 ana dala girdi. `f1e35e3a` ile ikinci birleşim `b6710242`. Dalga 73 de aynı paket yarışını gidermişti. Dalga 74'teki tam yanıt eşitliğini korudum. Yeni tabanda `make calistir_bm_x86_paket` rc 0, C ve self yerel kurulum, HTTP, FAT32 ve büyük paket işaretleri tam. Envanter değişmedi. 32 dosyalık fark kapsamda, görev metni ilk haliyle aynı.
- Bölüm 11 seçicisi `make test_secili TABAN=59f36e28`, 19 kapı. İlk seçim rc 2, `calistir_derleme_olcum` süre oranı 11,99. Tekil kapı 3/3 geçti. Aynı seçim rc 0, oran 3,75. ARM SMP 12 hücrenin tamamını doğruladı. Beş çok CPU'lu TCG hücresi sanal saatte, sekiz CPU'lu KVM mevcut çekişme kuralıyla tek tekrarda geçti.
- Lint ilk çalıştırmada Dalga 74 görevini, Makefile kaydını ve harita parçasını tanımadı. Dalga 43 envanterine görev commit'i ve ilgili kapsamı kaydettim. Yanlış görev commit'i mutasyonu rc 1. On üç yasak yol örneği reddedildi. `make -f tests/drivers/Makefile.drivers lint` rc 0. Envanter eklenince son fark 33 dosya oldu.
- Dalga 73 ile birleşmiş kodda beş ana kapı bir kez daha normal kipte geçti, tüm günlük işaretleri tam. ARM 99,87 / 99,88 / 96,16 Hz, TCP 135/135 ve 141/141, KVM hızlanması 2,325. İki tam takım sınırı uygulandı. Son düzeltme ve ikinci birleşim sonrasında tam takım yeşili henüz doğrulanmadı.
- Kapsam kaydı sonrası seçici tabanı `2e6b9a85`, 3 kapı rc 0. BELGE15 iki derleyicide geçti.
