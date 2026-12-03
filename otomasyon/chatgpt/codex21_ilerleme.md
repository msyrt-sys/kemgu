# Dalga 21 ilerleme kaydı

Her bölümde x86 UEFI ve kabuk, USB/depo, dağıtım imajı ve FAT denetimleri, iki derleyiciyle sürücü testleri, ChatGPT köprüsü, kapı seçimi, bütçe ve yüzey haritası çalıştırıldı. Paylaşılan sürücü değişikliklerinde ARM önyükleme ve QEMU çekirdek kapıları da çalıştırıldı.

| Bölüm | Bölüme özgü ölçüm |
|---|---|
| 1–2 | `xhci_qemu_model_test.kem` ile özgün ve değiştirilmiş QEMU izleri |
| 3 | `xhci_port_bekleme_test.kem`, `calistir_bm_x86_acilis_suresi` |
| 4–6 | `calistir_x86_usb_cok_uc`, `calistir_x86_usb_matris`, `calistir_x86_usb_cikar_tak` |
| 7–10 | `calistir_x86_dsdt`, `calistir_x86_erken_gop`, `calistir_x86_acilis_kaydi`, `calistir_x86_kalici_ev` |
| 11–14 | `calistir_x86_pc_genis`, `calistir_x86_ag_dayaniklilik`, `calistir_x86_kok_guvenligi`, `calistir_x86_rtc_fat` |
| 15–16 | `calistir_x86_kabuk_gecmisi`, `kem_os_usb_tani.img`, `calistir_x86_tani_imaji` |
| 17–20 | Donanım belgesi bağlantıları, üretilen haritalar, tam takım zamanları, sıkı bütçe negatif kontrolü ve teslim belgelerindeki bağlantılar |

## Bölüm 1 — xHCI olay enjeksiyonu

HP günlüğündeki Stopped kodu, başka yuvanın tamamlaması ve port durum değişimi iki QEMU izinde oynatıldı. Sürücü sonraki TRB’ye ulaştı, ERDP yazıları ve yabancı olay sayacı doğrulandı. D-879/8 atlaması devre dışıyken özgün iz geçti, enjeksiyonlu test 11 ile çıktı. Bölümün x86 UEFI, USB/depo, imaj, iki derleyicili sürücü, köprü ve kapı altyapısı denetimleri geçti. Taban ölçümü dahil süre 30 dakika.

## Bölüm 2 — Sekiz xHCI olay türünü ayırt et

xHCI olay dağıtıcısında 32–39 türleri iki kayıtlı izde sınandı. Tür 37 kod 21 ayrıntılı hata üretti. Aynı olayı tüketip atlayan sabotajda test 37 ile çıktı. Ortak kapılar geçti. Süre 4 dakika.

## Bölüm 3 — Kök port bağlantısını ölçerek bekle

Kök portlar ortak saatle örneklendi. USB2 için 100 ms kesintisiz CCS, USB3 için U0 beklendi. 150 ms’de bağlanan aygıt 250 ms’de hazır oldu. Yoklama beklemesi kaldırılınca geç aygıt bulunamadı. Tarama, kayıtlı xHCI izini korumak için kabuk yürütücüsünde çalışıyor.
C derleyicisinde açılış medyanı konakta 318,8 ms’den 472,4 ms’ye, konukta 315,4 ms’den 468,9 ms’ye çıktı. Self-host ile konakta 447,5 → 596,8 ms, konukta 442,0 → 593,2 ms ölçüldü. Dört medyan da 650 ms sınırı içindeydi. Ortak kapılar geçti. Süre 5 dakika.

## Bölüm 4 — USB uçlarının halkalarını ve HID arayüzlerini ayrı kullan

Aynı aygıttaki altı ucun DCI ve DMA adresleri bağımsız sınandı. BOT/ECM yerleşimi korundu. HID beklemeleri arayüz protokolünü kullanıyor. İki IN halkasını aynı adrese yöneltmek kapıyı kırdı. QEMU’da hub arkasında CCID ve ses aygıtları takılıyken klavyeden önyükleme diski okundu. Ortak kapılar geçti. Süre 8 dakika.

