# Dalga 40 ilerleme

## 1. Ölçüm tabanı

- Ölçümlü yerel make ile bölünmüş takımın işçileri kaynak bilgilerini ve
  beş saniye aralıklı CPU örneklerini saklıyor. Rapor, her makinenin ölçülen
  önkoşul zincirini kendi günlüklerinden hesaplıyor.
- Kapılar: koşucu birim ve taşıma testlerinde 24 geçti, ShellCheck aracı
  bulunmadığı için 1 test atlandı. Sınıf denetimi 252 kapı buldu. İki
  işbirlikçi tarif, ölçüm sarmalayıcısı üzerinden aynı make iş sunucusuna bağlandı.
- Mutasyon: CPU boşta hesabından I/O bekleme sayacı çıkarıldığında test,
  beklenen %50 yerine %75 doluluk gördü ve kırmızıya düştü.
- Taban koşumları 11 Aralık 2026 saat 20:44'te başladı. Ham veriler çalışma
  ağacındaki `build/codex40-taban/` altında. İlk yerel koşum 31 dk 41 sn,
  rc=2, 242 tarifli kapı (240 yeşil, 2 kırmızı) ve 10 şemsiye. İki
  kırmızı kapı için üçer bağımsız tekrar ayrıldı. İlk bölünmüş koşumda
  x86 işçisi 12 CPU ve 23.037 MiB görmesine rağmen `-j1` seçti.
- İki kırmızı kapı Spark'ta ayrı ayrı 3/3 geçti. Tek kapı
  medyanları `calistir_arm_smp` için 32,85 sn ve
  `calistir_bm_x86_acilis_suresi` için 37,44 sn.
- Üç yerel taban örneği tamamlandı. Duvar süreleri 31 dk 41 sn
  (rc=2), 28 dk 33 sn (rc=0), 19 dk 41 sn (rc=0). Medyan 28 dk 33 sn.
- İkinci bölünmüş taban 1 sa 26 dk 20 sn'de SSH zaman aşımıyla
  sonlandı. Spark tarafı 4 dk 39 sn'de geçti. x86 tarafının son
  kısmi kaydında 40 kapıdan 7'si kırmızı ve ortalama CPU doluluğu
  %10,6. Ayrıntılar `build/codex40-taban/2-bolunmus/` altında.

## 2. Çalışma anında bellek kabulü

- İşçi sayısı CPU kotasından seçiliyor. Ölçümlü yerel ve bölünmüş takım
  tarifleri QEMU başlatmadan önce kendi konak havuzlarından
  `bellek.tsv` payını alıyor. Canlı paylar kilit altında toplanıyor.
  Süreç ve payı devralan alt süreçler kapanınca işletim sistemi kilidi bırakıyor.
- Kapılar: süreçler arası kapasite, paralellik ve süreç ölümü testleri
  geçti. İki işlik gerçek make sarmalayıcısı sahte konuklar için tek
  paya sırayla erişti. Bellek tablosu denetimi karma ARM/x86 kapısı dahil
  147 kayıt buldu.
- Mutasyon: etkin payların toplamını kabulden çıkarınca 12 MiB havuzda
  8 + 6 MiB eşzamanlı kabul edildi ve kapasite testi kırmızıya düştü.

## 3. Yerleşim ve iş sayısı

- Yerleşim ortak kapı önkoşullarını tek konakta tutuyor. Belleğe sığan
  grupları, geçmiş grup süresini ve her makinenin make iş sayısını
  kullanarak en uzun gruptan başlayıp yerleştiriyor.
- Gerçek koşucu denetiminde 12 CPU ve 8.333 MiB konuk havuzu ölçüldü.
  Geçmiş yerel sürelerle Spark'a 182, koşucuya 70 kapı atandı.
  Geniş PC matrisi ve karma ARM/x86 kapısı Spark'ta kaldı.
