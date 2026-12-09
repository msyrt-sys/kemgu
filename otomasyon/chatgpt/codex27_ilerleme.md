# Dalga 27 ilerleme

Görev dosyasındaki 16 numaralı bölüm ve dört ek iş izleniyor. Başlangıç
`47dbe7b2`, çalışma dalı `codex/dalga27`. Kök Makefile yerine mevcut
`tests/drivers/Makefile.drivers` kullanılıyor.

## 1 — ext2 disk biçimi

- Süper blok geometrisi, grup tablosu, inode ve dizin kayıtları çözüldü.
- `calistir_ext2_meta` 1 KiB ve 4 KiB blok boylarında, tür alanlı ve eski
  dizin biçimlerinde C/self-host çıktısını `debugfs` ile eşledi. İki derleyici
  de bozuk süper blok imzasını reddetti.
- Sabotajda imza denetimi çıkarıldı. Bozuk imaj kabul edildi ve kapı
  `returncode=0` ile gelen yanlış dizin listesini reddetti. Geri alınınca yeşil.
- Dil kartı iki derleyiciyle yeşil. Gerçek QEMU disk yolunun kapısı bölüm 3'te.

## 2 — ext2 dosya verisi

- Doğrudan, tek ve çift dolaylı bloklar, seyrek sıfır blokları ve dosya sonu
  aralık okuması eklendi. Üçlü dolaylı blok için açık hata dönüyor.
- `calistir_ext2_buyuk` 16 MiB çıktıyı C/self-host ve `debugfs` arasında
  SHA-256 ile doğruladı. Aralık dışı çift dolaylı işaretçi iki derleyicide reddedildi.
- Sabotaj çift dolaylı tablonun hep ilk girdisini seçti. SHA-256 karşılaştırması
  kırmızı oldu. Kaynak geri alındı, kapı yeşil.
- Bölüm 1 sonrası dil kartı ve 174 testlik `calistir_chatgpt_kopru` yeşil.

## 3 — ext2 VFS

- x86 kabuğunda `bagla ext2 <bölüm> /mnt/<ad>` ile salt okunur bağlama,
  `ls`, `cd`, `cat` ve VFS dosya okuması eklendi.
- `calistir_ext2_vfs` iki ayrı SATA/GPT QEMU konuğunda yeşil. Olumsuz örnekler
  FAT32'yi ext2 olarak bağlama, yanlış harf büyüklüğü, çift bağlama, doğrudan
  yazma ve süreç yönlendirmesi. İçerik debugfs ile, disk SHA-256'sı önce/sonra eşit.
- Sabotaj dizin adını yalnız bayt boyuyla karşılaştırdı. Her iki konuk
  yanlış büyük harfli adı kabul etti ve kapı kırmızı oldu. Kaynak geri alındı.
- Paylaşılan VFS değişikliğiyle `calistir_kem_os_arm` C/QEMU yeşil.

## 4 — Kabuk ikameleri

- x86 kabuğunda `$(komut)` ve `$((ifade))` iç içe çalışıyor. Komut çıktısı
  ayrı tampona alınır, son satır sonları ayıklanır, çalışma dizini ve kabuk
  değişkenleri geri yüklenir. Yönlendirme işleçleri ikameden önce ayrılır.
- Saf ayrıştırıcı testi ve `DALGA27_KABUK=ikame calistir_dalga27_kabuk` iki
  derleyicide yeşil. İç içe ikame, dosya içeriği, boru yönlendirmesi, sıfıra
  bölme ve eksik kapanış parantezi ölçüldü.
- Sabotaj aritmetik sonuca 1 ekledi. İki QEMU turu 14 yerine 15 verdi ve
  kırmızıya döndü. Geri alma sonrası hedefli kapı yine yeşil.

## 5 — Betik işlevleri

- x86 kabuğunda `islev ad {` ve kapanış `}` arasında betik işlevi tanımlanır.
  İşlevler kendi konumsal argümanları ve ortam kopyasıyla çalışıyor.
  `yerel AD=deger` yalnız işlev içinde kabul ediliyor.
- `DALGA27_KABUK=islev calistir_dalga27_kabuk` iki derleyicide yeşil.
  İç içe çağrı, argüman/ortam iadesi, yinelenen ad, kapanış eksiği ve
  özyineleme sınırı doğrulandı.