## Bölüm 5 — On USB donanım bileşimini gerçek QEMU ile sına

İki xHCI denetleyicisinde on USB topolojisi her iki derleyiciyle çalıştı. Her hücrede klavye girdisi ve önyükleme bölümü doğrulandı. CCID tanımlayıcısının HID sanılması ve iki IN halkasının çakışması ayrı ayrı yakalandı. Ara tam takım kırmızı döndü. Ayrı koşumlar ve kök nedenler bulgulara işlendi. Yirmi hücre koşumu 5,83–12,16 sn sürdü. İkinci IN halkası bozulan iki uç aynı DMA adresini (66453568) verdi. Son ara takım 29 dk 37 sn, rc=2 (16 hedef). Disk zaman aşımı 1 IOPS ile bağımsız üretildi. Düzeltmeden sonra her iki derleyicide 1 ve 8 IOPS koşumlarında üçer fiziksel okuma ve çalışan MSI-X vektörü ölçüldü.
Son düzeltmeyle on altı kırmızı hedefin tamamı bağımsız tekrarda rc=0 verdi. Ortak kapılar geçti. Süre 105 dakika.

## Bölüm 6 — USB kök portunun alt aygıtlarını güvenle ayır

USB disk ve klavye söküp takma, SCSI READ(10) sürerken diski sökme ve hub ile alt ağacını ayırma senaryoları C ve self-host derleyicilerinde geçti (6 × 2). İmajın kirli biti 1 kaldı. Shift basılıyken USB klavye ayrıldıktan sonra PS/2’den, yeniden bağlandıktan sonra USB’den komut çalıştı. Hub değişim bildirimi engellendiğinde kapı kırmızı oldu. Sökme sırasında okuma 1,003 sn’de zaman aşımıyla kabuğa döndü ve bağımsız kontrolde sökülen disk konuk envanterinde kaldı. Uygulama ve kapılar 20.04–20.17 arasında 13 dakika sürdü. Bölüm commit’i 23.50’de atıldı.

## Bölüm 7 — FADT kaynaklı DSDT sınırını ve güç yollarını doğrula

FADT’nin işaret ettiği DSDT adresi, boyu ve UEFI bellek türü açılışta kaydediliyor. Sentetik 96 KiB tablo ve Q35’in 24 PCI köprüsü için ürettiği 94.029 baytlık gerçek DSDT işlendi. Her iki derleyiciyle ikinci açılış ve S5 kapanışı QMP üzerinden doğrulandı. 64 KiB sınırına dönünce saf test exit=1 verdi. PM1 yazımı kaldırılınca çalışan konuk kapanma süresini aştı. Ortak kapılar geçti. Süre 8 dakika.

## Bölüm 8 — İlk çekirdek adımlarında GOP istisna ekranını kur

Stub GOP bilgilerini ve son devri bildiriyor. İlk IDT BSS temizliğinden önce kurulur. Konukta #UD tetiklenince altı satırlık GOP ekranı ile seri iletinin vektör, hata, RIP, CR2 ve adım alanları doğrulandı. Tanı açıkken normal açılış satırları ekrana çizildi. IDT geciktirilince ilk adım testi kırmızı oldu. Ortak kapılar geçti. Süre 6 dakika.

## Bölüm 9 — Açılış günlüğünü önyükleme diskinin veri bölümünde döndür

2 GiB'a büyütülmüş USB imajı altı defa açıldı. İki derleyicide açık oturuma özgü damga klavyeden girildi ve dört önceki günlüğün baytları bağımsız FAT okuyucusuyla denetlendi. Her kapanıştan sonra fsck ve FSInfo denetimleri geçti. Aygıt kimliği koşulu kaldırıldığında yabancı veri bölümlerini içeren seçim testi exit=2 verdi. Panikte kesilmiş bir disk yazımıyla yarışmamak için son güvenli açılış kaydı korunur. Ortak kapılar geçti. Süre 10 dakika.

