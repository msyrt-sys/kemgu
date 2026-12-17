# Codex Dalga 53 ilerleme kaydı

## 1. ARM64 SMP bilet devri

Spark'ta aynı iki CPU'ya sekiz KVM vCPU sabitlendi. Dokuz bağımsız
ARM kapısı eşzamanlı çalışırken başlangıçtaki C imajı 30/30 geçti.
CPU 12 ve 13 üzerindeki iki sürekli TCG yük konuğuyla üç çift turda
C imajı iki kez süre sınırına ulaştı. Self-host imajı üç turu da
tamamladı. İlk C düşüşünde sayaç 13.668'e kadar ilerledi ve yerel
yazım toplamı da 13.668 oldu.

Kilit devri yakınsa yalnız sıradaki vCPU en çok 16 edinme okuması
yapıyor. Sonraki biletler ve uzayan devirler mevcut WFE yolunu
kullanıyor. Deneyde BSP işçi tamamlanmasını beklerken periyodik
zamanlayıcıyla uyanıyor. Böylece diğer vCPU'ların her bilet devrinde
gönderdiği olay BSP'yi yeniden zamanlanabilir yapmıyor.

Spark'taki KVM matrisi, sayaç eşitliğini ve hem yükteki bilet izini
hem de ters CPU sırasıyla kuyruğa giren FIFO evresini denetledi.
Son kaynakla aynı eşzamanlı yükte C ve self-host ayrı ayrı 30/30
geçti. `calistir_arm_smp_asiri`, `calistir_arm_smp_kilit` ve
`calistir_arm_smp_saglamlik` geçti. WFI değişikliğinden önceki
16 okuma adayı iki sürekli yük konuğuyla üç çift turu tamamladı.
Bu üç turda en yavaş konuk 11,995 sn sürdü.
Bilet izine bir ekleyen mutasyon iki derleyicinin de imajında
`Bilet sırası bozuldu` ile reddedildi. Ham kayıtlar
`build/dalga53/01/` ve `build/dalga48/yuk/arm-bkkbyl98/` altında.

## 2. x86 SMP yük ölçümlerinde doğruluk ve ilerleme

Dalga 49'un üçer x86 kaydı süre sınırıyla bitti. Kilit kayıtlarında
sunulan bilet son sayaçtan üç ilerideydi. Bellek kayıtları son
işaretin gelmediğini gösteriyordu. Bu yüzden yeni kâhin, aşırı
abonelikte süre dolarsa QMP ile makineyi durdurup bilet denklemini,
işçilerin durumunu, çerçeve izinin tamamlanmış ön ekini ve yakın
zamandaki ilerlemeyi denetliyor. Bu örnekler tarama raporunda
`sure-siniri` olarak görünüyor.

Normal takımda x86 kilit, çerçeve ve tek vCPU kaynak kapıları iki
derleyicide geçti. Dört işçinin her biri 10.000 çerçeve verdi ve
iade etti. Sekiz vCPU matrisinde iki imaj da 8.000.000 edinim ve
8.000.003 sunulan bilet gösterdi. İki CPU tam yükte, 15 saniyelik
tanı koşusunda kilit kâhini her iki imajda geçerli bir ön ek
doğruladı. Normal tarifte 480 ve 150 saniyelik sınırlar kullanılıyor.
Bellek kâhini 150 saniyelik sınırda C için 55.910, self-host için
56.700 ver/iade kaydının tamamını okudu. İki izde de eşzamanlı
sahiplik zirvesi dört, doğrulanan olaylarda çift sahip ve yanlış
iade sıfırdı.

Kısmi bilet denkleminde kayıp ve çerçeve izinde çift sahip olumsuz
örnekleri reddedildi. Bu denetimleri kaldıran iki Python mutasyonu
iki ayrı test hatası verdi. Ham kayıtlar `build/dalga53/02/` altında.

## 3. 128 MiB ARM64 EFI açılışı

