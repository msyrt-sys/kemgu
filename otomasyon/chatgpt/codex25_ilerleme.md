# Dalga 25 ilerleme

Çalışma `codex/dalga25` dalında `61980a12` görev commit'i üzerinden başladı.

## Bölüm 1 — TCP halkaları

- VirtIO TX uygun indeksini grup başına yayımlar. RX, tamamlanma
  indeksini ve DMA bariyerini grup başına okur. Intel TX, tampon
  adresini hesaplar ve bağlantı durumunu TCP grubu başına yoklar.
- C, önce/sonra üçer 64 MiB tur, x86 QEMU TCG. e1000
  4,427 / 4,428 / 4,416 → 4,421 / 4,419 / 4,417 MiB/s.
  VirtIO 4,246 / 4,249 / 4,246 → 4,256 / 4,288 / 4,246 MiB/s.
  e1000 hız artışı ölçülmedi.
- Self-host koşumları e1000 4,416 ve VirtIO 4,256 MiB/s.
  Her turda SHA-256 ve tel sırası doğrulandı. Her paketten sonra
  bildirim yapan sabotaj C ve self-host ile `toplu TX` denetiminde
  kırmızı verdi.

## Bölüm 2 — Büyük FAT32 okuması

- 64 MiB okuma yolunda tam FAT tahsisi yerine en çok 64 KiB FAT penceresi kullanılıyor. Ardışık veri kümeleri aynı blok planında kalıyor.
- USB QEMU'da C ve self-host için bayt karşılaştırması ve disk SHA-256 kapısı geçti. C okuma tabanı 0,225 sn; pencere ile 0,173 ve 0,226 sn ölçüldü. Kalıcı bir süre iyileşmesi doğrulanmadı.
- Son FAT girdisini kendisine bağlayan negatif imaj senaryosu eklendi.

## Bölüm 3 — Açılış ve dosya komutu ölçümü

- FAT dizin kopyası için kapasite baştan ayrıldı. Tek, tam hizalı bir veri parçası yeniden kopyalanmadan döndürülüyor.
- C, taban → sonraki QEMU örneği. Açılış 3471,7 → 3668,5 ms. ls 21,280 → 11,981 ms; cat 19,914 → 20,688 ms; cp 21,189 → 22,167 ms. Komut ölçümü QMP Enter yolunu içerir. Açılış, cat ve cp hızlanması doğrulanmadı.

## Bölüm 4 — Derin dosya yolları

- Kabuk satır sınırı 1024 Unicode kod noktası. Geçmiş, 64 KiB içinde kalan en yeni komutları koruyor.
- C ve self-host QEMU'da dokuz dizin, 255 baytlık ad, 256 bayt reddi ve göreli yol gezintisi geçti. Python FAT okuyucusu ve fsck.fat doğruladı. mtools konakta yok.

## Bölüm 5 — Taşıma ve kopyalama ilerlemesi

- mv için mevcut bir hedef dizini seçilebilir. cp -r --ilerleme, başarılı her adımın sayacını gösterir.
- C ve self-host QEMU'da iki dizin arasında taşıma, var olan hedefi koruma, kaynak ve kopya içeriği ile FAT bütünlüğü geçti.

## Bölüm 6 — FAT32 zaman damgası

- ls -l dosya boyunu ve değiştirme damgasını gösterir. RTC ve ham FAT dizin alanları x86 C/self-host QEMU'da karşılaştırıldı. mdir konakta yok.

## Bölüm 7 — Hub arkasında ortam değişimi

- Yeni aygıt bağlandığında dosya görünümünün nesli ilerler. İki seviyeli QEMU hub kâhini aynı porta farklı USB disk takar, eski dosyanın dönmediğini, kardeş klavyenin çalıştığını ve ortamın değişmediğini denetler.

## Bölüm 8 — USB tekerleği

- x86 kabuğu USB fare raporlarını bekleme sırasında işler. Dikey tekerlek üç satır kaydırır ve gerçek GOP kareleri ile doğrulanır. Yatay HID kaydırma açık.

## Bölüm 9 — Konsol geçmişinde arama

- konsol ara en yeni eşleşmeyi ekranın üstüne taşır. Boş, bulunamayan ve halka tarafından atılmış girdiler sınanır. Gerçek QEMU ekranı bağımsız PSF modeliyle karşılaştırılır.

## Bölüm 10 — Klavye düzeni

- klavye tr|us fiziksel düzeni seçer. /ev/.kabukrc içine yazılan komut yeni açılışta çalışır. Aynı USB tuşunun iki düzende farklı karakter üretmesi QEMU ile denetlendi.

## Bölüm 11 — Çözünürlük

