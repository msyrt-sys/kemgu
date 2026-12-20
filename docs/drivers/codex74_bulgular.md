# Dalga 74 bulguları

## Ortak koşucu

20.12 13.36–14.50 arasında beşinci grubun sırada kalma süresi 74 dakikayı geçti. Yük başlamadı. Dört hedef dizinini de tabandaki içerikle build/ altında ayırdım. Böylece son grubun sonucu sonraki onarımlardan etkilenmez. Diğer oturumun kilidi korunuyor.

## Kâhin zamanlaması

- ARM'de CNTVCT örneği seri ve QMP'de aynıydı. İkinci örnek penceresinin duvar süresi VM duraklamasını da kapsıyordu. İki gerçek sınır aşımı ve ayrıca kontrollü 210 ms duraklama bunu ayırdı. Zamanlayıcı kesmesinin kendisi gecikirse konuk da bant dışına çıkabilir. Bu durum hâlâ kırmızı.
- Paket hatasında beklenen çıktı `HATA bilinmeyen komut` satırında bitiyordu. Gerçek seri dosyasında devamı `KABUK_HAZIR` ve `Sistem kapatılıyor.` idi. QEMU S5 kodu sıfırdı. Okuma yarışını kapanıştan önce tam komut yanıtını bekleyerek giderdim.

## G50 için LOOP önerisi

Kâhin sayımı hatalıydı. Pcap zaten QEMU kapanışından sonra okunuyordu. Bir örnekte 1.658.835 ofsetli 1.460 bayt önceki iki paketin parçalarını yeniden gönderdi. Başlangıç sıra numarası yeni olduğu için eski kâhin 136 yerine 135 saydı. Başka bir kayıtta ısınma FIN'i iki kez gönderildi (135/134). En yüksek sıra numarası da yeterli değil. 2.084.906 ofsetli ilk gönderim, 2.083.446 ofsetli ilk gönderimden önce kaydedildi. Konukta ag_tcp_tekrar yalnız başarılı gönderimde, TcpBag.yeniden farkı kadar artıyor. İki akışın ayrı byte kapsamı, tekrar SYN/FIN ve tam eşitlik bu üç durumu ayırıyor. Kayıp enjeksiyonu yakalamadan sonra, sıfır pencere yoklaması bu eşte yok.

## G56 için LOOP önerisi

Özgün “Tüketilen tuş d” bu tabanda yeniden görülmedi. `59bd4f55` zaten HID seçiminin kapanmasını ve PS/2 halka adresini bekliyor. Üç dış zaman aşımında (240 sn, rc 124) ayrı derleyici günlüklerinin altısında da USB_CIK başlangıç adımı yok. Beşinde kullanıcı ELF hazırlığı, birinde UEFI imajı son kayıttı. Bu durum G56 kanıtı sayılmaz. Soğuk kopyada aynı derleyici çıktısına eşzamanlı bağlamadan kaynaklanan 8 hazırlık hatası da ölçüm dışında ayrıca saklandı. Önce ortak araçları kurup QEMU kapılarını sonra başlatmak gerekiyor. G56 açık izlenmeli, yeni tanılarda QMP, konuk seçimi, halka ve donanim ayrı izlenebilir. Konuk USB sürücüsü ve kabuk döngüsü değişmedi.

## ARM aşırı abonelik

20.12 17.34 kilitli `paralel` örneğinde `calistir_arm_smp_asiri` 9/20. turda `ARM KILIT ZAMAN HATA` verdi. CPU 8 ve 9 üzerinde sekiz KVM vCPU, 12,062 sn, 14.460/16.384 yazım, sayaç 14.460, fark 0. Üç çekirdek bitmişti, diğer beşi 1663 veya 1664 işteydi. Konuğun 12 saniyelik canlılık sınırı aşıldı. Çekişme kararı yalnız konak bekleme hatasını tanıyor. Bu ölçümde veri kaybı veya G26'nın fazla parçası görülmedi. İlerleme yavaşlığıyla kalıcı durmayı ayırmak için bilet sahibinin ilerlemesi ve vCPU bekleme süresi birlikte izlenmeli. Kısmi sonuç başarı sayılmadı.

Ardından yapay yüksüz tek kapıda 86 / 69 / 69 saniyede üç kez rc 0. KVM'de 60/60 tam sonuç ve sıfır kayıp. Aşırı abonelikteki 12 sn sınırını ve karar kuralını değiştirmedim.

## Ara takım sonrası ayrım