## Bölüm 10 — Önyükleme veri bölümünü kalıcı /ev olarak bağla

Önyükleme diskinin temiz veri bölümü /ev olarak yazılabilir bağlandı. İki açılış arasında kullanıcı dosyası korundu, FSInfo sayacı onarıldı. Kirli veri bölümünün SHA256 değeri aynı kaldı. Salt okunur bağlama mutasyonunda yazma KEMGU kabuğunda reddedildi. Ara takım rc=2, 6 kırmızı hedefin her biri bağımsız tekrarda rc=0. Ortak kapılar geçti. Süre 69 dakika.

## Bölüm 11 — x86 makine, RAM, SMP, GOP ve seri portsuz açılışı ölç

On yeni hücrede QMP belleğinden çekirdek sayısı, UART varlığı, ELF sayfalarının sahipliği, kgun ve klavye çıktısı ölçüldü. GOP üç farklı OVMF PlatformConfig ayarıyla ve screendump boyuyla doğrulandı. Seri port algılamasını sürekli açık yapan sabotaj COM1 bulunmayan hücreyi kırdı. Ortak kapılar geçti. Süre 6 dakika.

## Bölüm 12 — USB ağ yapılandırmasını seç ve bağlantı kopuşunu sına

Tüm USB yapılandırmalarından ilk geçerli ECM seçildi. QEMU usb-net üzerindeki yapılandırma istekleri USB pcap kaydından okundu. e1000e, igb ve usb-net indirmeleri sırasında set_link uygulandı, yeniden DHCP ve ping ölçüldü. İlk yapılandırmaya sabitlemek ECM kapısını kırdı. Ortak kapılar geçti. Süre 6 dakika.

## Bölüm 13 — UEFI kökünü yalnız doğrulanmış açılış aygıtına bağla

UEFI kökü yalnız aygıt yolunda bildirilen bölümle tekil eşleşmede bağlandı. Eşleşme olmayınca tek FAT32 dahi otomatik kök olmadı. USB ve iki yabancı disk, görünmeyen önyükleme taşıyıcısı ve tek yabancı ESP sınandı. Yabancı disk özetleri aynı kaldı. İlk FAT32'yi seçen sabotaj kök kapısını kırdı. Ortak kapılar geçti. Süre 7 dakika.

## Bölüm 14 — RTC yüzyılını ve FAT32 zaman damgasını doğrula

RTC BCD/ikili, 12/24 saat, çift örnek, UIP ve FADT Century yazmacı kapılandı. Konuk saatini 2031-06-15'e sabitleyen QEMU ile ham FAT dizin damgası karşılaştırıldı. BCD çözümü kaldırılınca tarih kapısı kırmızı oldu. Mevcut yazıcı başarılı RTC okumasında gerçek saati, okuma hatasında 1980-01-01 varsayılanını kullanıyordu. HP'deki 2016-05-12 tarihinin nedeni donanım RTC ölçümü olmadan belirlenemiyor. Ortak kapılar geçti. Süre 6 dakika.

## Bölüm 15 — Komut tamamlamasını ve kalıcı kabuk geçmişini ekle

Kabukta oklarla gezilen geçmiş 32’den 64’e çıkarıldı ve /ev/.gecmis üzerinden ikinci açılışta geri yüklendi. Tab yerleşik komutları ve yolları tamamladı. Her iki derleyicide USB ve PS/2 klavyelerle sonsuz kullanıcı süreci Ctrl+C ile durdu. Ctrl+C kaldırılınca altı saniyelik kapı kırmızı oldu. Ara takım 35 dk 34 sn, rc=2; 14 kırmızı hedef düzeltmelerden sonraki ayrı koşumlarda geçti. Ortak kapılar geçti. Süre 90 dakika.

## Bölüm 16 — Gerçek makine tanı imajını ve Spark kılavuzunu hazırla