- Kapılar: 29 koşucu testi geçti, ShellCheck aracı gereken 1 test atlandı.
  Yerleşim denetimi gerçek 252 kapıyı çakışmasız kapsadı.
- Mutasyon: uzak konak bellek süzgeci çıkarıldığında 12.288 MiB'lik
  kapı 8.701 MiB havuza atandı ve yerleşim testi kırmızıya düştü.
- Spark'ta 24 temsilî kapı ile `-j10`, `-j14` ve `-j18` üç döner sırada
  ölçüldü. ARM SMP, ARM zaman oranı ve x86 açılış süresi kâhinleri
  matrise dahil. Kayıtlar `build/codex40-is-matrisi/` altında.
- Dokuz denemenin tamamı geçti. En düşük medyanı veren `-j10` seçildi.

| Spark işleri | Tekrarlar (sn) | Medyan (sn) |
| --- | --- | ---: |
| 10 | 52,19 / 130,63 / 93,41 | 93,41 |
| 14 | 96,91 / 97,30 / 1.246,33 | 97,30 |
| 18 | 989,03 / 1.291,95 / 103,76 | 989,03 |

Yavaş örneklerde eşzamanlı tam takım sırasında ARM SMP sessiz yeniden
ölçüm bekledi. Bu tablo 24 hedeflik matrise aittir.

### Ara tam takım 3

`cb1f9b6b` kaynaklı ayrı test ağacında
`make -k -j10 --output-sync=target test_tumu_olcum` 21 dk 25 sn'de
geçti. 242 tarifli kapı yeşil, 10 şemsiye kaydı var. Önkoşul atlaması
ve geride kalan geçici dizin yok. Spark CPU doluluğu %74,8, en uzun
kapı `calistir_bm_x86_ekran_fare` 7 dk 7 sn.

İlk bölünmüş taban 2 sa 9 sn'de aktarım zaman aşımıyla bitti.
`calistir_bm_x86_tcp_kayip` için KVM ve TCG ile üçer tek kapı
tekrarı başladı. Bölünmüş ara tam takım bu tekrarların ardından gelecek.
Komutlar ve sonuçlar `build/codex40-ara3/` altında tutuluyor.

İlk KVM ve TCG tekrarında aynı TCP canlılık tanısı alındı. WSL2
tabanında kırmızı görülen sekiz kapı grubu Spark'a atandı. Gerçek
kaynak ölçümü ve yeşil yerel geçmişle yeni plan 193 Spark ve 59 koşucu
kapısı içeriyor. WSL2 süzgecini kaldıran mutasyon yerleşim kapısını kırdı.
Altı tek kapı tekrarı kırmızıyla bitti. Bölünmüş ara takım
`11f065ff` kaynağı ve WSL2 yerleşim süzgeciyle başladı.
Spark tarafı 7 dk 51 sn'de rc=0 verdi. x86 işçisi 12 iş ve 8.694 MiB
konuk havuzu bildirdi. Spark tarafı tamamlandıktan sonra üçüncü yerel
taban tekrarına ayrı ağaçta başlandı.

Bölünmüş deneme 24 dk 55 sn'de rc=2 ile bitti. Tek kırmızı kapı
`calistir_bm_x86_disk`. WSL2/KVM'de hedeflenen yazı 79'dan sonra
konuk, QEMU durdurulmadan önce yazıyı bitirdi. Disk grubu Spark'a
alındı. Tek kapı tekrarları ve yeni bölünmüş ara takım sırada.
İlk tek kapı tekrarı aynı `(19, 79, [79])` tanısıyla kırmızıya düştü.
Sürücü takımının `test-drivers` ve `lint` hedefleri
`tests/drivers/Makefile.drivers` üzerinden geçti.
Disk kapısının üç KVM tekrarından ikisi kırmızı, biri yeşil.
Son kırmızı koşumun tanısı `(20, 80, [80])`. Her iki kırmızıda da
kesinti uygulanmadan yazı tamamlandı. `636a33fb` ile ikinci bölünmüş
ara tam takım başladı.

