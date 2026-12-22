# Dalga 78 • H5

## A — Yük ve ölçüm

Taban e687edbd, görev b6149f85. Kök Makefile her zaman tam takımı
seçtiğinden takım bağlantısı ayrı 2888a87e commit'inde. Seçici tabanı
bu commit. Tam takım teslim öncesine ayrıldı.

- Envanter ve eşikler [süre notunda](codex78_sure.md). AST taraması 3740
  kapı/kaynak çifti buldu (geçişli tüketiciler dahil). Kapı kayıt
  denetimi 297 kök, 34 gerekçeli dış kapı.
- 20 yerel meşgul süreçle ilk taramada KVM hızlanması 0,746.
  TCG sekiz CPU 9,008 sn, 16384/16384. KVM 12,088 sn'de
  13288/16384 ve sıfır kayıp ile süreye takıldı. Deneyin 400 sn
  sınırı x86 derlemelerini de kapsadığı için ilk tarama tamamlanmadı.
  Yük süreçleri kapandı. Hazır kemgu çıktılarıyla yeni 20 süreçli
  ölçüm 66,34 sn sürdü. Boru 10000 satır ve fsck geçti. Açılış
  host/konuk 705,4/581,1 ms, çekişme 7, OLCULEMEDI. Bekleme ve
  tekrar sıfır. Eski kararın bu değerlerde açacağı 1200 sn'lik
  pencere kaldırıldı. Bu üst sınır fiilî kazanç olarak sayılmadı.