Tanı imajı derlendi. QEMU dağıtım imajının kopyasını açtı. ESP ayarı, erken GOP ekranı, günlük ve fsck ölçüldü. Spark USB yazma ve okuma komutları kılavuzda belgelendi. Negatif kontrolde imajın bir kopyasında yalnız AYAR.TXT içindeki tani=1 baytı 0 yapıldı; QEMU normal kabuğa ulaştı ve tanı işareti denetimi kırmızı oldu. Ortak kapılar geçti. Süre 4 dakika.

## Bölüm 17 — Fiziksel makine sonuçlarını ve aygıt kapsamını belgele

HP ve ASUS fiziksel sonuçları ile D-879’un dokuz maddesi yol haritasına işlendi. Kökü bilinmeyen ASUS durumu ve gerçek USB Ethernet ölçümleri açık bırakıldı. Bu belge bölümünde tarif edilmiş bir sabotaj bulunmuyor.
Belgedeki yerel bağlantılar doğrulandı. Bir kopyada donanim/hp_x360_11/acilis_tani9.txt bağlantısı bozulunca denetim kayıp dosyayı bildirdi ve rc=1 döndü. Ortak kapılar geçti. Süre 4 dakika.

## Bölüm 18 — Sabotaj ölçümlerini ve kapı yüzeyini kayda geçir

Uygulanan sabotajların ölçümleri envantere işlendi. İki kapı haritası yeniden üretildi ve yeni KEMGU dosyaları için okuyan kapı arandı. Harita, yüzey ve bütçe kapıları çalıştırıldı.
Kapı yüzey haritasının kopyasından USB satırı silinince mevcut denetçi rc=1 verdi. Ortak kapılar geçti. Süre 4 dakika.

## Bölüm 19 — Üç normal takımın ve stres takımının sürelerini kaydet

| Tur | İş | Süre | Çıkış | Konak yükü (1 dk, baş/son) |
|---|---:|---:|---:|---:|
| 1 | 10 | 2216.3 sn | 2 | 14.4 / 11.6 |
| 2 | 10 | 1978.6 sn | 2 | 2.5 / 5.6 |
| 3 | 10 | 1838.9 sn | 2 | 2.0 / 5.9 |
| 4 | 20 | 1835.2 sn | 2 | 2.9 / 3.6 |

İlk tur ölçüm kopyasında USB çıkar/tak süresi bütçeyi bir saniye aşınca sıkı rapor rc=3 verdi.

| Tur | Tamamlanan farklı kapı | Kırmızı kapı | Yeni x86 kapıları, geçen/toplam |
|---:|---:|---:|---:|
| 1 | 237 | 4 | 13/13 |
| 2 | 237 | 1 | 13/13 |
| 3 | 237 | 1 | 13/13 |
| 4 | 237 | 3 | 13/13 |

Yedi farklı hedef toplam dokuz kez kırmızı çıktı. Dokuz bağımsız tekrarın tümü rc=0 döndü. İki konuklu ağ kapısı üç turda aynı belirtiyi verdi. TCP akışlarında 1 MiB iki yönde de eksiksizdi, ARM virtio-blk imajına sırasıyla 17, 1.309 ve 1.648 sektör yazılmıştı. Diğer ölçümler USB zaman aşımı, PC matrisi kapanışı, eşzamanlı HTTP ve ARM zamanlama kapılarıyla ilgilidir. Ayrıntılar `otomasyon/chatgpt/codex21_bulgular.md` Bölüm 19’dadır.

Ortak kapılar geçti. Süre 156 dakika.

## Bölüm 20 — Dalga 21 mimari, test ve donanım belgelerini tamamla

Mimari, test altyapısı, ağ ve USB olay belgeleri güncellendi. Her bölümün çalıştırılan kapıları, sabotajları ve süreleri ilerleme ve bulgu dosyalarında toplandı.
Belgedeki yerel bağlantılar doğrulandı. Bir kopyada KEMGU_OS_Sabotaj_Envanteri.md bağlantısı bozulunca denetim kayıp dosyayı bildirdi ve rc=1 döndü. Ortak kapılar geçti. Süre 4 dakika.