İkinci bölünmüş ara takım 22 dk 53 sn'de rc=2 verdi. Disk kapısı
Spark'ta geçti. Tek kırmızı `calistir_bm_x86_tcp_temel` oldu.
Üç tek kapı KVM tekrarı da kırmızı verdi. Bu kapı Spark'a alındı
ve `2b9e778e` ile üçüncü bölünmüş ara takım başladı.

Üçüncü bölünmüş ara takım 25 dk 53 sn'de rc=2 verdi. Spark tarafı
10 dk 34 sn'de geçti. Tek kırmızı `calistir_bm_x86_cok_surec_arka`
oldu. Çoklu süreç grubu Spark'a alındı. Tek kapı tekrarları başladı.
Altı tek kapı tekrarı geçti. Spark medyanı 160,29 sn, WSL2/KVM
medyanı 425,64 sn. USB kapanışı altı tek kapı tekrarında da
tamamlandı. `b9ae8494` ile dördüncü bölünmüş ara takım başladı.
Dördüncü bölünmüş ara takım 23 dk 17 sn'de rc=0 verdi. Spark
193 kapıyı 10 dk 36 sn'de, koşucu 59 kapıyı 23 dk 4 sn'de tamamladı.
241 tarif geçti, 10 şemsiye ve 1 önbellek kaydı ile 252 kapı
kapsandı. İki zorunlu ara koşum yeşil.

## 4. En uzun sekiz kapının bölünmesi

- 3. bölümdeki yerel tam ölçümde APIC 278,9 sn ile dördüncü sıradaydı.
  Bu ölçümün ilk sekizi 30 bağımsız tarife ayrıldı. Önceki sekiz hedef
  tüm bölümlerini çalıştıran şemsiye hedefler olarak çağrılabiliyor.
- Önceki Make tariflerinden alınan `tests/kosucu/kapsam40.tsv`
  yeni tariflerin 196 kâhin kaydıyla birebir eşleşti. İlk PS/2
  konuklarında pencere ve terminal denetimleri, her derleyicide
  birer kez çalışıyor. APIC'in dört ELF olumsuz senaryosu iki
  derleyicide de korunuyor.
- Mutasyonda APIC'in self-host bölümü şemsiyeden çıkarıldı. Kapsam
  denetimi 10 normal açılışı ve 4 olumsuz ELF iddiasını eksik buldu.
- İkinci mutasyonda dört süreç şemsiyesinin 6–10. açılışları yerine
  1–5. açılışları yinelendi. Toplam sayı aynı kaldı, envanter 40 eksik
  ve 40 fazla kayıt buldu.
- Kapı kaydı, kaynak yüzeyi, seçici, bellek tablosu ve paylaşım
  denetimleri geçti. Şemsiye süre bütçeleri ilk bölümün başlangıcından
  son bölümün bitişine kadar denetleniyor.
- Sekiz şemsiye, Spark üzerinde `-j10` ile üç kez geçti. Duvar
  süreleri 418,17 / 417,40 / 417,40 sn, medyan 417,40 sn.

## 5. Gerçek zaman beklemeleri

- `calistir_bm_x86_heap_uzat`, OOM deneyi sırasında QEMU seri
  çıktısını borudan okuyor. Bekleme `PANIK: dizi buyutulemedi`
  geldiğinde bitiyor. İki derleyicinin gerçek konukları, 120 sn üst
  sınır ve seri tanı kaydı korunuyor.
- Kapı Spark'ta eski ve yeni biçimiyle üçer kez geçti. Medyan
  3,666 sn'den 3,345 sn'ye indi. İki parçada gelen belirteç de yakalandı.
- Mutasyonda OOM başlatma argümanı çıkarıldı. Her iki derleyicinin
  gerçek konuğu olağan biçimde kapandı ve kapı iki panik işaretini
  eksik bularak rc=1 verdi.

