# Codex Dalga 38 ilerleme kaydı

Taban `d2f265a7`, mevcut dal `codex/dalga38`. Tam takım kayıtları `build/` altında.

## Taban tam takım

`make -k -j10 --output-sync=target test_tumu_olcum` taban commit'inde
rc=0, 23 dk 29 sn, 241 ölçülen kapı. Diskte kalan geçici dizin sıfır.
Kapı süreleri toplamı 206,20 dk. Son sınıf tablosuyla x86 QEMU 184,61 dk,
ARM QEMU 5,04 dk, derleyici 11,87 dk, diğer 4,69 dk. Belge kapısı
179,866 sn (bütçe 142 sn), SMP paralel kapısı 134,738 sn (bütçe 126 sn).
Bütçe değerleri korundu. Günlük `build/dalga38-taban.log`.

## 1 — QEMU envanteri ve ortak başlatıcı

QEMU komutları [envanterde](dalga38_qemu_envanteri.md). Linux make tarifleri,
kabuk ve Python alt süreçlerinde aynı başlatıcıyı kullanıyor. Başlatıcı her
açılışın mimarisini, hızlandırıcısını, makinesini ve CPU modelini kaydediyor.
Spark üzerinde iki gerçek QMP açılışı doğrulandı: ARM `virt,gic-version=3`
ve KVM, x86 `q35` ve TCG. Her iki QMP oturumu `quit` ile rc=0 döndü.

## 2 — Spark regresyonu ve seçim birim testleri

`calistir_qemu_smoke` ve `calistir_ring3_page_test_x86` geçti. Günlükler
ARM KVM ve x86 TCG seçimini doğruladı. Birim testinde iki yerli mimari,
çapraz mimari, KVM erişim reddi ve Linux dışı konak sınandı.
Mutasyonlarda mimari karşılaştırması, aygıt erişimi ve TCG zorlaması ayrı
ayrı kaldırıldı. Her değişiklik beklenen testi rc=1 ile kırdı. Tam takımın
taban karşılaştırması 15. bölümün doğrulamasına bağlı.

## 3 — Zaman eşiği seçimi

Açılış kâhini seçtiği hızlandırıcıyı ve uyguladığı eşiği bildiriyor. x86 KVM
ölçümü bulunmadığından iki kipte 650 ms. Zaman kâhinlerinin envanteri
C38-003'te. `calistir_acilis_karar` ve 4 birim testi geçti. TCG yolunda KVM
eşiğinin uygulanması mutasyonu `test_esik` ile rc=1 verdi.

## 4 — Kapı sınıfları

Makefile tablosu 252 erişilebilir kapıyı kapsıyor: 122 x86 QEMU, 24 ARM
QEMU, 64 derleyici, 42 diğer. Sayıya şemsiyeler, takma adlar ve tarif
içindeki alt-make çağrısı dâhil. `zaman.tsv` sınıf sütunu alıyor.
`calistir_kapi_butcesi` ve `calistir_kapi_secici` geçti. Makefile kopyasına
eklenen sınıfsız kapı adlandırılarak rc=1 ile yakalandı.

## 5 — Kapı paylaşımı ve birleşik rapor

Kapı grafiğinin bölünmüş planı 131 yerel ve 121 koşucu kapısı içeriyor.
Karma mimari temsilci kapısının x86 önkoşulu onunla yerelde kalıyor.
Kümeler ayrık ve birleşimleri özgün 252 kapıya eşit. İki bağımsız alt
süreç karşılıklı başlangıç işaretini bekleyerek eşzamanlılığı kanıtladı.
Koşucu rc=2 ve önkoşul atlaması ayrı ayrı toplamı kırdı. Koşucu çıkış
kodunun yoksayılması mutasyonu testte rc=1 verdi.
Tam günlük taraması satır satır yapılıyor. Taban günlüğündeki küçük RAM
hücrelerinin koşullu atlamaları önkoşul atlaması olarak sayılmadı.

## Ara tam takım 5

İlk yerel koşum `make -k -j10 --output-sync=target test_tumu_olcum` ile
21 dk sürdü ve rc=2 verdi. 240 kapı ölçüldü. Ortak kilit ve kaynak haritası
tanıları C38-004'te, x86 komut dizisi hatası C38-005'te. Başarısız koşum
110 tanı dizini bıraktı. Ölçüm ve günlük `build/dalga38-ara-05.*` altında.
Üç statik kapı, beş hızlandırıcı testi ve gerçek `calistir_bm_x86_guc`
onarımdan sonra geçti. Onarımlı yerel tam takım yeniden başlatıldı.

Onarımlı yerel tam takım aynı komutla rc=0, 19 dk 46 sn, 240 ölçülen
kapı. Bütün tarif çıkışları sıfır. Yalnız soğuk tabanda UART ELF hazırlığı
(C38-006) ayrıca zamanlandı. Disk önce ve sonra sıfır geçici dizin
bildirdi. Belge kapısı 163,971 sn ile 142 sn bütçesini aştı. İlk koşumun
110 tanı dizini `build/dalga38-ara-05-tanilar` altında saklandı.

