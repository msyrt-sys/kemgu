# Dalga 54 · Spark

## 1. Donanım farkları

[G6 ve M900 tablosundaki](../../belgeler/G6_Mini_Donanim.md) 20
Intel kimliği yerel pci.ids ile eşleşti. Q470 yerine Q170 kimliği
verilince denetim reddetti. Görev dosyasını 7515ab06 ile karşılaştıran
kapsam kapısı ve lint geçti. İki derleyicide köprü 236 test, qtest
altı aygıt ailesi geçti. Başlangıçta calistir_kem_os_x86 davranış
denetiminden sonra UART komutlarının işlev içindeki konumunda kaldı.
Bölüm 5'te seri yoluyla birlikte yeniden sınanacak.

## 2. Deneysel Comet Lake Ethernet

Beş LM kimliği iki hazırlık yoluna ayrıldı. ME izni, K1 koruması,
ULP, PHY süreleri ve NVM otomatik yükleme maskesi ayrı denetlendi.
`dalga46-i219` C ve self-host ile geçti. 0d53 yerine bilinmeyen
0d54'ü seçmek çıkış 10, ME yönetiminde PHY sıfırlamak çıkış 26
verdi. Sürücü paritesi 18/18 (bir muaf ve bir atlama), host mock
4/4, lint yeşil. QEMU I219 sunmuyor. Fiziksel doğrulama yapılmadı.

## 3. SMBIOS ve ilk açılış raporu

`dalga54-model` tek PCI taramasından aygıt varlığını toplar.
Takılı fakat sürücüsüz aygıtların listesi ayrı kalır. İşaretli ESP ve
ev kopyası, HP, LENOVO ve aynı ürün adını taşıyan QEMU üreticisi için
karşılaştırıldı. G6'da HDA, I219-LM ve NVMe, M900'de HDA ve I219-LM
eksik. Bilinmeyen üreticiye profil atanmadı. Eksik NVMe yerine
xHCI bitine bakma mutasyonu çıkış 10 ile reddedildi. Derleme ölçümü
279.440 KiB self-host tepe RSS verdi.

## 4. G6 benzetimi

`make -f tests/drivers/Makefile.drivers dalga54-g6` iki derleyiciyle
q35, xHCI, iki NVMe, e1000e, HDA ve HP SMBIOS ile geçti. QMP ile
üretilen terminal glifleri [masaüstünde](dalga54_ekranlar/04_g6.png)
eşleşti. 127.0.0.1 HTTP sunucusundan 2.313 bayt FAT üzerinde birebir
okundu. WAV tepe frekansı 1.001,95 Hz, genlik 7.000. NVMe imaj
özetleri değişmedi. İkinci denetleyici çıkarılınca iki tur da PCI
sınıfı sayısında reddedildi. İki model kapısı toplam altı açılışta geçti.

## 5. PCI seri konsol

BAR0 için G/Ç ve eşlenmiş MMIO bayt erişimi, 16550 karalama sınaması
ve sınırlı verici beklemesi kullanılıyor. `dalga54-sol` iki derleyicide
COM1 ile birlikte, yalnız PCI ve uyumsuz arayüz olmak üzere 6/6 geçti.
QEMU pci-serial G/Ç sunuyor. MMIO adres seçimi birim testinde,
fiziksel MMIO UART ve Intel SOL doğrulanmadı. Yedi baytlık BAR kabulü
çıkış 13 verdi. COM1 yazımı doğrudan bayt yolunda çağrılınca
`calistir_kem_os_x86` da geçti. Tip kontrolü 415 geçti, 25 muaf,
bare-metal paritesi 42/42, lint ve derleme ölçümü geçti (279.696 KiB).

## Ara tam takım 5

Spark, 050b5c92, 17 Aralık 20.46–21.09 TSİ.
`make -k -j10 --output-sync=target test_tumu_olcum` çıkış 0.
265 kapı, 22 dk 57 sn, self-host kabuk 279.744 KiB. Geçici
dizin 0 → 0. 18 ATLANDI izi artımlı derleme sayaçları (12), düşük
RAM (5) ve Lean açıklaması (1). Ham kayıt `build/d54/ara5`.