## 6. Derleyici kurulumu

- Dört bootstrap bölümü C ile kurulan ilk ikiliyi paylaşıyor.
  İlk IR anahtarı C derleyicisinin baytları, kök ve içe aktarılan
  KEMGU kaynakları ile IR'yi etkileyen derleyici ortamını kapsıyor.
  Korpus karşılaştırmaları ve iki neslin sabit nokta deneyi her
  test çağrısında yapılıyor.
- Make grafiğinde 13 C konuğu kendi derleyicisi hazır olduğunda
  çalışabiliyor. Self-host eşleri `build/codegen` önkoşulunu kullanıyor.
- Paylaşılan ilk ikilinin soğuk kurulum medyanı 0,951 sn,
  sıcak denetim medyanı 0,087 sn. Üretilen IR, aynı C derleyicisinin
  `build/codegen.ll` çıktısıyla bayt bayt eşleşti.
- Mutasyonda içe aktarılan modüller anahtardan çıkarıldı. Boyutu ve
  mtime değeri aynı bir modül değişikliğinde yeniden üretim
  gerçekleşmedi ve önbellek testi kırmızıya düştü.
- Dört bootstrap kâhini, on C dosya gezgini konuğu ve 33 koşucu
  birim testi geçti. ShellCheck aracı gereken bir test atlandı.

İlk soğuk ara ölçümde C dosya bölümü 7,3 sn'de başladı. Ortak
`build/codegen` bağlantısı 295,5 sn'de, bootstrap IR tarifi 215,4 sn'de
başladı. Bootstrap, codegen ve disk kökleri tam takım sırasının
başına alındı. Kapı ve kapsam denetimleri aynı 282 kapıyı doğruladı.
İkinci soğuk ölçümde öncelik değişikliğinden sonra bootstrap IR'i
18,1 sn'de başladı ve 18,6 sn'de hazırdı. Bağlantı yine 295,5 sn'ye
kaldığı için bootstrap IR denetimi ve bağlantı tek make tarifine
alındı. Kapsam ve sabit nokta kapıları bu tarifle geçti.

### Ara tam takım 6

Birleşik tarifli `3c717e65` kaynak ağacında
`make -k -j10 --output-sync=target test_tumu_olcum` 23 dk 20 sn'de
geçti. 264 tarifli kayıt yeşil, 18 şemsiye dahil 282 kapı kapsandı.
Önkoşul atlaması ve geride kalan geçici çalışma dizini yok.

x86 koşucusunun bağlantısı ikinci taban tekrarı sırasında saat
03.24'te kesildi. 2222 numaralı porta yeni SSH bağlantıları zaman
aşımına uğradı. Bağlantı 04.03'te döndü ve bölünmüş ara tam takım
başladı. İlk bölünmüş deneme 21 dk 46 sn'de rc=2 verdi. Spark tarafı
11 dk 8 sn'de geçti. Tek kırmızı WSL2/KVM üzerindeki
`calistir_bm_x86_http` kapısıydı. Konukta `b` tuşu için 8 saniyelik
tüketim sınırı doldu.

HTTP kapısı WSL2'li yerleşimde Spark'a alındı. Bu yönlendirmeyi
kaldıran mutasyon, geçmiş süresi yüksek HTTP kapısını WSL2'ye
atadı ve yerleşim denetimini kırdı. Tek kapı tekrarları ve yeni
bölünmüş doğrulama sıraya alındı. HTTP kapısı Spark'ta üç geçerli
tek kapı tekrarında ve WSL2/KVM'de üç tek kapı tekrarında geçti.
Medyanlar 156,50 ve 342,38 sn. Spark'taki bir denemede tanı toplama
betiği etkin çalışma dizinini taşıdı. O deneme ölçümden çıkarıldı,
betik düzeltildi ve deneme yeniden koşuldu. İkinci bölünmüş
doğrulama 04.42'de başladı.

