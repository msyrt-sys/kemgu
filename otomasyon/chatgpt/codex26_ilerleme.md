# Dalga 26 ilerleme

Çalışma `codex/dalga26` dalında Claude'un `61e2961b` görev commit'i üzerinden başladı.

## Bölüm 1 — Konuk içi örnekleme

- `profil baslat`, `profil durdur` ve `profil oku` x86 ve ARM kabuğunda çalışır. Zamanlayıcı, BSP'de kesilen adresi 4096 örnekle sınırlı bir tabloya kaydeder. `tools/kapi/profil_rapor.py` adresleri çekirdek ELF'inin işlev aralıklarına göre sayar.
- Kâhin C ve self-host konuklarda boş raporu, geçersiz durdurmayı ve kayıt açıkken rapor isteğini sınadı. x86'da 63'er örnek, ARM KVM'de 10 ve 11 örnek alındı. Dört koşumda da örnekler çekirdek işlevlerine eşleşti.
- x86'da RIP yerine CS, ARM'da ELR yerine SPSR okuyan sabotaj dört koşumda da tüm adresleri sembolsüz bıraktı ve kapı çıkış kodu 2 verdi.

## Bölüm 2 — 64 MiB TCP

- Taban profilinin %98,8'i kabuğun `hlt` sonrasındaki dönüş adresine düştü. Bu adres ağ işleme süresini değil, zamanlayıcı kesmesinin uyandırdığı beklemeyi gösterir. TCP yeni bir gönderim yayımladıktan sonra kabuk bir kez 500 µs içinde yeniden yoklar. İlerleme yoksa kesme bekler.
- C ve e1000 QEMU, üçer bağımsız aktarım. Taban 14,467 / 14,456 / 14,497 sn. Yeni yol 4,530 / 4,511 / 4,528 sn. Medyan süre %68,7 azaldı, aktarım hızı 4,424 → 14,133 MiB/s oldu. Self-host yeni yol 5,414 sn sürdü. 64 MiB tel SHA-256, paket sırası ve kaynak sayaçları her turda doğrulandı.
- Self-host ile aynı son kaynakta kısa yoklama kapalıyken 14,612 / 14,610 / 14,510 sn, açıkken 5,684 / 5,765 / 5,926 sn. Medyan süre %60,5 azaldı. Altı aktarımda aynı tel SHA-256 ve sabit kaynak sayaçları doğrulandı.
- Yalnız hazır grup bütçesi dolunca yeniden yoklayan iki ara deney 4,41–4,42 MiB/s verdi. Bu denemeler teslim edilen uygulamaya dahil edilmedi.
- Beklemeyi geri getiren C ikilisi aynı tel denetimlerinden geçti ve 14,485 sn ile 12,25 sn'lik süre kapısında kırmızı verdi.

İlk C aktarımının konuk PC örnekleri. Paylar her sütunun toplam örnek sayısına göre hesaplandı.

| İşlev | Taban, 1.937 örnek | Kısa yoklama, 942 örnek |
| --- | ---: | ---: |
| `kabuk` | 1.913 (%98,8) | 476 (%50,5) |
| `ag_aktarim_doldur` | 5 (%0,3) | 179 (%19,0) |
| `drivers.ag.bayt.ag_kopyala` | 3 (%0,2) | 65 (%6,9) |
| Diğer işlevler | 16 (%0,8) | 222 (%23,6) |

## Bölüm 3 — FAT32 ve kabuk kopyası

