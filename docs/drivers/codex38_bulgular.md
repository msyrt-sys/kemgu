# Codex Dalga 38 bulguları

## C38-001 — Karma mimari ve sabit CPU modelleri

ARM KVM yalnız doğal ARM konak ve erişilebilir `/dev/kvm` ile seçilir.
ARM GICv2 ve GICv3 TCG matrisleri ve sabit `cortex-a72` tarifleri mevcut
kapsamın parçasıdır. Qtest CPU yürütmez. x86 `max` CPU özellik matrisi TCG'ye
özgüdür ve TCG'de kalır. x86 SMP için TCG'nin `thread=multi` seçeneği korunur.

## C38-002 — Baseline çalışma dizini

İlk taban koşumu derin çalışma ağacında 108 baytlık QMP soket yoluyla
`sun_path` sınırına takıldı. Taban, aynı commit ile kısa bir geçici Git
çalışma ağacında yeniden başlatıldı.

## C38-003 — Zaman eşiği envanteri

- x86 açılış kâhini: beş turun konak ve konuk medyanı ayrı ayrı 650 ms altında
  olmalı. Çekişmeli aşımda sessiz tekrar kuralı korunuyor.
- x86 SMP tık kâhini: 150 BSP tıkını en çok 15 sn gözler ve çekirdekler arası
  yüzde 20 farkı denetler. Seri açılış süresi 30 sn.
- ARM CNTV: 50 tık, 5 sn gözlem, seri/QMP ve duvar/QMP ayrı ayrı 75–125 Hz.
  ARM asal sayımında KVM dört süreç hızlanma eşiği 1,50.
- USB çıkar/tak sınırları ve TCP kayıp duraklaması G56/G50 kapsamında ayrıca
  ele alınır. x86 KVM ölçümü alınana dek mevcut eşikler iki kipte geçerlidir.

## C38-004 — Ortak kilit ve kaynak haritasında yanlış alarm

İlk ara koşumda paylaşım denetimi tek kilit dosyasını iki ayrı tariften
görünce çakışma bildirdi. İki hedef artık aynı kilit tarifini kullanıyor.
Python arama yolu da kâhin fikstürlerinin girdi dizini olarak taranıyordu.
Yol bileşenleri ayrı verilince kaynak haritası tabanla eşleşti.
Üç hedefli denetim geçti. Sahte alt make çağrısı iki kipte de ortak kilidin
elde tutulduğunu doğruladı.

## C38-005 — x86 komut dizisinin ilk öğesi

İlk ara takımda ortak x86 önyükleme kâhini program adını da seçenek
işleyicisine verdi. Varsayılan TCG seçeneği ilk öğe olarak eklendi ve
Python `-accel` adlı ikiliyi açmaya çalıştı. Seçenek işlemesi artık
program adından sonraki dilimi alıyor.

## C38-006 — Soğuk ve sıcak ağaçta UART hazırlık tarifi

Tabanın soğuk ağacında `build/kernel.elf` hazırlanırken
`calistir_uart_merhaba_bare_metal` alt-make tarifi zamanlandı. İlk ara
koşumda ELF, bölüm 2'nin ARM QEMU duman testinden zaten hazırdı.
Sıcak ve soğuk ağaçta kapı planı aynı. Zaman satırı, ELF yeniden
derlenirse oluşuyor. Birleşik rapor bu hazırlık tarifini sıcak ağaçta
`önbellek` olarak gösteriyor. ARM QEMU duman kapısı her iki durumda koşuyor.

## C38-007 — Sahte koşucunun iç içe UEFI QMP soketi

İlk bölünmüş koşumda dört PS/2 kapısı, koşucu altında iç içe UEFI çalışma
dizininde 112 baytlık soket yolu denetimine takıldı. UEFI kâhini soketi
QEMU ile istemcinin ortak çalışma dizinine göre adlandırıyor ve bu gerçek
yolun uzunluğunu ölçüyor. Donanım kâhini ve QEMU süre eşikleri korunuyor.

## C38-008 — G50 ve G56 ölçüm koşulları

G56 kâhini USB klavye çıkarıldıktan sonra PS/2 giriş yolunu ve konuk
IRQ halkasını gözlüyor. G50 pcap kaydı QEMU kapanışından sonra okunuyor.
İkinci tekil turun C derleyicisi ölçümünde konuk yeniden iletim sayısı
146, pcap tekrar sayısı 144 çıktı. İki yönün SHA-256 ve tüm bayt kapsaması
geçti. Mevcut test iki farklı gözlem sayacını raporluyor ve pcap'te
gerçek yeniden iletim olmasını denetliyor. Yeni kod sayım toleransı
getirmiyor. İki kâhinde mevcut bekleme tavanları korunuyor.