`make -k -j10 --output-sync=target test_tumu_bolunmus
KOSUCU=ssh://bakva@192.168.1.108:2222`, `124a3748` kaynağıyla
22 dk 23 sn'de geçti. Spark 204 kapıyı 12 dk 14 sn'de,
koşucu 78 kapıyı 21 dk 55 sn'de tamamladı. 264 tarifli kapı
yeşil ve 18 şemsiye kaydı var. 6. bölümün iki zorunlu kontrolü yeşil.

## 7. Varsayılan hızlı takım

- `make test_tumu_hizli`, `$XDG_CONFIG_HOME/kemgu/kosucu` ya da
  `~/.config/kemgu/kosucu` dosyasındaki adresi okur. Açık `KOSUCU`
  değeri önceliklidir. Ayar yoksa yerel ölçüm kullanılır. İlk SSH
  bağlantısı kurulamazsa neden yazılır ve tüm kapılar yerelde koşar.
- Koşucu testlerinde 36 geçti, ShellCheck gerektiren 1 test atlandı.
  Make entegrasyonunda ayarsız, ayarlı, açık yerel ve erişilemeyen
  koşucu örnekleri geçti.
- Mutasyonda ayar dosyasındaki adres yok sayıldı. Dosyadan seçim
  ve varsayılan ev dizini denetimleri kırmızıya düştü.

## 8. Konak süreleri, bağlantı ve doluluk raporu

- Planlayıcı Spark ve koşucu için ayrı kapı medyanları kullanır.
  Koşucu ölçümü eksikse aynı sınıfın ölçülen konak oranı uygulanır.
  WSL2 başlangıç profili 74 ortak kapıda 1,69 oranıyla üretildi.
  Önceki bölünmüş kontroldeki 78 uzak kapıya karşı yeni ilk plan
  WSL2'ye 58 kapı veriyor.
- SSH işçisi ayrık oturumda çalışır ve çıkışını atomik dosyada
  yayımlar. Geçici kopmada aynı iş sorgulanır. Bağlantı dönmezse
  sonucu doğrulanamayan kapılar Spark'ta, ilk Spark aşaması bittikten
  sonra aynı iş bütçesiyle yürütülür. Uzak kâhin hataları kırmızı kalır.
- Rapor her konak için CPU boşta eşdeğerini, diğer tarafı bekleme
  süresini, ölçülen önkoşul zincirini ve en uzun 10 kapının kendi
  makinesindeki zaman aralığını gösterir. Önceki başarılı konak
  medyanına göre 1,5 katı aşan süre uyarı olarak yazılır.
- Soğuk x86 karşılaştırmasında PVH alt make'i ortak nesneleri ikinci
  kez derleyebildi. Üst make grafiğine aynı ürünler eklendi. Ölçülen
  seri açılış ve OVMF kabuğunda WSL2 için kapı bazında TCG seçiliyor.
- Kapılar: 43 koşucu testi geçti, ShellCheck gerektiren 1 test
  atlandı. Sınıf ve bellek envanterleri ile 196 iddialık bölüm
  kapsamı değişmedi.
- Mutasyonlar: ortak süreye dönme, SSH yeniden bağlantısını kesme,
  yerel yedeği iptal etme, ilk 10 yerine 11 satır yazma, tam 1,5
  katı gerileme sayma, PVH ortak önkoşulunu silme ve TCG seçimini
  kaldırma ilgili denetimleri kırdı.

## 9. ARM TCG karşılaştırması

- Spark imaj denetimi, UART mock ve SMP iş kuyruğunun tarif toplamı
  üçer tekrarın medyanında Spark/KVM'de 0,502 sn ve WSL2/TCG'de
  0,648 sn. Altı örnekte de kapılar geçti. QEMU kayıtları Spark'ta
  GICv3/host, WSL2'de GICv2/Cortex-A72 gösteriyor.