- x86 UEFI `cp`, 64 MiB'a kadar dosyalar için mevcut doğrudan FAT32 yolunu kullanır. QEMU USB kaynağından SATA hedefi oluşturuldu. Eş kaynak/hedef ve yazma izni reddi, çerçeve iadesi, bağımsız SHA-256 ve `fsck.fat` sınandı.
- Kopya için ayrılan çerçeveler `tekkez` ile bir kez iade edilir.
- C USB okuması tabanda 0,164 / 0,215 / 0,224 sn, yeni ikilide 0,257 / 0,233 / 0,163 sn sürdü. Profil kaydında girdi bekleyişi baskındı ve QEMU BOT izlemi iki ikilide de okumanın çoğunu 64 KiB istekler olarak gösterdi. Okumada %15 kazanım doğrulanmadı.
- C ile başarılı kabuk kopyaları 559,8 / 397,7 / 457,8 ms sürdü. Self-host kopyası 1298,6 ms sürdü. Taban ikilisi 64 MiB kopyalarını boyut sınırında reddetti. Süre farkı, aynı işlemin hızlanması olarak yorumlanamaz.

| Ölçüm | Örnek | `kabuk` | Diğer belirgin örnekler |
| --- | ---: | ---: | --- |
| Taban okuma | 268 | 176 (%65,7) | 52 `kullanici_main` (%19,4), 18 `ekran_kod` (%6,7) |
| Yeni okuma | 267 | 181 (%67,8) | 53 `kullanici_main` (%19,9), 9 `memset` (%3,4) |
| Taban kopya isteği, boyut hatası | 231 | 198 (%85,7) | 22 `ekran_kod` (%9,5) |
| Başarılı yeni kopya | 276 | 183 (%66,3) | 30 `ekran_kod` (%10,9), 18 `bd_msi_komut` (%6,5) |

Çekirdek ELF'iyle eşleşmeyen okuma PC'leri `buyuk.elf` içindeki `kullanici_main` sembolünde çözüldü. Kabuk girdisi ve çıktı çizimi profil penceresine dahil. 64 MiB USB aktarımının aygıt tarafındaki dağılımını QEMU BOT izlemi tamamlar.

## Bölüm 4 — PC açılış matrisi

- `pc` ve `q35`, QEMU `qemu64`, `Nehalem` ve `max` ile önyüklendi. QMP PCI kimliği, QMP CPU modeli, konuk CPUID raporu ve S5 çıkışı C ile self-host için altışar hücrede geçti.
- Nehalem hücresini qemu64 ile açan bozma iki derleyicide QMP model karşılaştırmasında kırmızı verdi.

## Bölüm 5 — NEC ve QEMU xHCI

- On iki hücreli QEMU USB kapısı her hücrede i8042 kapalıyken USB tuş vuruşunu ve USB dosyasını doğrular. C ve self-host için konuk çıktısı bağımsız FAT okuyucusuyla karşılaştırılır ve eksik dosya reddedilir.
- NEC hücresinde QMP ile USB bellek çıkarıldığında iki derleyicide klavye hâlâ çalıştı ve pozitif dosya denetimi konuk `usb bellek cikarildi` çıktısıyla kırmızı verdi.

## Bölüm 6 — NVMe kuyruk çiftleri

- x86, NVMe denetleyicisinden iki G/Ç çifti ister ve verilen çiftler arasında istek başına sıra değiştirir. Tek çift verilirse sürücü o çiftle çalışır. İki çift kendi SQ/CQ indislerini ve tamamlama fazını tutar.
- Gerçek QEMU qtest, C ve self-host ile derinlik 4, çift başına altışar tamamlama, faz dönüşü, tepe 1 etkin komut ve bağımsız disk baytları doğruladı. Ortak DMA veri alanı nedeniyle istekler sıralı işlenir. Tek çiftin üç mevcut host kapısı da geçti.
- İkinci çiftin kapı zilini birinci çifte yönlendiren sabotaj, her iki derleyicide yazma tamamlanma zaman aşımı verdi.

## Bölüm 7 — q35 ACPI güç denetimi

- 94.029 bayt DSDT ile iki derleyicide konuğun FADT üzerinden yeniden başlaması, ikinci kabuk istemi, sıralı tek QMP `guest-reset` ve `guest-shutdown` olayları ve QEMU çıkış kodu 0 doğrulandı.
- Yeniden başlatmada QEMU'yu kapatan senaryo iki derleyicide ikinci kabuk isteminde kırmızı verdi.

## Bölüm 8 — Tanı imajı