- Ortam iadesi kaldırıldığında iki QEMU turunda dış değişken `dis`
  yerine `ic` kaldı ve kapı kırmızı verdi. Kaynak geri alındı.

## 6 — Kısa devre ve burada-belge

- x86 kabuğu eşit öncelikli, soldan yürüyen && ve || zincirlerini destekliyor.
  Betikte <<ETIKET gövdesi ilk sürecin standart girdisine bayt olarak bağlanır.
- DALGA27_KABUK=zincir kapısı iki QEMU konuğunda başarı, başarısızlık,
  kısa devre, iç içe ikame, boş belge ve eksik son etiketi doğruladı.
- Belgeyi süreç girdisine bağlamayan sabotaj her iki derleyicide kedi
  çıkış 6 verdi. Kaynak geri alındı.

## 7 — Kılavuzdan kabuk yardımı

- Komut dizini ve kısa yardım, kullanıcı kılavuzundaki tek tablodan
  üretiliyor. Üreteç yerleşik komut yönlendiricisindeki her adı denetliyor.
- calistir_bm_x86_belge15 her derleyicide 80 konu, bilinmeyen konu ve
  kılavuzdaki altı KEMGU örneğini gerçek QEMU'da doğruladı.
- Üretilen pwd metni değiştirilince kaynak eşitliği kapısı kırmızı verdi.
  Üretilen kaynak geri alındı.

## 8 — 32 TCP istemcisi

- ag tcp dinle 32, yankı sunucusu için 24 ilave halkayı isteğe bağlı ayırır.
  Sunucu yoğun yükte bağlantı başına sınırlı iş yapar ve tarama başlangıcını
  döndürür. Varsayılan sekiz halkalı kip korunuyor.
- calistir_dalga27_tcp32 iki derleyicide 32 yerel bağlantı, istemci başına
  doğru yanıt, ilk istemci okumayı bekletirken diğer 31'ine hizmet ve
  QMP tablosunda 32 → 0 doğruladı. Pcap'te 32 ayrı SYN-ACK görüldü.
- 31 yuva sabotajında iki konuk da 32. bağlantıyı sıfırladı. Kaynak geri alındı.

## 9 — İki konuk arasında UDP sohbet

- sohbet gonder/dinle iki uç arasında bir mesaj ve bir yanıt aktarır.
  Uzak IP ve portu doğrular, süre aşımında çıkar.
- calistir_dalga27_sohbet iki derleyicinin QEMU soket ağında iki yöndeki
  metin ve UDP portları ile geçersiz yerel portu doğruladı. x86 iki-konuk
  kapısı da uygulama dönüşünü çalıştırır.
- Çıkış portuna 1 ekleyen sabotaj, beklenen eşten yanıt alınamadığı için
  iki turda da kırmızı verdi. Kaynak geri alındı.

## 10 — Arayüz sayaçları

- ag istatistik, lo ve etkin eth0 için alınan/gönderilen paket, bayt ve
  alım hatalarını gösterir.
- calistir_dalga27_istatistik ile iki derleyicide QMP sayacı ve Ethernet
  pcap baytları eşleşti. Yanlış IPv4 sağlaması hata sayacını bir artırdı.
  Döngü arayüzü bir ping için iki paket ve 148 bayt kaydetti.
- Gönderilen paket sütununa alınan paketleri yazan sabotaj, iki kâhini
  kırmızıya döndürdü. Kaynak geri alındı.

## 11 — ARM virtio-blk ve FAT32 yazma

- VirtIO salt okunur ve flush özellikleri uzlaşılıyor. FAT32 her değişiklik
  grubunu sonraki grubun yazımından önce diske eşitliyor.
- C ve self-host ile TCG ve KVM üzerinde 8193 baytlık konak dosyası okundu,
  dönüştürülüp yazıldı ve mtools ile doğrulandı. QMP her turda 22 yazma ve 4
  flush saydı. Salt okunur diskin SHA-256 özeti değişmedi.
- Flush kaldırılınca her iki derleyicide QMP 22 yazma ve sıfır flush gösterdi.
  Kapı kırmızı verdi.

## 12 — ARM NVMe okuma