EDK2, ham imajın `0x40080000` tabanından geçen aralığın bazı
sayfalarını Runtime Services için ayırıyor. Ara denemede
`0x40500000` da EFI yükleyicisinin `0x4073d000–0x40744000`
aralığını kapsadı. EFI ELF'i `0x40800000` tabanına bağlanır.
KMMU, W^X sayfalarını çekirdeğin gerçek 2 MiB bloğundan kurar.
Eski KMMU ile yeni ELF, EFI devrinden sonra kabuk istemine
ulaşamadı. Ham `-kernel` imajı ARM QEMU kapısında geçti.

`boot/efi/arm_yerlesim.ld`, ESP'ye konacak ELF için ayrı
bağlayıcı betiğidir. Betik, kod ve salt okunur verilerin çekirdek
bloğunun W^X sınırları içinde kalmasını bağlama sırasında denetler.
Eski ELF düzenini kullanan olumsuz koşum aynı firmware haritasındaki
Runtime Services çakışmasını yeniden ölçer.
128 MiB'da iki derleyici sağlam B'yi kalıcılaştırdı ve bozuk B'yi
iki denemeden sonra A'ya döndürdü. Eski yerleşim 256 MiB'da açıldı,
128 MiB'da iki derleyicide de `EFI HATA ARM AllocateAddress` verdi
ve sağlam B yuvasının ESP baytlarını korudu. Ham kayıtlar
`build/dalga53/03/efi-mmu.log` altında.

## 4. x86_64 konukta LLVM IR

Mevcut birleşik sürücünün `llvm_ana` girişi kullanıcı ELF'ine
bağlandı. Üç kaynakta C ve self-host konuk ELF'leri
`build/codegen --llvm --mimari x86_64-none` ile bayt bayt eşleşti.
İki ELF de sözdizimi ve tip hatalarında konak tanısını verdi ve
eksik kaynakta IR üretmeden çıkış 1 ile sonlandı. Geçici
`kesirli32` sabit dönüşüm sınırı ve yerleşikler
[fizibilite kaydında](dalga53_oz_barindirma.md) yer alır.
IR sonuna bir satır sonu ekleyen mutasyon iki ELF'te de bayt
karşılaştırmasında reddedildi. Ham kayıtlar `build/dalga53/04/` altında.

## 5. Binary64 ondalık dönüşümü

Konuk çalışma zamanı ondalık sözcüğü tamsayılarla binary64'e
yuvarlıyor. Sonucu konak çalışma zamanının 15, 16 ve 17 hanelik
`%g` adımlarıyla biçimliyor. Python, 10.000 rastgele binary64
örüntüsü dahil 10.205 girdiyi denetledi. Her girdide `float()` ile
bit örüntüsü, gidiş dönüş ve metnin bütün baytları eşleşti.
Korpus işaretli sıfırı, en büyük sonlu değeri, alt normalleri,
çok uzun mantisleri, taşmayı ve iki değerin tam ortasını kapsadı.
Tam ortada tek değerin yukarı yuvarlanmasını kaldıran mutasyon
kâhinde reddedildi. Ham kayıtlar `build/dalga53/05/` altında.
İki x86_64 konuk ELF'i geniş mantisli sayının ve uç değerlerin
AST çıktısını konakla aynı verdi. Sözcük, ayrıştırma, tip denetimi,
eksik dosya ve kaynak örnekleri regresyonları da geçti.

## Ara tam takım 5

Spark'ta `e3fea4d7` üzerinde
`make -k -j10 --output-sync=target test_tumu_olcum` 22 dk 45 sn
sürdü ve çıkış 2 verdi. 265 kapıdan `calistir_bm_x86_guc`
kırmızıydı. Self-host konuğu FADT yeniden başlatma satırını
yazdıktan sonra kâhin son Enter'ın PS/2 halkasını QMP üzerinden
okumaya çalıştı. QMP okuması zaman aşımına ulaştı. ARM SMP aşırı
abonelik kapısı normal takımda geçti. Ham kayıtlar
`build/dalga53/tam-5/` altında.