## 6. G6 ilk açılış

[USB, MEBx, SOL, güncelleme ve geri dönüş](../../belgeler/G6_Mini_Ilk_Acilis.md)
için yerel belge bağlantıları ve gerekli adımlar denetlendi. Otomatiğe
dönüş yerine sabit A seçimi reddedildi. Lint geçti. Fiziksel BIOS,
ağ ve AMT oturumu kullanılmadı.

## 7. Kalıcı seri konsol

[Menüde 5](dalga54_ekranlar/07_menu.png) ile otomatik, COM1, PCI seri
ve kapalı arasında geçiş yapılır. EFI/KEMGU/SERI.CFG tek baytlık
seçimi tutar. AYAR.TXT korunur. Menü ve firmware çıkışı bu çekirdek
tercihinden bağımsızdır. `dalga54-menu` 8/8, `dalga46-acilis-menu`
8/8, lint ve derleme ölçümü geçti. QMP piksel karşılaştırması, kapalı
kipte RAM günlüğü ve yeniden açılışlar doğrulandı. Hep sıfır yazma
mutasyonu iki derleyicide de ESP içeriğinde reddedildi.

## 8. Konukta yerel ELF

[Ölçüm ve öneri](dalga54_oz_barindirma.md). `dalga54-elf` ile
konuk içinde üç .kem → LLVM → x86_64 ELF → süreç zinciri, C ve
self-host imajlarında 42, 12, 45 verdi. Her turda üç olumsuz IR
reddedildi. Çıkarma yerine toplama mutasyonu 42 yerine 44 ile
iki turda da reddedildi. Sınır doğrusal, tek yardımcı işlevli tam32.

## 9. Dalga 53 karşılaştırması