- ARM kök PCIe yoluna NVMe 64 bit BAR tanıma ve ayrılmış DMA üzerinden
  okuma eklendi. xHCI kâhini aynı MMIO ve DMA taşıyıcısını kullanıyor.
- C ve self-host QEMU konuğunda iki sektör (1024 bayt), konak FNV özeti,
  QMP BAR0 ve blok istatistikleri eşleşti. Aygıtsız konuk ve bölüm kapasitesi
  dışındaki istek açık hata verdi. Test diskinin SHA-256 özeti değişmedi.
- Test isteği LBA 17'den 18'e kaydırılınca iki derleyicide de checksum
  yanlış çıktı ve kapı kırmızı verdi.

## 13 — x86 açılış süresi

- PIT kanal 0 örnek aralığı 10 ms'den 4 ms'ye alındı. Örnek adedi ve
  çalışma zamanındaki 10 ms LAPIC hedefi korundu.
- APIC kapısında gerçek kesmeler, QMP ve zamanlayıcı sayacından doğrulandı.
  Dalga 26 kâhini ve 420 ms self-host konuk eşiği için
  `calistir_dalga27_acilis` eklendi. Karşılaştırmalı ölçüm teslim notunda.

## 14 — GOP açılış ekranı

- x86 UEFI açılışında ACPI, PCI, USB ve disk aşamaları görünür. Ölümcül
  hata yazısı ve kırmızı bölüm konsol kurulmasa bile GOP'ta kalır.
- C ve self-host gerçek OVMF/QEMU konuğunda QMP, aşama durumunu, ekran
  pikselini ve çalışan konuğun kalıcı ACPI hata mesajını doğruladı.
- Kırmızı bölüm boş çubuk rengine döndürülünce hata ekranı kâhini her iki
  derleyicide renk karşılaştırmasında kırmızı verdi.

## 15 — Kullanıcı kılavuzu

- ext2, kabuk dili, TCP, arayüz istatistikleri ve UDP sohbet bölümlerindeki
  sekiz örnek, beş gerçek QEMU kâhininin girdisine eşleniyor.
- Örnek denetimi, yardım doğrulamasını da yapan `calistir_bm_x86_belge15`
  kapısından çalışır. Sabotajda SATA bölüm numarasının kılavuzda tek taraflı
  değiştirilmesi denetimi kırmızıya döndürdü.

## Ek 1 — bul düzenli ifade

- `-E` ve `--regex`, stdlib düzenli ifade motorunu satır başına
  çağırır. Mevcut Türkçe `-i` ve sonuç sınırı kipi korunur.
- `PROGRAM15_TEK=bul make calistir_bm_x86_program15` C/self-host ile
  UTF-8 desen, eşleşme yok, geçersiz desen ve seçenek birleşimini doğruladı.

## Ek 2 — Düzenleyici satır numarası

- x86 düzenleyici `--satir` ve Ctrl+L ile numaralı görünüm, Esc ardından
  `:n` veya bir sayı ile satıra gitmeyi destekliyor.
- Mevcut düzenleyici kâhini numara sütununu ve imleç konumunu QMP
  ekranından ölçüyor. Geçersiz satırda imlecin yerinde kaldığını denetliyor.

## Ek 3 — ext2 sembolik bağlantılar

- Kısa ve veri bloğundaki hedefler destekleniyor. Göreli hedef bağlantının
  dizininden, mutlak hedef bağlı ext2 bölümünün kökünden çözülür.
- C/self-host QEMU turu dosya, dizin, göreli üst dizin ve uzun bağları geçti.
  Sallanan ve döngü oluşturan bağlar reddedildi.

## Ek 4 — ARM ping ve indir

- ARM seri kabuğunda DHCP ve DNS üzerinden ICMP ping ile HTTP indirme
  çalışıyor. HTTP için gövde sınırı 64 KiB, yönlendirme sınırı beş.
- C/self-host, gerçek ARP/ICMP pcap'i, yerel HTTP 200/302/404, sabit ve
  parçalı gövde kâhini, FAT32 dosya baytları ve 404 sonrası eksik dosya
  doğrulandı. Her iki konuğun telinde yalnız iki fiziksel ping görüldü.