Güç kapısı tek başına özgün haliyle üç kez geçti. Son Enter
artık QMP'ye gönderildikten sonra kâhin QEMU'nun çıkışını bekliyor.
Çıkış kodu, seri kayıt, tek açılış ve disk özeti denetimleri duruyor.
Düzeltilen kapıda iki derleyicinin sekiz senaryosu geçti. Son Enter'ı
boşlukla değiştiren mutasyon QEMU çıkışı gelmediği için reddedildi.

Spark'ta `9a0190ba` üzerinde aynı tam takımın tekrarı 21 dk 15 sn
sürdü ve çıkış 0 verdi. 264 kapı geçti. Güç ve ARM SMP aşırı
abonelik kapıları yeşildi. Geçici dizin sayısı önce ve sonra
sıfırdı. Ham kayıtlar `build/dalga53/tam-5-tekrar/` altında.

## 6. Düzenle'de LLVM IR penceresi

Shift+F7 kayıtlı `.kem` dosyasına `kemgu.elf --llvm` uyguluyor.
En çok 64 KiB IR, istendiğinde kapatılabilen salt okunur bir
pencerede açılıyor. Kayıtsız kaynakta düzenleyici tanı gösteriyor.
F7 tanıları ve tanıdan imlece geçiş ayrı olarak sınandı.

QMP kâhini, konak IR'dan aldığı hedef üçlüsü satırını font
kurallarından çizip iki konukta karşılaştırdı. Kısayolun Shift
koşulunu değiştiren mutasyon iki derleyicide de IR penceresi
denetiminde kırmızı oldu. [Örnek ekran](dalga53_ekranlar/06_llvm.png).

## 7. LLVM performansı