- `tani=1` ile açılan x86 USB imajı ikinci FAT32 bölümündeki `kayit/donanim.txt` dosyasına CPU, PCI, USB ve ACPI özetini yazar. C ve self-host imajlarının gerçek GOP çıktısı, QMP PCI envanteri ve FAT32 dosyası doğrulandı.
- Eski çekirdeği aynı tanı kipiyle açan sabotaj iki derleyicide yeni rapor yazım işaretinde kırmızı verdi.

## Bölüm 9 — ARM USB

- `make -f tests/drivers/Makefile.drivers calistir_dalga26_arm_usb` ARM deneme çekirdeğinde xHCI PCI BAR'ını kurdu. Her iki derleyicide QMP `x` basma ve bırakma olaylarının gerçek HID raporlarını, ayrıca bağımsız desenli 512 baytlık USB BOT okumasını doğruladı. Denetleyicisiz ve deposuz konuklar beklenen hatayı verdi. Yanlış LBA her iki derleyicide kapıyı düşürdü. Genel ARM kabuğuna klavye/VFS bağlama açık (C26-009).
- ECAM ve xHCI yazmaçları `yetki<MMIO>` ile, denetleyiciye verilen DMA penceresi `tekkez` ile açılır.

## Bölüm 10 — ARM RAMFB

- ARM, DTB'den QEMU fw_cfg'yi bulur. RAMFB varsa 640×400 XRGB8888 çerçeve tamponunu kurar ve PL011 kabuk çıktısını PSF16 glifleriyle ekrana yazar.
- DMA penceresi `tekkez` ile kurulumdan ekran durumuna devredilir.
- C ve self-host ile QEMU KVM'de Türkçe komut, çıktı ve istemin pikselleri bağımsız PSF modeliyle eşleşti. RAMFB'siz açılışta PL011 kabuğu geçti.
- Ön plan rengini değiştiren sabotaj iki derleyicide de piksel kâhininde kırmızı verdi.

## Bölüm 11 — Kaynak ömrü

- x86 QEMU kâhini gerçek süreç, FAT32 ve 127.0.0.1 TCP işlemlerini çalıştırır. QMP üzerinden canlı heap'i, boş çerçeveyi, süreç ve soket tablolarını karşılaştırır.
- C ile 1.000 süreç 95,79 sn'de tamamlandı. Canlı heap 131.168 bayt arttı. On FAT32 çevrimi +3.935.040 bayt verdi. Kesin eşitlik kapısı iki durumda da kırmızı. x86 C konuğunda 1.000 TCP bağlantısı 610,18 sn'de tamamlandı. Canlı heap 1.473.920 baytta, boş çerçeve 45.395'te ve üç tablo sıfırda kaldı. FAT32 denetimi geçti.
- x86 self-host süreçleri 78,56 sn'de tamamladı. Canlı heap 196.816 bayt arttı. 1.000 TCP bağlantısı 610,92 sn'de tamamlandı, heap 1.736.352 baytta ve boş çerçeve 45.290'da sabit kaldı. 1.000 FAT32 döngüsü denemesi C'de 67 işlemden sonra hata verdi, self-host'ta tahsis paniğiyle kesildi.
- `make -f tests/drivers/Makefile.drivers calistir_dalga26_arm_omur` iki ARM derleyicisiyle 1.000 EL0 bağlamı kurup topladı. Canlı heap C'de 1.175.040, self-host'ta 1.306.272 baytta, boş çerçeve 256'da, süreç tablosu sıfırda kaldı. `DALGA26_ARM_OMUR=dosya` ile FAT32 testinde C 251 turda, self-host 232 turda kırmızı verdi.
- ARM TCP akışları bir ağ bağlamının veri halkalarını paylaşır. `DALGA26_ARM_OMUR=tcp` koşumunda iki derleyicide 1.000 bağlantı ve bir ısınma bağlantısı için ayrı SYN ve FIN yerel tel kaydında görüldü. Konak eşi `127.0.0.1` üzerinde karşılıklı baytları onayladı. Canlı heap C'de 1.175.040, self-host'ta 1.371.888 baytta, boş çerçeve 256'da, süreç ve etkin TCP sayaçları sıfırda kaldı. Her bağlantıya ayrı dizi ayıran sürümde iki derleyicide de canlı heap yaklaşık 8,7 MB büyüdü.