- Gerçek TCG konukları, her mutasyonda grep 1. Bilet 100'ün
  yazımı atlanınca 4095/4096, BSP durunca 21,020 sn'de 2048/4096
  ve [0,2048] ile kırmızı. Ayrı geçici dizinlerde derlendi.
  Beşinci takımın reddini altıncıya kaydırma ve sessiz eşik
  reddini kapatma (grep 1'er) test_bes ve test_sessiz'de kırmızı.
  Beş yeni birim testi, 25 yük testi ve calistir_acilis_karar geçti.

- İlk seçicide temiz çalışma ağacında boru kâhininin Dalga 55
  karşılaştırması için build/kdl_runtime.o eksikti. Var olan hedef
  sürücü alt Makefile'ında boru önkoşulu oldu. Yeniden koşuda
  KEMGU_ELF_ONBELLEK=1 ile takımın içerik anahtarlı önbelleği kullanıldı.
- Seçici tekrarında 13 hedef. Köprü kartı ve 316 test yeşil.
  Sekiz CPU 16384/16384, TCG 8,609 ve KVM 19,302 saniye.
  36 asal ölçümü, hızlanma 2,816, CPU meşguliyeti 1,00 ile
  OLCULEMEDI. İlk koşunun açılış medyanları kemgu 801,4/630,9,
  codegen 779,4/606,4 ms. İki derleyicide tekrar 0/1.

- A tekrarı 14 dk 59,49 sn, rc=0, iki kez altı BORU OK.
  Yük altında PPI, hızlanma ve açılış ölçülemedi.
- Aynı yük medyanlarını karar işlevlerine verdim. Eski yöntem
  12 sn'ye kısaltılmış pencerede 13,296 sn, yeni yöntem 0,000055 sn
  sürdü. Bu sadece karar süresidir. Sessiz girdiyle gerçek 700 ms
  gecikme (grep 1) 700,1 ms ölçüldü ve reddedildi. Fiziksel konak
  bu sırada sessiz değildi, çekişme girdisini testte sıfır verdim.

## B — Kabul

- `make calistir_g6_kabul_prova` ilk iki imajla 124,04 ve 124,79 sn.
  Her birinde 10 GEÇTİ, 4 ÖLÇÜLMEDİ. 32'şer DAYANIM örneği,
  144 ve 169 TCP kapanışı, iki eğim de sıfır. QEMU iki blok
  aygıtında sıfır yazma işlemi, sıfır yazılmış bayt ve değişmeyen
  imaj özetleri gösterdi. Saat denetimi konuğun monoton ağ saatidir.
- RAM yazmayı atlama, bayt eşitliği yerine sadece boy kontrolü,
  hazır işaretini yok sayma ve bir iç disk yazısına izin verme
  mutasyonları (grep 1'er) yalnız kendi satırında kırmızı.
  Üç birim testi var. Kesinti, farklı açılışın reddi ve sanal
  saatle iki saatlik planın dönüşümü de sınandı.
- Kök kayıt 298, gerekçeli dış kapı 35. Üretilen 59 dosyadan
  yalnız sürücü tablosu ile kapı yüzeyi değişti. Seçici tabanı
  c2701633, 17 hedef. Uzun kipi fiziksel makinede çalıştırmadım.
- DHCP öncesinde seri okuma katmanına EOF ekleyerek ikinci deneme
  yaptım. İki canlı QEMU oturumunda da önceki RAM kanıtı aynen
  korundu. Sürdürme dahil 80,37 ve 83,26 sn, rc=0.
- Seçici 5 dk 51,54 sn, rc=0, köprü 316/316.

## C — Taşıyıcı kaybı

- Belgelerden `KEMGU_OS_Ag.md` Intel DHCP yolunda etkin TCP'nin
  hatayla kapanmasını ve yeniden kira alınmasını öngörüyor.
  e1000e model 2'de I219 ile ortak yolu denedim. Statik adres
  toleransını ve fiziksel I219'u bu deney kapsamıyor.
- Yalıtılmış ağda yerel yankının baytlarını okuduktan sonra
  yanıtsız ARP'nin kuyruğa aldığı gönderimi QMP'de gördüm.
  Bağlantı kesilince adres ve kira durumu sıfıra indi. Tek TCP
  hatası oluştu. Etkin yuva ve ARP tampon sayıları 1 → 0.
  Taşıyıcı dönünce DHCP aynı IP'yi farklı işlem kimliğiyle aldı.
- Mutasyonda bağlantıyı açık bırakınca kira silinmedi ve 5 sn'de
  kırmızı. `grep -Fc` ile kapatma sayısı 1 → 0, açma sayısı 1 → 2.
  Pozitif iki tur geçti. Kök kayıt 299, bellek tablosu 184.
- Seçici tabanı e2c51ca0. Ayrı bir sürücü düzeltmesi gerektiren
  bir sapma gözlemedim.
- Tekil kapı 119,61 sn. Isınma sonrasından 50. kopmaya kadar her
  10 turda sonuç aynı. Sıra TCP yuvası, bekleyen tampon, boş
  fiziksel çerçeve, çekirdek ve kullanıcı yığını (bayt).

| Derleyici | İlk ve son ölçüm | 50 tur (sn) |
|---|---|---:|
| kemgu | 0, 0, 110491, 1206464, 0 | 118,67 |
| codegen | 0, 0, 110432, 1337664, 0 | 118,98 |

Sekiz seçili hedef 4 dk 56,90 sn, rc=0. İkinci 50 tur 119,95 ve 120,50 sn.

## D — Teslim denetimi

- `git merge origin/main` (2e36cbe2). İki üretilmiş haritanın
  çakışması `make uretilenler_yenile` ile giderildi. Birleşmeden önce
  kapsam ve dokunma listesi 67 yolu kabul etti. Deneme listesinde
  `src/bad.c` eklenince (grep 1) rc=1. Dosya oluşturulmadı.
  Claude'un b6149f85 görev dosyası değişmedi.
- Son taramada kök takım dışında kalan Dalga 27 TSC deneyi de
  çekişmede 1200 sn bekliyordu. 420 ms eşiğini koruyup bu
  tüketiciyi de aynı ölçüm kaydına aldım.
- Açılış başarısızsa kabuğa komut göndermeden tabloyu sonlandır.
  Sürdürmede de aynı kural geçerli. Masaüstü hazır işaretinin
  yokluğu ayrıca kendi satırını kırmızıya çeviriyor.
- Bu korumayı kapatma mutasyonu (grep 1) test_gecersiz_acilis
  içinde fazladan `yaz` komutuyla kırmızı. Pozitif denetim ve
  dört kabul birim testi geçti. Önceki dört mutasyon yine kırmızı.
- Sürücü alt takımında `calistir_dalga27_acilis` konuk 663,8 ms,
  çekişme 16, OLCULEMEDI. `make test_secili TABAN=139a7084`
  7 hedef 3 dk 17,61 sn, rc=0. İki imzalı prova 81,33 ve 83,62 sn.

## Son tam takım

`dd8697d7` üzerinde yalnız bir kez
`make -j10 --output-sync=target test_tumu_olcum` koştum. Öncesinde
7 geçici dizin silindi. Python önbelleği yoktu. Ortak sıra
17.15.18–17.40.17 (24 dk 59 sn), takım 17.40.17–18.19.34.
Rapor 39 dk 16 sn, 281 zamanlanmış kapı, %95,5 paralellik, rc=0.
Kayıt denetimindeki kök hedef sayısıyla süre raporundaki bölünmüş
ve zamanlanmış tarif sayısı farklı. Yeni geçici dizin kalmadı.

- İki ölçüm eksik. `calistir_bm_x86_acilis_suresi` 625,2/517,2
  ve 788,9/589,8 ms, çekişme 9 ve 12. İki tekrar sayısı da 0.
  `calistir_arm_smp_paralel` 1,080, CPU 1,00. İki kapı da art arda
  ilk takımda eksik. PPI, bilet kilidi ve boru işlevsel denetimleri
  geçti. Performans eşiklerini değiştirmedim.
- Kabul kapısı 82,05 sn. Her iki tabloda 10 geçti ve dört donanım
  satırı ölçülmedi. Kopma 120,42 sn, her iki derleyici 50/50.
  İki yeni kapı toplam 202,47 sn. Süre raporunda 17 bütçe uyarısı
  var. Tavanları yükseltmedim.
- Ek havuzun değişiklikleri bu koşudan sonra, kendi kapıları ve
  seçiciyle doğrulanır. İkinci tam takım entegrasyon betiğine ait.

## Ek 1 — ARM64 virt kabulü

- Aynı `kabul.py` içindeki ARM provası, iki derleyicide açılış,
  RAM yazma/okuma/silme, DHCP, 1024 bayt TCP ve DNS/saat
  satırlarını geçti. ARM kabuğunda `ag saat` yok. Süreyi ağ saatine
  bağlı üç saniyelik DNS kaydının görünmesi ve düşmesiyle sınadım.
  G6 donanımı, GOP ve DAYANIM bu beş satıra dahil değil.
- İki VirtIO FAT bölümü. KEMRAM73 kaynak imajının özeti aynı
  kaldı. QMP sıfır yazma işlemi ve bayt gösterdi. Beklenen DNS
  adresini .18 yapınca (grep 1) .17 yanıtı yalnız ilgili satırda
  kırmızı. Pozitif iki tablo 5/5. Tekil kapı 45,33 sn.
- `make test_secili TABAN=54fd65ce` 9 hedef, 4 dk 04,62 sn,
  rc=0. 300 kök hedef ve 35 gerekçeli dış hedef. Bu koşuda
  x86 kabulü de iki derleyicide doğrulandı.

## Ek 2 — On en uzun kapı

Tek tam takımın `build/zaman.tsv` ve `build/kosucu/olcum/profil.json`
kayıtları. Süreler saniyedir. CPU sütunları örneklem toplamıdır.
Paralel alt süreçler nedeniyle duvar süresinden yüksek olabilirler.

| Kapı | Duvar | QEMU CPU | LLVM CPU | Python CPU | Yazılan MiB |
|---|---:|---:|---:|---:|---:|
| calistir_kem_os_arm_ag | 830,90 | 138,58 | 232,79 | 11,56 | 990,48 |
| calistir_bm_x86_boru | 581,90 | 589,85 | 5,97 | 40,06 | 2991,99 |
| calistir_cekirdek_onbellek | 443,94 | 0,00 | 252,01 | 0,99 | 888,31 |
| calistir_bm_x86_klavye16 | 348,64 | 353,18 | 1,47 | 20,86 | 674,91 |
| calistir_bm_x86_ekran_fare_bolum_self_ps2 | 341,54 | 123,28 | 0,42 | 19,18 | 5221,57 |
| calistir_bm_x86_ekran_fare_bolum_c_ps2 | 333,81 | 117,88 | 0,48 | 19,34 | 4626,35 |
| calistir_bm_x86_uefi_kabuk | 312,19 | 116,23 | 0,77 | 28,28 | 1927,46 |
| calistir_bm_x86_disk | 292,93 | 512,82 | 2,51 | 32,92 | 6196,22 |
| calistir_bm_x86_duzenle | 283,85 | 149,00 | 0,88 | 46,28 | 3942,53 |
| calistir_kem_os_pc_matris_mbr | 278,48 | 218,98 | 1,41 | 39,96 | 5537,11 |

- Tam takım sırasında ilerleyen `origin/main` (cc6233b2) ayrıca
  a987d408 ile birleşti. Tek çakışma üretilen kapı yüzeyindeydi.
  59 çıktıdan yalnız bu dosya yenilendi. Dalga 78'in elle
  değiştirdiği dosyaları ve main'e göre PR farkını ayrı denetledim.
- İlk sıradaki ARM ağ kapısının son iki derleyici dizisi artık
  birbirinden bağımsız geçici dizinlerde aynı anda çalışıyor.
  Bellek tablosundaki iki konuk sınırı korunuyor. Bir dizide token
  ardından LLVM ve IR sırası değişmedi. İki işin dönüşü de
  denetleniyor. Ölçülen 505,75 ve 444,30 saniyenin 444,30 saniyesi
  örtüştü. Bu, seri koşuya karşı bire bir kazanç ölçümü değildir.
- Boru, klavye, düzenleyici ve PC matrisi gibi imaj tüketicilerinde
  ortak GPT/MBR kopyası, dosya sisteminin boş bildirdiği tam blokları
  atlıyor. Destek yoksa aynı bayt denetimiyle ilerliyor. 64 MiB FAT,
  üç kez 21 kopya. Önceki medyanlar 21,45 / 21,04 / 22,88 ms,
  yeni medyanlar 0,399 / 0,399 / 0,408 ms. Her grupta kaynak ve
  hedef baytları eşit. Artık konumuna bir bayt ekleme mutasyonu
  (grep 1) iki testi de kırmızıya çevirdi. Pozitif yük takımı 27/27.
  Yalnız kopya süresini ölçtüm. Tüm kapılarda aynı kazancı
  varsaymadım. Önbellek kapısındaki farklı kaynaklarla zorunlu
  derlemeler ve donanım olay süreleri korundu.

### Ek seçicide yeniden doğrulama

İlk `make test_secili TABAN=a987d408` on hedefte 11 dk 10,82 sn,
rc=2. codegen onuncu kopmada geçici 65616 bayt fazlalık gösterdi.
Ayrı 15 tur × 6 örnekte iki kez yeniden ürettim. C78-004 ve
C78-005 ayrıntıları [bulgularda](codex78_bulgular.md).

- İki ayrı konuk tikinde aynı kabuk turu ve aynı ölçüm gerekli.
  Kalıcı 65616 bayt artış (grep 1) iki tur sonra 1337664 ≠ 1403280
  ile kırmızı. Tekil kopma deneyi 120,03 ve 124,42 sn, iki kez 50/50.
- Ara tabloyu yanlış akışa gönderme (grep 1) test_kopma içinde
  kırmızı. Pozitif kabul 4/4. Tekil PXE 81,79 ve 84,84 sn,
  iki ayrı tabloda dört donanım ölçümü eksik.
- İkinci seçicide iki x86 kabulü 76,80 ve 78,02 sn. Her iki ARM
  tablosu 5/5. Bağlantı 119,75 ve 120,53 sn, ilk ve son kaynak
  ölçümleri bire bir aynı. Kayıt 300 kök ve 35 gerekçeli dış kapı.
  QEMU bellek tablosu 185 kapı, üretilen 59 dosya güncel.
- `make test_secili TABAN=a987d408` tekrarı 10 hedef, 9 dk 06,03 sn,
  rc=0. MBR matrisi 36 örnek, iki derleyicide 177 belge komutu,
  ARM token, LLVM ve Dalga 56 denetimleri geçti. Son iki ARM iş
  dizisi 412,24 ve 384,62 sn, birlikte 412,25 sn sürdü.
- Son kapsam kontrolü cc6233b2'ye göre Dalga 76 mirası dahil 71 yol.
  Görev dosyasında b6149f85'e göre fark yok. İkinci tam takım
  çalıştırılmadı.