İki kaynak ve iki ELF için üçer tur ölçüldü. IR her turda
konakla bayt bayt eşleşti. 53 B kaynak iki ELF'te 791.552 B,
4.703 B kaynak 1.316.288 B konuk heap üst noktası verdi.
Sıfır heap bildiren mutasyon iki konukta da reddedildi.
[Konuk ve konak ölçümleri](dalga53_oz_barindirma.md#7-konuk-ve-konak-performansı).

## 8. x86 ilk açılış sihirbazı

Kurulu diskin otomatik masaüstü, kullanıcı veritabanı boşsa veya yönetici
oturumunda `AYAR.TXT` boşsa sihirbazı açıyor. Dil, klavye, UTC farkı,
ilk hesap, parola, ağ ve güncelleme kaynağı son onaydan önce düzenlenir.
Parola ekranda maskelenir. Hesap, mevcut kullanıcı veritabanına tuzlu
özetle eklenir. Klavye ve saat veri bölümüne, ağ ve kaynak ESP'ye yazılır.

QMP kâhini iki derleyicide sekiz adımın hücrelerini, F2 ile dönüşü,
geçersiz seçimi, kısa parolayı ve iptali doğruladı. İptalden sonra
ESP ayarı aynı kaldı, sistem ayarı ve hesap oluşmadı. Başarı koşusunda
statik ağ ve kaynak baytları, UTC farkı, klavye ve parola özeti konakta
FAT imajından okundu. Yeniden açılışta yeni hesapla giriş geçti.
F2 kodunu değiştiren mutasyon her iki ELF'te beklenen önceki adımın
piksellerinde reddedildi. Kılavuz ve kılavuz indeksi güncellendi.
Derleme ölçümünde self-host kabuk zirvesi 279.476 KiB, tavan 280.000 KiB.
Kayıtlar `build/dalga53/08/` altında.

## 9. GOP çözünürlük önizlemesi

Ayarlar, firmware'in bildirdiği ve masaüstünün desteklediği beş kipi
listeliyor. Sol ve sağ ok aday seçiyor. Enter ile gösterilen önizleme,
ikinci Enter ile `sistem.cfg` dosyasına yazılıyor. Esc veya 15 saniyenin
sonu eski ekranı geri getiriyor. Canlı kip değişimini desteklemeyen
aygıtta aday ve uygulanacağı açılış ekranda belirtiliyor.

İki derleyicide `dalga43-gop` geçti. QMP `-device VGA` ile 1280×800,
1920×1080 ve 1024×768 yüzeylerini, geri sayımı, Esc ve süre dolumu
sonrasında eski boyutu ve yeniden açılışta onaylanan kipi ölçtü.
Disk kâhini önizlemenin ve geri almanın ilk `sistem.cfg` baytlarını
koruduğunu doğruladı. `-device virtio-vga` onaydan sonra 1280×800'de
kaldı ve 1920×1080 seçimini diske yazdı. Beş saniyelik sayaç mutasyonu
iki derleyicide süre aralığı denetiminde kırmızı verdi.
Self-host kabuk derlemesi 279.204 KiB tepe RSS ile geçti.
Kayıtlar `build/dalga53/09/` altında.

## 10. M900 ilk açılış ve çözünürlük kılavuzu

Kılavuzda deneme USB'sinden kurulu UEFI hedefinin açılışına geçiş,
sekiz sihirbaz adımı, çözünürlük önizlemesi ve 15 saniyelik geri alma
anlatılıyor. İki ekran örneği doğrudan QMP yakalamalarından geliyor.
Görsel bağlantı ve PNG bütünlüğü denetimi, adı bozulan görseli reddetti.

M900'e benzeyen ağsız Q35/AHCI, SATA imajı ve USB klavye profili iki
derleyicide 1024×768 açıldı. Boş ağ ve kaynak alanları DHCP ve boş
kaynak olarak kaydedildi. İptalde yalnız mevcut ayarlar korundu ve
soğuk açılışta yeni hesapla giriş yapıldı. İki F2 mutasyonu önceki
adımın piksel denetiminde reddedildi. Kayıtlar `build/dalga53/10/` altında.

Kurulu imaj kullanan mevcut güç ve güncelleme kâhinleri sihirbazı
kapatıp kendi doğrulamalarına devam ediyor. Güç onayında tuş bırakma
olayları işleme alınmıyor. İlk karma koşuda self-host güç bildirimi
aralıklı düştü ve üç tekil koşunun ikisi geçti. Değişiklikle güç tercihi,
S3, grafik güncellemesi ve HTTPS bildirim kapıları iki derleyicide geçti.

## Ara tam takım 10

Spark yerel, `5fa0d54a`, 17 Aralık 2026 15:38:19–15:59:56 TSİ.
`make -k -j10 --output-sync=target test_tumu_olcum` çıkış 0.
Zaman raporu 264 kapı ve 21 dk 36 sn duvar süresi kaydetti.
Takım başında ve sonunda etkin geçici dizin sayısı sıfırdı.
Ham raporlar `build/dalga53/tam-10/` altında.

## 11. ARM64 paritesi

Model B KVM konuğundaki `--llvm` C ELF'i 620.040 B, self-host ELF'i
645.760 B. Her biri üç kaynağın LLVM IR'ını konak ARM hedefiyle
birebir üretti. Eksik MiniFS dosyası ve geçersiz kip tanı ve uygun
çıkış koduyla döndü. x86 hedef üçlüsü mutasyonu iki ELF'te ilk bayt
karşılaştırmasında reddedildi. Model B yükleyicisi yürütülebilir
segmentin tüm önbellek satırlarını temizliyor. Önceki ARM `--token`
ve x86 `--llvm` kâhinleri de iki derleyicide geçti.

128 MiB ARM64 EFI imajında RAMFB ve VirtIO klavye sihirbazı iki
çekirdekte sekiz adımı çizdi. QMP iptal ve parola maskesini ölçtü.
FAT kâhini ESP'nin önceki anahtarını, yeni ayarları ve ilk hesabın
tuzlu parola özetini okudu. Soğuk açılışta PL011 girişi geçti.
F2 mutasyonu iki çekirdekte önceki adımın piksel denetiminde reddedildi.
İlk karma self-host koşusunda QMP klavye kuyruğu bir parola vuruşunu
kaçırdı. Kâhin artık her karakterin ekranda tüketilmesini bekliyor.
Bu düzenle self-host üç tekil tekrarın üçünü tamamladı. `dalga53-arm`
ve x86 `dalga53-ilk-acilis` yeşil. Ham kayıtlar `build/dalga53/11/` altında.

## 12. Kullanıcı kılavuzu ve masaüstü yardımı

Kılavuz LLVM IR'ı kabuktan `.ll` dosyasına yazmayı, Düzenle'de
Shift+F7 ile incelemeyi, ilk açılış adımlarını ve çözünürlük onayını
anlatıyor. Yerleşik yardımda sihirbaz ve ekran tuşları da bulunuyor.
İki derleyicide yönlendirilen `.ll` dosyası FAT üzerinden okunup
konak IR'ıyla birebir karşılaştırıldı. İki QMP yardım kâhini yeni
satırları doğruladı. Belge kapısı ve lint geçti.

İlk yardım koşusu eski ELF'i önbellekten aldı. Önbellek anahtarı
artık assembler'ın ELF'e eklediği `boot/masa_yardim.dat` içeriğini
kapsıyor. F2 metni mutasyonu yardım üretim denetiminde reddedildi ve
ELF önbellek anahtarını değiştirdi. Kayıtlar `build/dalga53/12/` altında.

## 13. Kullanıcı varken açılış maliyeti

Spark'taki x86 TCG konuğunda yönetici hesabı olan EFI imajı beş
çift soğuk açılışta ölçüldü. Eşler sırayla ters çevrildi. Konuk
TSC'si masaüstündeki denetimi, çekirdek sayacı ilk kabuğa kadar
geçen süreyi ölçtü. Konak giriş ekranı zamanı da CSV'ye yazıldı.

| Masaüstü ELF'i | İlk medyan | Son medyan | Çekirdek açılışına oran |
| --- | ---: | ---: | ---: |
| C | 27,384 ms (%9,5748) | 0,443 ms | %0,1627 |
| Self-host | 29,441 ms (%10,0290) | 0,411 ms | %0,1479 |

Doğrulanmış oturumda hesap veritabanını yeniden açmak gerekmiyor.
Çekirdek açılışta okuduğu ESP durumunu aktarıyor ve ayar yazılınca
durumu güncelliyor. Boş hesap dosyası ilk kullanıcı adımlarını,
hesaplı ve boş ESP ayarı yalnız ayar adımlarını açtı. İkisi de
iki derleyicide doğrulandı.

Eşzamanlı C ölçümünde bir örnek %2,6438'e çıktı. C tekil beşli
tekrarda bütün örnekler %1'in altında kaldı ve medyan %0,1593 oldu.
25 ms gecikme mutasyonu C'de %10,9035, self-host'ta %9,8807 ile
reddedildi. Derleme tepe RSS'i 279.200 KiB. CSV ve ham kayıtlar
`build/dalga53/13/` altında.

## 14. Dalga 52 bulgularının yeniden ölçümü

10.205 örneğin binary64 değerleri ve `%g` metni yeniden geçti.
`dalga51-arm` iki derleyicide 128 MiB EFI ile sağlıklı B'nin
kalıcılaştığını ve bozuk B'nin iki deneme sonra A'ya döndüğünü
doğruladı. Açık kalan C1 MWAIT koşulu, sağlam FADT/SSDT ve QEMU
`max,monitor=on` ile iki derleyicide yine HLT yoluna girdi.

`kesirli32` için konak IR üretirken iki konuk ELF'i aynı tanıyı ve
çıkış 1'i verdi. Çıkış kodunu değiştiren iki mutasyon reddedildi.
`codex53_bulgular.md` yeniden üretimleri ve açık koşulları içeriyor.
Kayıtlar `build/dalga53/14/` altında.

## 15. SMP yük taraması

Spark'ta `yuk-taramasi`, 12 ve 13 numaralı CPU'lara sabitlenmiş iki
sürekli yük konuğuyla altı SMP kapısını birer kez çalıştırdı. Her kapı
boyunca ölçülen CPU doluluğu %100'dü. Tarihsel sayılar salt okunur
`/home/msyrt/ky49_tarama.log` kaydındaki üç turdan alındı.

| Kapı | Dalga 49 hata/tur | Dalga 53 hata/tur | QEMU | İlerleme |
| --- | ---: | ---: | ---: | --- |
| ARM SMP aşırı abonelik | 3/3 | 0/1 | 20 | 18 tamam, 2 süre sınırı |
| ARM SMP kilit | 1/3 | 0/1 | 6 | 4 tamam, 2 süre sınırı |
| ARM SMP sağlamlık | — | 0/1 | 12 | — |
| x86 SMP bellek | 3/3 | 0/1 | 4 | İki stres koşusu süre sınırında |
| x86 SMP kilit | 3/3 | 0/1 | 4 | 2 tamam, 2 süre sınırı |
| x86 SMP sağlamlık | 0/3 | 0/1 | 2 | — |

ARM aşırı aboneliğinde iki kısmi koşunun sayaçları 12.424 ve
15.808 oldu. İkisinde de yerel yazım toplamı sayaçla eşleşti ve
kayıp sıfırdı. x86 bellek stresinde C'de 53.674, self-host'ta
56.452 çerçeve olayı doğrulandı. Tek vCPU süreç sınaması iki
derleyicide 50 tekrar boyunca çerçeve veya heap kaybı göstermedi.
x86 kilitte dört vCPU ile iki derleyici dört milyon işlemi tamamladı.
Sekiz vCPU ile C'de 6.249.365, self-host'ta 4.849.095 işlem
süre sınırına kadar tutarlı kaldı. Normal takım sınırları korunuyor.

Gerçek ARM kaydından ilerleme satırlarını silen mutasyon ve aynı
kayıtla verilen başarısız make çıkışı ayrı ayrı reddedildi. Taramanın
önündeki yedi altyapı testi de geçti. Ham raporlar
`build/dalga49/yuk/tara-e_an7bgd/` ve `build/dalga53/15/` altında.

## Ara tam takım 15

Spark'taki ilk `make -k -j10 --output-sync=target test_tumu_olcum`
koşusu `55b07224` üzerinde 21 dk 20 sn sürdü. Zaman raporundaki 264
kapıdan `calistir_kapi_yuzey` ve `calistir_baremetal_diff` kırmızıydı.
Çıkış 2. ARM aşırı abonelik kapısı geçti. Ham kayıtlar
`build/dalga53/tam-15/` altında.

ARM LLVM kâhini tam takımın mevcut ARM kullanıcı ELF kapısına
bağlandı. Konuk aracının ortak metin kodu, onu kullanan kullanıcı
ELF kaynaklarının yanına taşındı. Kök Makefile değişmedi.
Kapsam denetimi 1.966 dosyanın hepsini kapsadı, bare-metal paritesi
42/42 geçti. ARM LLVM yeni bağlantıdan, x86 LLVM kendi hedefinden
iki derleyicide geçti. Lint yeşil.

İlk tekrar `8c292caf` üzerinde 10 dk 01 sn sürdü ve çıkış 2
verdi. Kapsam, bare-metal paritesi ve ARM LLVM geçti. Tam takımın
x86 süreç tarifleri `test/kullanici/*.kem` girdilerinin her birini
ayrı ELF olarak derliyordu. Ortak parça bu tariflerde kendi başına
derlenince `kem_arac_yaz_hata` çözülemedi. Ölçümde 70 kapı hatalı,
ikisi eksik kaydedildi. `build/dalga53/tam-15-tekrar/` ham kaydıdır.
Parça `test/kullanici/parcalar/` altına alındı. İki mimaride de
KEMGU aracının derlemesine açıkça katılıyor ve kapsam haritasında
izleniyor.
Kırmızı veren düzenleyici kapısının ilk beş koşusu C ve self-host
ile yeniden çalıştırıldı ve her ikisi geçti. Kapsam haritası ve lint
de geçti.

Spark'ta `69bcaf2b` üzerinde aynı komutun son tekrarı
17 Aralık 2026 17:51:12–18:12:23 TSİ aralığında çıkış 0 verdi.
Zaman raporunda 264 kapı ve 21 dk 10 sn duvar süresi var.
ARM SMP aşırı abonelik, bare-metal paritesi, kaynak kapsamı ve
iki ARM LLVM kâhini geçti. ARM kullanıcı ELF kapısı yeni iki LLVM
koşusuyla 127,447 sn, önceki medyanı 60,080 sn. Bu süre uyarısı
raporda yer alıyor. Geçici dizin sayısı başta ve sonda sıfırdı.
Ham kayıtlar `build/dalga53/tam-15-yesil/` altında.

## 16. M900 ilk açılış kontrol listesi

M900 kılavuzu, dağıtım USB'si ile kurulu hedefin UEFI girişlerini,
çevrimdışı DHCP ve boş kaynak seçimini, hesabı, GOP onayı ve geri
almasını, yeniden açılışı ve tanı kaydını altı adımda topluyor.
Ayrıntılara ve ekran görüntülerine mevcut bölümlerden ulaşılıyor.

`dalga53-m900`, C ve self-host QEMU imajlarında 1024×768 GOP,
AHCI SATA ve USB klavyeyle iptali, doğrulamayı, FAT kayıtlarını ve
ilk oturumu geçti. Kılavuzun beş bölüm bağlantısı, ekran dosyaları
ve koşum hedefi doğrulandı. Bozuk ekran bölümü bağlantısı ile hatalı
make hedefi mutasyonları reddedildi. Lint yeşil. Ham kayıtlar
`build/dalga53/16/` altında.

## 17. İki ardışık Spark tam takımı

İki koşu da `410ca01f` üzerinde aynı kaynakla ve
`make -k -j10 --output-sync=target test_tumu_olcum` komutuyla
çalıştı. İlk koşu sonlandıktan sonra ikincisi başladı.

| Koşu | Başlangıç – bitiş (17 Aralık 2026, TSİ) | Ölçülen duvar süresi | Kapı | Çıkış |
| --- | --- | --- | ---: | ---: |
| 1 | 18:14:47 – 18:36:09 | 21 dk 21 sn | 264 | 0 |
| 2 | 18:36:09 – 18:57:28 | 21 dk 19 sn | 264 | 0 |

Her koşudan önce ve sonra etkin geçici dizin sayısı sıfırdı.
Başarısız çıkış, değişen kaynak commit'i ve örtüşen çalışma
kayıtları ardışıklık denetiminde ayrı ayrı reddedildi. Kapsam
listesi ve ham raporlar `build/dalga53/17/`, `build/dalga53/tam-17a/`
ve `build/dalga53/tam-17b/` altında.

## Ek 1. Sihirbazda erişilebilirlik

F3 siyah-beyaz yüksek karşıtlığı, F4 16×32 piksel çift boyutlu
PSF gliflerini açıp kapatır. İki seçim bağımsızdır ve sihirbaz
boyunca korunur. Girilmiş metin ve iptal yolu çalışmaya devam eder.
Sihirbazın tuş satırı, gömülü yardım, kullanıcı ve M900 kılavuzları
güncellendi.

C ve self-host ile x86_64 NVMe/PS/2, 1024×768 M900 SATA/USB ve ARM64
640×400 RAMFB/VirtIO sınamaları geçti. QMP kâhinleri normal boyutu,
yüksek karşıtlığı, çift boyutu ve seçimi kapatınca önceki görünümü
bağımsız doğruladı. F4'ü F5'e taşıyan mutasyon dört çalışmada da
büyük yazı piksel kâhininde reddedildi. Gömülü yardım ve lint yeşil.
Ham kayıtlar `build/dalga53/18/` altında.

[Erişilebilir x86 sihirbazı](dalga53_ekranlar/18_ilk_acilis_erisim.png) ·
[Erişilebilir ARM sihirbazı](dalga53_ekranlar/18_arm_ilk_acilis_erisim.png)

## Ek 2. LLVM IR penceresinde özet

Salt okunur IR penceresinin başında satır sayısı ve tanımlanan
LLVM işlevleri listeleniyor. Gövde pencerenin devamında okunabiliyor.
Konsola ve `.ll` dosyasına verilen derleyici çıktısı aynı kaldı.

QMP kâhini konak LLVM çıktısından 182 satırı, üç işlevi ve hedef
üçlüsünü türetti. Türkçe `artır` adı LLVM'de tırnaklı, özette
okunur biçimde gösterildi. C ve self-host çıktılarını ve salt okunur
pencereyi doğruladı. Satır sayısına bir ekleyen mutasyon iki derleyicide
de reddedildi. Konuk LLVM bayt kâhini, gömülü yardım ve lint yeşil.
Ham kayıtlar `build/dalga53/19/` altında.

[LLVM IR özeti](dalga53_ekranlar/19_llvm_ozet.png)

## Ek 3. Çözünürlük değişiminde masaüstü simgeleri

Simgeler mevcut masaüstü ızgarasına sığdırılıyor. İki kayıt aynı
hücreye gelirse, zaten ekrana sığan konum korunuyor ve öteki simge
boş komşuya taşınıyor. Önizlemeyi iptal etmek veya geniş kipe dönmek
kayıtlı yerleşimi geri getiriyor. Kayıt yalnız sürükleme sırasında
güncelleniyor ve mevcut 32 baytlık biçimi koruyor.

C ve self-host VGA konukları iki sağ kenar simgesini 1024×768'de
(952, 24) ve (880, 24) hücrelerine yerleştirdi. 1920×1080'e geri
dönünce iki kayıtlı konum tekrar göründü. FAT kaydı birebir korundu.
Önizleme iptali, açılışta yerleşim, kalıcı GOP kipi ve VirtIO
sınamaları geçti. Çakışmayı zorlayan mutasyon iki derleyicide de
Terminal pikselinde reddedildi. Sürükleme kapısı ve lint yeşil.
Ham kayıtlar `build/dalga53/20/` altında.

[1024×768 simge yerleşimi](dalga53_ekranlar/20_simge_duzeni.png)

## Ek havuz sonrası tam takım

Spark'ta `6d94f969` üzerinde
`make -k -j10 --output-sync=target test_tumu_olcum`, 17 Aralık
2026 19:25:32–19:47:12 TSİ aralığında çıkış 0 verdi. Zaman raporunda
264 kapı ve 21 dk 39 sn duvar süresi var. Self-host kabuk derlemesi
279.316 KiB tepe RSS ile 280.000 KiB tavanının altında kaldı.
Geçici dizin sayısı başta ve sonda sıfırdı. Eski geçici çıktılar
koşu dizinlerinin `temizlenenler/` klasörlerine taşındı.

67 değişiklik yolu kapsam listesine uyuyor. Görev dosyası ilk
commit ile aynı, on PNG doğrulandı ve lint yeşil. Ham kayıtlar
`build/dalga53/tam-son/` ile `build/dalga53/teslim/` altında.