## Bölüm 12 — Karışık yük

- `tests/drivers/karisik.ks` süreç, FAT32 ve yerel TCP işlemlerini beşer kez çalıştırır. QMP sayaçları ve FAT32 bütünlüğü her koşum sonunda ölçülür.
- Kısaltılmış biçimde C 32,31 sn, self-host 26,29 sn çalıştı. İkisinde üç ölçüm turu, temiz FAT32, sabit boş çerçeve ve kapanmış süreç/soket tabloları doğrulandı. Canlı heap C'de 3.572.608 → 9.671.920, self-host'ta 3.769.456 → 9.606.432 bayt oldu.
- Bitirme işaretini değiştiren betik iki derleyicide kırmızı verdi. 30 dakikalık deneme iki derleyicide kırmızı. Dosya alt komutu C konuğunda 21 ile çıktı, self-host konuğu bellek tahsis paniğine düştü (C26-012).

## Bölüm 13 — Dosyalar

- İki dizinle açılan `dosyalar` iki panel gösterir. Tab odağı değiştirir. F5 ve F6 karşı panele onayla kopyalar veya taşır. Delete onayla siler.
- C ve self-host ile QEMU GOP ekranı, iptal ve onay akışı, bağımsız dosya içeriği ve FAT32 bütünlüğü geçti. F5'i taşıma işlemine çeviren sabotaj iki derleyicide de piksel karşılaştırmasında kırmızı verdi.

## Bölüm 14 — Hesap

- `hesap <ifade>` parantez, işlem önceliği ve üç basamaklı sabit noktalı ondalık hesaplama yapar. `hesap gecmis` FAT32'deki başarılı işlemleri gösterir. Var olan süreç yükü için argümansız ve `uzun` çağrıları korunur.
- C ve self-host gerçek konuklarında pozitif ve negatif ondalık, sıfıra bölme, hassasiyet reddi ve kalıcı geçmiş geçti. Girdiyi sabit ifadeye çeviren sabotaj iki derleyicide kırmızı verdi.

## Bölüm 15 — Saat

- `baslat saat geri 2` kesme tıklarına göre geri sayar. `baslat saat alarm 09:42:18` RTC hedefinde uyarı verir. Saat biçimi ve aralıkları denetlenir.
- C ve self-host QEMU'da geçersiz saat, geri sayımın süresi ve alarm anındaki QMP RTC doğrulandı. Geri sayım beklemesini kaldıran sabotaj iki derleyicide süre kapısında kırmızı verdi.

## Bölüm 16 — Yerel HTTP paket deposu

- Aynı QEMU konuğunda `sunucu` ile `127.0.0.1:18080` deposu kuruldu. C ve self-host `paket` ELF'i bildirimi okuyup doğru paketi kurdu, çalıştırma sonucu 42 verdi ve bozuk paketi SHA-256 uyuşmazlığıyla reddetti.
- Konak FAT32 okuyucusu kurulan ELF baytlarını, dosya yokluğunu ve geçici dosya temizliğini doğruladı. PCAP yerel HTTP'nin Ethernet hattına çıkmadığını gösterdi. SHA-256 karşılaştırması kaldırıldığında iki derleyicide de bozuk paket kuruldu ve kapı kırmızı verdi.

## Bölüm 17 — Kılavuzlar

- Kullanıcı kılavuzu, gerçek donanım kılavuzu ve karışık yük koşumuna iki panelli dosyalar, ondalık hesap, alarm, yerel paket deposu, profil, tanı dosyası ve QEMU kapıları eklendi. Uygulama ve sanal donanım örnekleri ilgili hedefli kapılarda çalıştırıldı.

## Bölüm 18 — Teslim doğrulaması