- İki ARM kilit kırmızısı da bilet deneyi sırasında görüldü. Normal kipte konuktan gelen süre hatası D-892'nin konak zaman aşımı sınıfına girmiyordu. Kayıpsız bir son durum tek başına yeterli değildir. Yeni karar, QMP örneklerinde ilerleme, biletler, verilen ve sunulan sayaçlar, yerel yazım, işçi durumları ve panik bayrağı denetiminden sonra yalnız ölçülmüş çekişmede bir tam tekrar yapıyor. FIFO veya sayım kusuru hemen kırmızı. 12 ve 20 saniyelik sınırlar aynı.
- Tek kapı çağrılarını paylaşan makinede `arm_smp_kilit` üç kez denendi. Birincide 12.439 ve karar turunda 8.961, üçüncüde 12.064 ve 11.168 yazıma ulaştı. İşler tamamlanmadı, iki koşum da kırmızı kaldı. İkinci çağrı tam sonuçla geçti. CPU meşguliyeti 1,00 iken 600 saniyede sessizlik oluşmadı. TCG için QEMU kapalıyken kullanılan sessizlik penceresi aynı makinedeki `arm_smp_kahin.py` ile eşlendi (1800 sn). Bu süre konukta harcanamaz. KVM'de 600 sn korunuyor.
- Boru D56 kâhininde iki ayrı kullanıcı programının tek hazır istemini paylaşması ilk işin başarısına rağmen grubun zaman aşımına düşmesine yol açtı. Self seri kaydında 39 başarılı süreç, son PID 153. Programları tek tek çalıştırınca her birinin durumu aynı 15 sn sınırıyla denetleniyor. IR, ELF, çıkış, ret ve imaj karşılaştırmaları yerinde.
- Açılışta C ve self ayrı QEMU'lar açıyor ve aynı duvar saatini ölçüyor. İki yeniden ölçümde de 1202 sn sonunda sessizlik yoktu. İki turun çakışmasını önlemek için yalnız beşer örneğin alındığı kesim ortak dosya kilidinde. Bu işlem dış çekişmeyi ortadan kaldırmaz. Her iki medyan da 650 ms altında olmalı. Çekişmesiz aşım ve ikinci aşım kırmızı kalır.

### Açılış ölçümünde işlemci yerleşimi

Sıraya almak tek başına yeterli olmadı. Self imajının ilk iki karar medyanı 675,6 ve 657,2 ms kaldı. `build/` içindeki ek TSC damgalı imajda kabuk damgasından disk bildirimine kadar 134–145 ms ölçüldü. Süre, açılış günlüğünün dizin kurulumu, veri yazımı, sektör günlüğü ve temizleme arasında dağılıyor. Herhangi bir disk işlemi kaldırılmadı. Bu süre host ölçümüne dahil olmalı.

Aynı özgün self ELF ve aynı beşli protokolle varsayılan yerleşimde 680,8 ms, yüksek kapasiteli CPU'larda 542,5 ms, kalanlarda 658,3 ms ölçüldü. Spark'ta Linux `cpu_capacity` değerleri 718–731 ile 997–1024 arasında iki gruba ayrılıyor. Yeni kâhin izinli CPU'lar arasında en yüksek kapasitenin en az %90'ına sahip grubu iki derleyiciye de uyguluyor. Veri yoksa izin kümesine dokunmuyor. Ölçüm bitince önceki izinler geri geliyor. Bu bir konak yerleşim kararı. Eski ve yeni süreler farklı yerleşimle alındığı için bunlar kernel hızlanması sayılmamalı.

## G37 PPI ölçümü

Son takımda TCG GICv2 dört CPU'lu hücrenin ilk gözleminde konak 83,4–88,4 Hz, konuk 74,8–83,8 Hz. Yeniden ölçümde konak 77,1–92,5 Hz, konuk 59,1–68,5 Hz. İki pencerede de tüm çekirdekler çevrimiçi ve ilerliyor. SMP imajında her kesme göreli TVAL ile sonraki 10 ms aralığını yeniden kuruyor. Konuk CNTVCT zamanını kullanmak tek başına konağın vCPU çalıştırma gecikmesini ayırmıyor.

Aynı imajı iki GIC sürümü ve 4/8 CPU ile yeniden ölçtüm. Normal TCG'de 4 hücreden 3'ü bant dışı. Komut başına 256 ns ile 99,5–100,3 Hz, 32 ns ile 99,7–100,0 Hz. Konak duvar saatine göre oranlar sırasıyla yaklaşık 259–292 ve 38–47 Hz. Bu iki saatin aynı hızda aktığı varsayılamaz.

Önerilen G37 kaydı — İlk tur normal TCG'de zorunlu. Yalnız ölçüm bandı dışına çıkan ve CPU çekişmesi ölçülen çok CPU'lu TCG hücresi için tek karar tekrarında `-icount shift=8,sleep=off` kullanılıyor. Bu tekrarda vCPU'lar aynı anda konak iş parçacıklarında koşmadığından ilk turdaki topoloji, kayıtlar ve her CPU için 50 yeni kesme denetimi özellikle korunuyor. İkinci turda aynı denetimlere ek olarak her çekirdeğin seri/QMP sayısı ve konuk sayacına göre hızı geçmeli. Eksik CPU, GIC, sayaç ya da zaman aşımı hatası tekrar almıyor. Tek CPU, KVM ve yük taraması kararı değişmedi.

## Seçicide derleme ölçümü

Dalga 73 birleşimi sonrası 19 kapılık ilk seçicide `codegen` 20.000/5.000 duvar süresi oranı 11,99 oldu (2,1206 / 0,1769 sn). Üst sınır 10,0. `/usr/bin/time` çıktısında işlemci payları büyük örnekte %40, küçük örnekte %75. Tepe bellekleri sırasıyla 50.572 ve 14.704 KiB. Tek başına üç ölçümde oran 4,37 / 4,31 / 3,89. Aynı seçicide yeniden 3,75. Süre aşımı çekişmeyle uyumlu. Derleyici kusuru kanıtlanmadı. Süre ve bellek tavanları aynı.