## 6 — Commit ve kirli çalışma ağacı eşitlemesi

Git bundle, ikili Git farkı ve izlenmeyen dosyalar ayrı ağaca taşınıyor.
Alıcı paket SHA-256'sını, Git HEAD'i ve çalışma ağacı farkını doğruluyor.
Temiz ve kirli aktarım testi silme, ikili dosya, Türkçe dosya adı,
sembolik bağlantı ve Git tarafından yok sayılan dosyayı sınadı.
Paket özeti ve commit denetimleri ayrı ayrı kaldırıldığında test rc=1
verdi. SSH komutları hazırlanmış durumda. Doğrulama yerel Git
ağaçlarında yapıldı.

## 7 — Ağsız sahte koşucu

Sahte taşıma aynı eşitleme, derleme ve sonuç geri alma komutlarını ayrı
süreçlerde ve ayrı Git ağacında çalıştırıyor. Yerel Git + make örneği
yalnız seçilen kapıyı çalıştırdı, kirli farkı okudu ve günlüğü geri getirdi.
Sonuç arşivinin açılması kaldırıldığında kâhin rc=1 verdi.

İlk gerçek bölünmüş koşum 131 yerel ve 121 koşucu kapısının tamamını
raporladı. Küme farkı ve çift atama sıfır. Yerel taraf 24 dk 54 sn, rc=0.
Koşucu tarafı 39 dk 58 sn, rc=2. Dört PS/2 kapısı uzun QMP yolu
(C38-007) yüzünden kırmızıydı. Onarımlı kâhinle aynı uzunluktaki sahte
kökte dört kapı birlikte rc=0 verdi. İlk birleşik sonuç
`build/kosucu/run-yyygo9k1/kapilar.tsv`, hedefli onarım günlüğü
`build/kosucu/dalga38-b07-ps2/kosucu/make.log`.

## 8 — Hata yolları

Sahte koşucuda bozuk arşiv, farklı commit, bağlantı kopması (255), gerçek
alt süreç ölümü (SIGKILL), zaman aşımı (GNU `timeout`) ve seçili make
kapısında rc=99 ayrı ayrı uygulandı. Her vaka kendi tanısı ile kırmızı.
Erişilemeyen SSH ön yoklaması taklit edildi ve yerel geri dönüş açık
bildirildi. Çalışma sırasında kopmada toplam kırmızı, yerel zaman ve
günlük raporda korunuyor. Testler ağ bağlantısı açmadı.

## 9 — İş sayısı ve bellek

146 QEMU kapısının konuk bellek tavanı tabloda. Koşucu CPU bağlılığını,
cgroup CPU kotasını, MemAvailable değerini ve cgroup bellek payını okuyor.
Olası eşzamanlı kapıların en yüksek toplamına iş başına 1 GiB ve konak
için 2 GiB ayrıldı. Spark örneği 20 CPU ve 108.753 MiB kullanılabilir
bellek gösterdi. Sahte taşıma bu konakta 4 iş üst sınırını uyguladı.
Tablo ve üç kaynak testi geçti. Bellek karşılaştırması kaldırılınca
test 3 yerine 8 iş seçimini rc=1 ile yakaladı.

## 10 — Ubuntu kurulum ve doğrulama betikleri

Kuru kurulumun paket, grup ve klon komut listesinin tamamı sınandı. Kuru
doğrulama LLVM ana sürümünü, KVM erişimini ve NVMe örnek kapısını listeliyor.
Üretim komutlarını çalıştırmaya zorlayan mutasyon, sahte apt komutundan
rc=99 alıp kâhini kırdı. İki Bash sözdizimi denetimi ve iki kuru kip testi
geçti. Shellcheck konakta kurulu değildi. Gerçek x86 KVM doğrulaması
koşucu donanımına bağlı.

## Ara tam takım 10

`make -k -j10 --output-sync=target test_tumu_olcum` yerel kipte rc=0,
19 dk 43 sn, 240 kapı. Bütün tarif çıkışları sıfır. Disk denetiminde
önce ve sonra sıfır geçici dizin. Belge kapısı 163,580 sn ile 142 sn
bütçesini aştı. Günlük `build/dalga38-ara-10.log`.

## 11 — Koşucu kılavuzu

WSL2 iç içe sanallaştırma, yansıtılmış ağ, bellek ve CPU payı, güç ayarı,
çıplak Ubuntu, OpenSSH, üç takım kipi ve sorun giderme belgelendi. Bash
örnekleri çalıştırılmadan ayrıştırıldı. Kılavuzun iç içe sanallaştırma
değeri kapatılınca WSL ayar testi rc=1 verdi.