- ARM taşıma varsayılanı kapalı kaldı. `KOSUCU_ARM_TCG=1` üç
  bağlı kapıyı ölçümlü yerleşime uygun kılıyor. KVM isteyen ARM
  matrisleri Spark'ta kalıyor.
- Mutasyonda opt-in kümesi ölçümden bağımsız koşucuya zorlandı.
  Yavaş koşucu örneğinde ARM kuyruğunu Spark'ta tutan test kırıldı.
- Gerçek SSH denemesinde başlatma ve durum yanıtlarına bağlantı
  hatası enjekte edildi. Her iki bağlantı yeniden kuruldu ve
  ayrık işçinin sıfır çıkışlı ARM sonucu toplandı.

### Ara tam takım 9

Spark ilk kontrolde 25 dk 55 sn'de geçti. 263 tarif yeşil, 18
şemsiye ve 1 önbellek kaydıyla 282 kapı kapsandı. ARM KVM paralel
asal ölçümünde ilk oran 1,046, ikinci oran 3,534 oldu. Aynı 1,50
eşiğinde, çekişme nedeniyle yeniden ölçümü bekleyen kapı 10 dk 28 sn
sürdü. Ham kayıtlar `build/codex40-ara9/yerel-1/` altında.

İlk bölünmüş deneme 19 dk 23 sn sürdü. Spark'ın 220 kapısı
14 dk 02 sn'de geçti. WSL2'nin 62 kapısı 18 dk 46 sn sürdü.
Tek kırmızı `calistir_bm_x86_ag_arac` oldu. WSL2/KVM'de `nc`
komutunun bitiş kâhini 35 saniyelik sınırda sonuç vermedi.
Bu kapı Spark'a alındı. UDP ve OVMF kabuğu da ölçülen Spark
süreleri nedeniyle Spark'a yerleştiriliyor. WSL2'ye atanan NVMe
kapısı TCG kullanır.

WSL2'nin 8.192 MiB isteyen NIC matrisi uzak işçinin son 112
saniyesini doldurdu. Planlayıcı artık bir kapının konuk havuzundan
aldığı payı make işi payıyla birlikte hesaba katıyor. Sonraki planda
NIC matrisi Spark'a geçti. Ağ aracı yönlendirmesini ve havuz
payını çıkaran iki mutasyon ilgili yerleşim testlerini kırdı.
46 koşucu testi ShellCheck dahil geçti.

Ağ aracı Spark, WSL2/KVM ve WSL2/TCG üzerinde üçer izole
tekrarda geçti. Medyanlar sırasıyla 66,36, 113,53 ve 119,79 sn.
Tam takımda görülen WSL2 canlılık hatası nedeniyle kapı Spark'ta.

İkinci bölünmüş deneme 15 dk 22 sn sürdü. NIC matrisi ve ağ aracı
Spark'ta geçti. Tek kırmızı WSL2/KVM üzerindeki ekran-fare
self-host USB bölümü oldu. Konuk, `c` tuşunun tüketimini 8 sn
içinde doğrulayamadı. Ekran-fare, dosya gezgini ve PS/2 paketleri,
daha önce ölçülen yüksek WSL2 süreleriyle birlikte değerlendirilip
Spark'a yönlendirildi. Ekran-fare yönlendirmesini kaldıran mutasyon
yerleşim kapısını kırdı. Kapı, üç izole WSL2/KVM tekrarında geçti.
Duvar süreleri 257,59 / 259,33 / 251,84 sn, medyan 257,59 sn.

İkinci Spark tam takımı `860aa1b7` ile 21 dk 55 sn'de geçti.
263 tarif, 18 şemsiye ve 1 önbellek kaydıyla 282 kapı kapsandı.
Geçici çalışma dizini kalmadı. Üçüncü bölünmüş deneme 15 dk 59 sn
sürdü. Ekran-fare Spark'ta geçti. WSL2/KVM'de paket kapısı `b`
tuşunun tüketimini 8 sn içinde, USB aygıt matrisi ise iki HID
raporunu 15 sn içinde doğrulayamadı. İki kapı Spark'a alındı.
Her yönlendirme tek başına kaldırıldığında yerleşim testi kırıldı.