- Sabotaj envanteri işlendi. Sürücü host hedefi geçti. Derleyici uyarı kapısı 40 dosyada 0 uyarı, D-926 denetimi 880 dosyada 0 T045 bildirdi.
- Bölüm 5 ara takımı 241 kapı, çıkış 0, 32 dk 39 sn. Çekişmeli x86 açılış ölçümü sessizlik bekledikten sonra geçti. Bölüm 10 ara takımı 241 kapı, çıkış 0, 21 dk 54 sn. Bölüm 15 ara takımı 241 kapı, çıkış 0, 19 dk 26 sn. Üç koşumda da yeni geçici dizin kalmadı.
- Bare-metal parite kapısı ayrı ARM USB yürütücü dosyasını sınıflandırılmamış buldu. Yürütücüyü genel ARM birimine almak kapı haritasını değiştirdi. `virt`e özgü yürütücü onu kullanan USB deneme çekirdeğine alındı. Parite 42/42, kapı yüzeyi 1.665 `.kem` dosyası ve kapı seçici doğrulandı. Son iki tam takım bu düzenle yeniden başlatıldı.
- Yeniden koşulan tam takımda self-host HTTP kapısında yerel eşin sekiz isteğinden biri QEMU Ethernet kaydına ulaşmadan bağlantı sıfırlandı. Kapı, her kısmi isteğin telde görüldüğünü denetledikten sonra bir sonrakini açacak şekilde düzenlendi. Yedi açık kısmi istek ile sekizinci isteğin tamamlanması hâlâ doğrulanıyor.
- HTTP kapısı ilk biçimiyle tek başına üç kez, tel doğrulaması eklendikten sonra üç kez daha geçti. Son iki tam takımda da C ve self-host HTTP kapıları geçti.
- `5018e977` üzerinde `make -j10 --output-sync=target test_tumu_olcum` ardışık iki kez geçti. İlk koşum 18 dk 31 sn, ikinci 18 dk 30 sn. Her koşum 240 kapı, çıkış 0 ve 0 yeni geçici dizin. C uyarı denetimi 40 dosyada 0 uyarı verdi. D-926 denetimi 882 dosyada 0 T045 ve 261 ayrı `--check` tanısı bildirdi. Kök `make lint` hedefi bulunmuyor.

## Ek 1 — Kabuk geçmişi

- x86 `geçmiş` ve `!n` komutları iki derleyicide QEMU klavye ve bağımsız FAT32 geçmiş dosyasıyla doğrulandı. Sıra dışı numara ve harfli tekrar isteği reddedildi. Önceki iki ikili yeni komutu tanımadı ve kapı kırmızı verdi.

## Ek 2 — ARM ekran ölçeği

- `ekran olcek 1|2` ARM RAMFB konsolunda yazıyı seçilen ölçekle çizer. C ve self-host 1× ve 2× piksel denetimlerini geçti. Hatalı ölçek ve RAMFB bulunmayan konuk sınandı. Ölçeği 1'e sabitleyen değişiklik iki derleyicide kırmızı verdi.

## Ek 3 — Ping istatistikleri

- `ping 127.0.0.1 5 0 1000` çıktısındaki beş RTT örneğinden min, ortalama ve maks konakta bağımsız yeniden hesaplandı. Her iki konuk sonuçları doğruladı ve sıfır istek düşürüldü. Ortalamanın yerine toplam yazıldığında iki derleyiciyle karşılaştırma kırmızı verdi.

## Ek 4 — ARM açılış süresi

- `make -f tests/drivers/Makefile.drivers calistir_dalga26_arm_acilis` QEMU açılışından ilk seri kabuk istemine kadar geçen süreyi ölçer. Üç bağımsız KVM açılışında C 212,7 / 213,2 / 212,9 ms, self-host 231,4 / 223,5 / 223,4 ms. Son kaynakta ölçülen medyanlar 203,1 ve 212,8 ms. QMP çalışan konuğu doğrular. Eşik 1 ms'ye çekilince iki derleyicide kapı kırmızı verdi.