## 12 — Entegrasyon giriş noktası

`otomasyon/test_takimi.sh`, KOSUCU tanımlı olduğunda bölünmüş hedefi,
tanımsız olduğunda ölçümlü yerel hedefi çağırır. Sahte make ile tanımsız,
boş ve sahte adres değerlerinin tam argv listeleri doğrulandı. Ortam
değişkeni koşulu ters çevrilince kapı rc=1 verdi.

## 13 — Ölçüm özeti

Ölçüm raporu yerel/bölünmüş kipi, sınıf toplamlarını, en uzun kapıyı ve
make iş sayısına göre gözlenen verimi yazıyor. Bölünmüş duvar süresini
koordinatörün monoton saati ölçüyor. Beş sütunlu kaydı `tools/kosucu/rapor.py`
okuyor ve tabandaki bütçe raporundan yararlanıyor. Böylece eski bağımsız
bütçe aracı kendi biçimini koruyor. Yapay konak saat farkının duvar
hesabına katılması mutasyonu 8 sn yerine 5.004 sn üretti ve test rc=1 verdi.

## 14 — G50 ve G56 yük ölçümü

USB çıkar-tak kapısı tekil üç turda 70, 68 ve 69 sn. TCP kayıp kapısı
156, 156 ve 150 sn. Altı çıkış kodu sıfır. Paralel tam takım sırasında
USB 37,924 sn, TCP 162,900 sn ve her iki kapı rc=0. Yük altında USB
ve TCP kendi C/self turlarını da paralel çalıştırdı. Kâhin doğruluk
hatalarını yeniden koşmadığını birim testte doğruladı. Bu ayrım
kaldırılınca zaman aşımı dışındaki hatayı yanlış kabul edip rc=1 verdi.

## 15 — Yerel ve bölünmüş kapı eşdeğerliği

Yerel taban ve sıcak ölçüm arasındaki tek ek tarif UART ELF'nin ilk
derlenmesi (C38-006). İki sahte tam koşum aynı temiz `b78f2f24`
commit'inde sırasıyla 18 dk 38 sn ve 18 dk 45 sn, rc=0 verdi. İki
raporun 252 kapı adı, sınıfı, konumu ve durumu eşit. 131 yerel, 121
koşucu. 241 tarif yeşil, 10 şemsiye ve bir önbellek kaydı var.
NVMe kapısını plandan çıkaran mutasyon kapının adıyla rc=1 verdi.

## Ara tam takım 15

`make -k -j10 --output-sync=target test_tumu_olcum` yerel kipte rc=0,
19 dk 41 sn, 240 ölçülen kapı ve sıfır kırmızı tarif. Diskte başlangıçta ve sonda
sıfır geçici dizin. Günlük `build/dalga38-ara-15.log`.

## 16 — Son doğrulama

15. ara koşum ve ikinci son koşum, ardışık iki yerel tam takım olarak
`b78f2f24` kodunda aynı 240 ölçülen kapıyı ve tümü sıfır olan tarif
çıkışlarını verdi. İkinci koşum 19 dk 45 sn sürdü. İki koşumda da
geçici dizin kalmadı. İkinci günlük `build/dalga38-b16-son.log`.
[Mutasyon envanteri](codex38_mutasyon.md) 16 bölümün kanıtını içeriyor.


## Ek havuz 1 — ARM TCG

`KOSUCU_ARM_TCG=1` ile Spark imaj ve UART mock kapıları, ARM iş kuyruğu
önkoşuluyla birlikte taşınabilir. KVM matrisi içeren ARM kapıları yerelde.
Sahte çalışma ağacında gerçek ARM QEMU `aarch64/tcg`, GICv2 ve Cortex-A72
ile rc=0 verdi. Taşımayı kapatan mutasyon hedef dağılımı testini kırdı.

## Ek havuz 2 — Süre geçmişi

Koşucu daha önce başarıyla ölçülen uzun hedefleri önce alıyor. Bozuk ve
kırmızı kayıtlar sıralama girdisi olmuyor. NVMe ve USB süreleri içeren
fikstürde sıralama devre dışı bırakılınca test rc=1 verdi.

## Ek havuz 3 — İkinci koşucu

İki adres aynı Git paketini kullanıyor. Ortak kapı önkoşulları bir grupta
tutuluyor ve gruplar birikimli süreye göre dengeleniyor. İki sahte
koşucu CPU ve bellek payını bölüşüyor. Ortak önkoşulu koparan mutasyonda
kapı kümesi denetimi kırmızı verdi. Üç ek özelliğin ortak tam koşumu rc=0 ve 16 dk 08 sn. 128 yerel, 65 birinci koşucu, 59 ikinci koşucu hedefi. İki kaynak özeti birebir aynı. ARM iş kuyruğu gerçek QEMU TCG ile geçti. Rapor `build/kosucu/run-mcnzw18c/kapilar.tsv`.