ARM ek ağ kapısı, iki derleyicide aynı yerel Ethernet kâhini üzerinden
DHCP ve `dalga.test` DNS A sorgusunu da doğruladı.

## Açılış ölçümü ve bağımsız yeniden koşular

- Aynı ARM64 performans çekirdeklerinde (CPU 15–19) eski ve yeni x86
  self-host imajı dönüşümlü üçer kez koştu. Konuk medyanı 496,0 ms'den
  424,3 ms'ye, konak medyanı 639,1 ms'den 573,2 ms'ye indi.
- Son çekirdekle `taskset -c 15-19 make -f tests/drivers/Makefile.drivers
  calistir_dalga27_acilis` geçti. Beş örnekte konuk 395,1 ms, konak
  516,1 ms medyanı görüldü. Dalga 26 profil kâhini 65 örnek okudu.
- Kabuk TSC damgasından önce 250 ms ekleyen sabotajda konuk 641,1 ms
  medyanla eşiği geçtiği için kapı kırmızı.
- 05b takımında zaman aşımına giren TCP temel kapısı üç bağımsız
  `calistir_bm_x86_tcp_temel` tekrarında yeşil. Üçünde de aktif, pasif ve
  loopback 65536 bayt ile eşleşti.

## 16 — Teslim doğrulaması

`make test_tumu_olcum` ile alınan ara takım raporları:

| Nokta | Duvar süresi | Kapı | Sonuç |
|---|---:|---:|---|
| 5, ilk | 16 dk 54 sn | 240 | Çıkış 2. ext2 paritesi, kaynak eşlemesi ve birleşik ARM derlemesi düzeltildi |
| 5, tekrar | 37 dk 29 sn | 240 | Çıkış 2. TCP temel, SMP bellek, erken GOP ve USB çıkar/tak kırmızı |
| 10, ilk | 41 dk 20 sn | 221 | Çıkış 2. ARM ortak içe aktarma çakışması ve kapı eşlemesi düzeltildi |
| 10, tekrar | 47 dk 56 sn | 241 | Çıkış 2. ARM SMP/kilit/paralellik ve x86 PS/2 kesme/karma kapıları kırmızı |
| 15 | 41 dk 04 sn | 241 | Çıkış 2. ARM SMP/kilit, üretilen kapı haritaları ve FAT32 önkoşulu |

- Bölüm 5 tekrarında kırmızı olan dört kapı son kaynakla bağımsız
  komutlarda üçer kez yeniden çalıştırıldı. TCP, erken GOP, SMP
  bellek ve USB çıkar/tak tekrarlarının tamamı yeşil.
- Bölüm 15'te FAT32'nin C turunda disk ve QMP doğrulandı. Aynı hedefin
  self-host turu ilk derlemede `build/codegen` hazır olmadan başlamıştı.
  İki derleyicili kapı, derleyici bağımlılığı olan
  `calistir_dalga27_arm_fat32` hedefinden çalışıyor. Son koşuda C ve
  self-host için hem TCG hem KVM geçti. Kök kapının C koşumu korunuyor.
- Sürücü testi, kapı-yüzey haritası ve seçici yeşil. C uyumlu derleme
  taraması 40 dosyada sıfır uyarı buldu. T045 taraması 893 kaynakta
  sıfır alan gizliliği ihlali bildirdi.


Son kaynakla iki ardışık teslim takımı `make -j8 --output-sync=target
test_tumu_olcum` ile geçti. İkisinde de çıkış kodu 0 ve geçici test
dizini sayısı 0.

| Teslim takımı | Duvar süresi | Raporlanan kapı çalıştırması |
|---|---:|---:|
| 1 | 22 dk 16 sn | 241 |
| 2 | 22 dk 13 sn | 240 |

Çekişmesiz x86 karşılaştırmasında self-host konuk medyanı 462,9 ms'den
390,9 ms'ye indi. Konak medyanı 572,7 ms'den 491,0 ms'ye indi. Son
çekirdeğin ayrı 420 ms kapısı, CPU sabitlemeden, beş açılışın
395,8 ms konuk medyanıyla geçti. Son kılavuz dokuz örneği altı kâhine
eşledi. 81 yardım konusu, iki derleyicide gerçek QEMU çıktısıyla aynıydı.