İki derleyici, iki kaynak ve üç tekrarda 12/12 konuk IR metni
konakla eşleşti. [Süre ve bellek tablosu](dalga54_oz_barindirma.md#konukta-derleme-süresi-ve-bellek).
Ölçüm kaydında 6.456 yerine 6.455 bayt verilince tablo üretimi reddetti.

## 10. ARM64 seri paritesi

`dalga54-arm` iki derleyici ve iki arayüz ile 4/4 geçti. QEMU virt
`highmem-ecam=off` ve GICv3/KVM altında aygıt ağacındaki alçak
ECAM ve G/Ç aralığı doğrulanır. Tek QEMU PCI 16550 varsa ve başka
etkin port aygıtı yoksa PL011 ve PCI aynı çıktıyı verdi. İki giriş
de kabukta sınandı. Sınıf mutasyonunda QMP iki kez atanmamış BAR
gördü. İlk KVM denemesinin adres geri yazmalı okuması yerine GIC'in
mevcut MMIO okuması kullanıldı. Bare-metal parite 42/42, tip kapısı
415 ve 25 muaf, QEMU çekirdek ARM 2/2 x86 1/1, lint geçti.

## Ara tam takım 10

Spark 492a5baa, `make -k -j10 --output-sync=target test_tumu_olcum`,
21 dk 43 sn, 264 kapı, çıkış 2. Yalnız `calistir_kapi_yuzey`
kırmızı. Yeni IR çeviricisini özel kapısı okuyordu. Tam takımın
boru kâhini şimdi yönlendirilmiş IR'dan ELF üretimini de çalıştırıyor.
Kapsam haritası 1.967 kaynakla, seçici ve çağrı sayıları geçti.
`calistir_bm_x86_boru` her derleyicide altı mevcut senaryo ve yeni
üç program ile üç ret şekli geçti. İlk kayıt `build/d54/ara10`.

Tekrar, 019acddd, Spark 21.49–22.10 TSİ. Aynı komut çıkış 0,
264 kapı, 21 dk 24 sn. Self-host kabuk 279.872 KiB. 18 ATLANDI
izi ilk ara koşumla aynı kategorilerde. Ham kayıt `build/d54/ara10b`.

## 11. Kılavuz

[Gerçek donanım kılavuzu](../../belgeler/KEMGU_OS_Gercek_Donanim_Kilavuzu.md#mini-masaüstünde-ilk-deneme)
iki modele göre USB, SOL ve rapor yorumunu birleştirir. Bağlantılar,
başlıklar ve lint geçti. Var olmayan SOL başlığı mutasyonu reddedildi.

## 12. Model tanıma maliyeti

`dalga54-olcum` q35 TCG icount 3, G6, taze ESP, sırası dönüşümlü
beşer çift. Her çiftte iki raporun SMBIOS alanları ve yalnız yeni
imajda model ile eksik aygıt satırları okundu. İlk sayaçsız seride
çekirdek girişinden ilk isteme kadar eşlenmiş medyan fark C −%1,28,
self-host −%0,34 (`build/d54/12.log`).

Ölçüm imajında PCI varlık bitlerini, mevcut SMBIOS dizgilerinin
okunmasını ve profil satırlarını çevreleyen TSC sayaçlarının toplamı,
aynı açılışın süresine bölündü. C medyan %0,00799, en yüksek
%0,00828. Self-host medyan %0,00803, en yüksek %0,00818. On ölçüm
de %1 altında. Sıfır sayaç ve tek ölçümü %1,01 yapma mutasyonları
reddedildi. Lint geçti. Sayaçlı seride toplam süre farkı C +%2,39,
self-host −%3,16 (`build/d54/12c.log`). Disk beklemelerini içeren
toplam süre oynak, %1 sınırı doğrudan tanı çalışması için doğrulandı.

## 13. Dalga 53 bulguları

[C53-001 kapandı, C53-002 açık](codex54_bulgular.md).
`dalga53-llvm`, `dalga53-arm`, `dalga53-ondalik`, `dalga51-acpi`,
111 konu dizini ve lint geçti. 10.205 ondalık örneği, 4.096 mantis
ve 14 metin denendi. Mantisi bir artıran mutasyonu iki x86 konuğu da
IR karşılaştırmasında reddetti. Ortak metin biçimleyicisiyle son
LLVM tekrarında iki mimari ve iki derleyici geçti.

## 14. x86 SMP ve ağ yük taraması

Spark 22.23–22.52 TSİ. Dalga 53 gibi seçili kapı başına bir tur.
`make -f tests/drivers/Makefile.drivers yuk-taramasi` ile
`YUK_TARAMA_SECENEKLERI` içinde `--tur 1 --cpu A B` ve her kapı için
`--kapi` kullanıldı. Her çiftte iki yük konuğu, CPU doluluğu
%95,5–100. Alt tarifler üst kapı içinde sayıldı. ARM ile ortak
`ag_iki` taramanın dışında kaldı. Ham plan `build/d54/yuk/plan`,
CSV dizinleri `build/dalga49/yuk/tara-*` altında.

| CPU | x86 kapıları | Hata/tur | QEMU | Kayıt son eki |
| --- | --- | --- | --- | --- |
| 5, 6 | smp_surec | 0/1 | 32 | wz4ewcva |
| 7, 8 | SMP ap, bellek, ipi, keşif, kilit, paralel, sağlamlık, tik, tlb | 0/9 | 47 | 44qmt89y |
| 9, 15 | ağ araç, L3, parça, sağlamlık, UDP, soket | 0/6 | 26 | w_k6to7_ |
| 16, 17 | HTTP, TCP kayıp, seçenek, temel, verim | 0/5 | 22 | gjlbw3ey |
| 18, 19 | ağ PC, e1000, NTP, paket, TFTP teşhis, USB ağ, ağ dayanıklılık | 0/7 | 50 | wgwov35b |

Toplam 28 kapı ve 177 QEMU. Süre sınırında doğrulanan üç kısmi
koşu var. Dört vCPU bellek C 54.006/54.006, self-host 54.416/54.416
olay, iki imajda da 50 süreç tekrarında sızıntı yok. Kilit dört
vCPU'da iki kez dört milyon, sekiz vCPU'da self-host sekiz milyon
işlemi bitirdi. C sekiz vCPU'da 3.181.711 işleme ulaştı. Her iki
SMP kapısında kayıt kopyasından ilerleme satırlarını ve QEMU izini
ayrı ayrı silen dört mutasyon reddedildi. 28 ham kayıt tekrar okundu.

## 15. İlk açılış kontrol listesi

[Ortak liste](../../belgeler/KEMGU_OS_Gercek_Donanim_Kilavuzu.md#mini-masaüstünde-ilk-deneme)
yedi karşılaştırma ve kurulu hedef için dört ortak adım içeriyor.
İki makine kılavuzundan dönüşler ve bölüm bağlantıları doğrulandı.
M900 USB tuşunu F9 yapma ve G6 SOL bağlantısını bozma reddedildi.
Türkçe büyük İ ile başlayan güncelleme başlıklarına açık çapa eklendi.
Kılavuz denetimi ve lint geçti.

## Ara tam takım 15

Spark 3d957898, 22.54–23.15 TSİ.
`make -k -j10 --output-sync=target test_tumu_olcum` çıkış 0.
264 kapı, 21 dk 32 sn, self-host kabuk 279.896 KiB. 18 ATLANDI
izi önceki ara koşumlarla aynı kategorilerde. Kayıt `build/d54/ara15`.

## 16. G6 ESP özeti

`dalga54-g6` ile iki QEMU imajında GPT diski, ayrılmış FAT32 bölümü
ve dizin aynı özeti verdi. Açılış 1, NORMAL, MASAUSTU, iki NVMe,
birer xHCI, HDA ve Ethernet, eksik I219-LM, panik yok. İlk denemede
`sfdisk` ham FAT bölümünü boş DOS tablosu olarak gördü. Okuyucu bu
durumda da FAT32 başlığını ve sınırlarını doğruluyor. İki gerçek
kayıt kopyasıyla tekrar ve iki yeni açılış geçti. Yarım günlük,
çelişen makine, geçersiz seri tercihi uyarıldı. NVMe sınıfını
değiştiren mutasyon reddedildi. `dalga54-model` 6/6,
`dalga47-rapor` 8/8 ve lint geçti.

## 17. İki ardışık yeşil tam takım

Spark 31b0b2c5. Her turdan önce geçici dizin ve Python önbelleği
temizlendi. `make -k -j10 --output-sync=target test_tumu_olcum` iki
kez çıkış 0. Her iki zaman raporunda 264 kapı ve günlükte 18 ATLANDI
izi var. `kapilar.tsv` adları eşleşti, kopyadan bir satırı silme
ve çıkışı 1 yapma mutasyonları reddedildi.

| Kayıt | İstanbul saati | Süre | Self-host kabuk RSS |
| --- | --- | --- | --- |
| `build/d54/son17a` | 17 Aralık 23.17–23.39 | 21 dk 21 sn | 279.892 KiB |
| `build/d54/son17b` | 17 Aralık 23.39–18 Aralık 00.00 | 21 dk 24 sn | 279.784 KiB |

[Bulgular ve donanım sınırları](codex54_bulgular.md). İki koşumda
da kapsam dışı çekirdek ve derleyici değişikliği yok. Ek havuz
aynı dalda sürüyor.

## Ek 1. Bilinen makinelerle PCI karşılaştırması

`rapor_oku.py` her profil için dört ayrı özelliği sayıyor.
SMBIOS sonucu değişmiyor. Beş yapay şekil, altı model açılışı,
iki masaüstü ve lint geçti. Q35 AHCI ve çift NVMe ile her iki
profil de 1/4 verdi. İkinci disk puanı artırmadı. Yanlış I219
kimliği mutasyonu reddedildi.

## Ek 2. SOL ile UEFI menüsü

x86 EFI, PCI I/O protokolünün BAR0 erişimini ve 10 ms yoklama olayını
kullanıyor. Menünün zaman aşımı bağımsız. COM1 olmadan ayrıntılı
kip, seri tercihini kaydedip güvenli kip, SOL kapalı, kapalıyken
yerel klavye ve uyumsuz seri sınıfı iki derleyicide 10/10 geçti.
`dalga54-solmenu` soketi doğrudan okuyor. Bağlı soketin QEMU
dosyası ilk denemede yalnız firmware başlangıcını içerdi.

OVMF seri tuşları birleşik ConIn girdisine de iletti. PCI girişi
etkin değilken UART yollarını ayıran denetimi kaldırınca iki imaj
da yasaklı giriş sınamasında kaldı. `dalga54-menu` 8/8,
`dalga54-sol` 6/6, `dalga46-acilis-menu`, kılavuz dizini ve lint
geçti. [GOP menüsü](dalga54_ekranlar/07_menu.png) değişmedi.
Gerçek SOL ve MMIO firmware erişimi doğrulanmadı.

## Ek 3. İkinci M.2 kurulum hedefi

Önce `kur nvme1` mevcut yolunun iki imajla çalıştığı doğrulandı.
`diskler` yalnız bağlı bölümleri gösteriyordu. `kur --liste` şimdi
boş aygıtları da kapsıyor, iç disklerin adlarını ve 512 baytlık
sektör sayılarını diske yazmadan gösteriyor. [G6 seçimi](../../belgeler/G6_Mini_Ilk_Acilis.md#m2-hedef)
ve `yardim kur` güncellendi. Donanım sıra numarası fiziksel M.2
yuva numarası garantisi vermiyor.

`dalga54-m2` iki derleyiciyle geçti. 360.448 sektörlük dolu ilk
hedef ve olmayan üçüncü aygıt reddedildi. 327.680 sektörlük boş
ikinci aygıta kurulumdan sonra ilk diskin SHA-256 özeti değişmedi.
İki GPT kopyası, CRC, FAT, EFI dosyası ve çekirdek doğrulandı.
İkinci imaj tek başına USB'siz açıldı ve kurucu kaynağa yazmayı
reddetti. İkinci adı nvme2 yapan mutasyon iki turda da reddedildi.

### Derleme belleği

İlk tekil kurulum ölçümü 279.956 KiB. Seçili sürücü testleriyle
eşzamanlı üç tekrarda 280.280, 280.024 ve 280.076 KiB görüldü.
280.000 KiB tavanı korundu. Yalnız bağımsız x86 örneğinin çağırdığı
üç test yordamı ortak ring3 dosyasından çağıran örneğe taşındı.
Taşınan 14.788 bayt önceki içerikle birebir eşleşti.
`calistir_kem_os_x86` 55 değer satırıyla geçti. UEFI kabuğu
28.126 satırdan 27.789 satıra indi. `calistir_derleme_olcum` tekil
279.204 KiB ve eşzamanlı üç tekrarda 279.344, 279.296, 279.272 KiB
ile geçti. `dalga41-kur`, `dalga53-m900`, `dalga46-i219`, lint
ve sekiz işlevsel Dalga 54 hedefi yeniden yeşil.

## Son doğrulama

Ek havuz ve bellek düzeltmesi dahil 5dfd986f üzerinde Spark'ta tekrar
iki ardışık `make -k -j10 --output-sync=target test_tumu_olcum`.
Her tur ayrı temizlikten sonra, tek başına, çıkış 0 ile bitti.

| 18 Aralık TSİ | Kayıt | Kapı | Süre | Self-host kabuk |
| --- | --- | --- | --- | --- |
| 00.19–00.41 | `build/d54/ekA` | 264 | 21 dk 49 sn | 279.200 KiB |
| 00.41–01.03 | `build/d54/ekB` | 264 | 21 dk 21 sn | 279.436 KiB |

17 bölüm ve 3 ek, 9 yeni make hedefi. Her bölümde olumsuz denetim
veya mutasyon sınandı. Beşinci, onuncu ve on beşinci bölüm sonrasında
ara takımlar geçti. İlk kırmızı dahil 8 tam takım koşumundan 7'si
yeşil. Son iki turda da aynı 18 ATLANDI izi var. Tüm sürücüleri
toplayan hedef SSH kimliği üreten eski hedefleri de çağırdığından
bu dalganın sürücü kapıları seçilerek çalıştırıldı. Çalışma
17 Aralık 20.35–18 Aralık 01.03, yaklaşık 4 saat 28 dakika.
[Son süre ölçümü ve açık sınırlar](codex54_bulgular.md).