- UEFI'nin etkin GOP kipini ve kullanılabilir QEMU BGA seçeneklerini gösterir. C ve self-host, 800×600'den 1024×768'e geçişi QMP screendump ile doğruladı. Tam firmware kip listesi açık.

## Bölüm 12 — Yerel DNS önbelleği

- ag dns, ag dns temizle ve ad sorgusu komutları eklendi. C/self-host gerçek QEMU eşinde PCAP, önbellek isabetini ve temizleme sonrası yeni sorguyu doğruladı.

## Bölüm 13 — HTTP listesi ve MIME

- Dizin satırları sıralı, Content-Type uzantıdan seçiliyor. C/self-host yerel curl kâhini sıra, HTML, metin, ikili gövde ve 403/404 kapılarını geçti.

## Bölüm 14 — İki konuk arasında aktarım

- aktar ver ve aktar al kabuktan HTTP aktarımı başlatır. QEMU Unix soket hattı senaryosu dosyayı ve bağımsız FAT içeriğini iki derleyicide karşılaştırdı. Alıcıyı devre dışı bırakan sabotaj iki derleyicide yakalandı.

## Bölüm 15 — ARM SMP

- Dört ARM KVM vCPU'da dört eşzamanlı EL0 bağlamı iki derleyiciyle QMP'den görüldü. Çıkış kodları sıfır ve disk doğrulaması geçti. İş çalmayı kapatan sabotaj iki derleyicide yakalandı. top paritesi açık.

## Bölüm 16 — ARM ağ envanteri

- Seri kabuk virtio-mmio aygıtının MAC adresini ag arayuzler ile gösteriyor. C/self-host ARM KVM'de ag aktarımının tel ve disk kâhini geçti. Konuğun gösterdiği MAC'i değiştiren sabotaj iki derleyicide yakalandı. USB ve çapraz mimari komut eşliği açık.

## Bölüm 17 — Kullanıcı kılavuzu

- Dosya yolları, zaman damgaları, klavye, kaydırma, çözünürlük, DNS ve HTTP örnekleri ilgili QEMU kapılarıyla eşlendi.

## Bölüm 18 — Teslim doğrulaması

- Dalga kapıları, bozma koşucusu ve derleyici bulgusu kaydedildi. Son iki ölçümlü tam takım 240'ar kapı, çıkış 0 ve sıfır yeni geçici dizin ile tamamlandı. Ara takım ve son koşum kayıtları bulgular dosyasında.

## Ek 1 — Takma adlar

- takma ad=komut, listeleme ve .kabukrc üzerinden açılışta yükleme. C/self-host QEMU yeniden açılış kapısı geçti. Çözümlemeyi kapatan sabotaj iki derleyicide yakalandı.

## Ek 2 — Düzenleyici renklendirmesi

- .kem dosyalarında KEMGU anahtar kelimeleri renkli. Bayt aralığı testi ve QEMU ekran rengi C/self-host ile geçti. Rengi değiştiren sabotaj iki derleyicide yakalandı.

## Ek 3 — İçerik arama sınırı

- bul --sinir N, birden fazla dosyada toplam N eşleşme yazdıktan sonra okumayı bırakır. Sıfır ve geçersiz sayı reddedilir. Sınırda fazla dosya okutan sabotaj iki derleyicide yakalandı.

## Ek 4 — Açılış çizimi

- Aygıt arka planı doldurduğunda boş konsol satırları ikinci kez çizilmiyor. Altı eşli çekişmesiz self-host koşumunda konak medyanı 566,7 → 570,0 ms ve konuk medyanı 460,9 → 459,0 ms oldu. Açılış kazanımı doğrulanmadı.

## Hedefli doğrulama sonuçları

- TCP kayıp/sıra ve toplu ACK kapıları iki derleyicide geçti. 64 MiB FAT32 akışı, zincir sonu döngüsü, uzun yol, taşıma, RTC oluşturma/değiştirme tarihleri ve USB ortam değişimi iki derleyicide geçti.
- QEMU ekran kâhini USB kaydırma, arama, kip, klavye, takma ad ve düzenleyici rengini C/self-host ile doğruladı. Bul sınırı için iki ayrı dosya ve geçersiz sınır sınandı.
- Yerel iki x86 konukta 4099 bayt HTTP aktarımı ve FAT32 karşılaştırması iki derleyicide geçti. Aynı kapıda x86–ARM 1 MiB SHA-256, iki yönlü aktarım ve ARP zaman aşımı doğrulandı.
- ChatGPT köprüsü 175/175, sürücü test hedefi yeşil. Derleyici uyarı denetimi 40 dosyada sıfır uyarı, T045 taraması 879 dosyada sıfır alan erişimi ihlali verdi.
- Ara takımda aralıklı kırmızı veren beş kapının tekil tekrarları 15/15 geçti. Son iki tam takım aynı 240 kapıyı çalıştırdı.