`0bd15d38` ile dördüncü bölünmüş deneme **16 dk 16 sn'de geçti**.
Spark 228 kapıyı 14 dk 45 sn'de, WSL2 54 kapıyı 16 dk 05 sn'de
tamamladı. Paket, USB matrisi ve ekran-fare Spark'ta geçti. İki
konakta toplam 263 tarif, 18 şemsiye ve 1 önbellek kaydı var.
Sonuç Spark ve gerçek koşucudan alındı. 9. bölümün iki zorunlu ara
kontrolü yeşil. Ham dosyalar `build/codex40-ara9/` ve
`build/kosucu/run-3bu5aavu/` altında.

Paket ve USB matrisi WSL2/KVM'de ayrı ayrı üçer kez tekrarlandı.
Altı koşum da geçti. Paket tarifinin medyanı 141,37 sn, USB matrisinin
medyanı 289,74 sn. Bölünmüş ara takımda Spark süreleri sırasıyla
52,65 ve 60,60 sn. Spark yerleşimi takım yükü altındaki iki USB
canlılık hatasıyla ve ölçülen sürelerle destekleniyor. Ham kayıtlar
`build/codex40-ara9/usb-tekrar/` altında.

## 10. Teslim

- `ad34947c` ile iki ardışık ölçümlü yerel takım 21 dk 53 sn ve
  21 dk 50 sn'de geçti. İki ardışık bölünmüş takım 16 dk 24 sn ve
  15 dk 33 sn'de geçti. Dört koşum da 263 tarif, 18 şemsiye ve 1
  önbellek kaydıyla 282 kapı kapsadı. Bölünmüş sonuçlar iki gerçek
  konaktan alındı. Geçici çalışma dizinleri temizlendi.
- 49 koşucu testi, 196 kâhin kaydının kapsam denetimi, 173 kapılık
  QEMU bellek tablosu ve `make -f tests/drivers/Makefile.drivers
  test-drivers lint` geçti. Ek havuzun üç mutasyonu ilgili
  testlerde yakalandı.
- `belgeler/Test_Kosucu.md` hızlı hedefi, sağlık denetimini, ölçümlü
  yerleşimi, SSH kurtarmasını ve raporu açıklıyor. Süre hedefleri,
  kritik kapılar ve mutasyon envanteri `codex40_bulgular.md` içinde.
  Kabul kayıtları `build/codex40-teslim/` altında.

## Ek havuz

- Başlangıçta iki makinenin araç sürümleri, KVM erişimi, boş bellek
  ve boş disk alanı kayda giriyor. İki konakta LLVM 18.1.3 ve
  QEMU 8.2.2 ölçüldü. KVM denetimi ve karşı konak LLVM ana sürümü
  denetimi ayrı ayrı kaldırıldığında ilgili test kırmızıya düştü.
- Başarılı kapılar aynı konaktaki geçmiş medyanı 1,5 kattan fazla
  aşınca uyarı alıyor. İlk yerel teslimde `calistir_arm_smp_asiri`
  1,54×, ilk bölünmüş teslimde WSL2 `calistir_x86_dsdt` 1,57×
  olarak raporlandı.
- Spark başka bir KEMGU ağacında etkin bir GNU make tam takımı
  görünce başlayan yerel takımın iş sayısını yarıya indiriyor.
  Ayrı ağaçtaki gerçek alt make doğrulaması 10 iş yerine 5 iş
  kullandı ve komut satırından aktarılan değişkeni korudu.
  Azaltmayı kaldıran mutasyon iş sınırı testini kırdı.
