# Dalga 36 ilerleme kaydı

Dal `codex/dalga36`, başlangıç `545216b9`. Ağ testleri QEMU user ağı ve
loopback ile sınırlı. Kök Makefile için mevcut sürücü alt makefile'ı kullanılır.

## 1. UEFI seri konsolu

- EFI giriş, ayar, devir ve devir sonrası işaretleri 16550'ye yazılır.
  `/KEMGU/AYAR.TXT` port ve hız ayarını alır. GOP yoksa çekirdek seri
  kabuğa devam eder. Yok UART, karalama yazmacında elenir.
- Konsol UTF-8, ANSI satır düzenleme ve Ctrl+C ile boşta komut iptalini
  destekler. Panik yolu günlüğün son tam satırlarını seri porta döker.
- C ve öz derleyiciyle OVMF COM1, GOP'suz COM2, geçersiz ESP ayarı,
  COM yokken QMP bellek gözlemi geçti. Her seri açılış ve etkileşim
  3,23–3,73 sn sürdü. `seri_tus_test.kem` iki derleyicide geçti.
- Sabotajda sol ok sağ oka yönlendirildi. C ve öz derlemede çalışma
  kodu 2, kaynak geri alındıktan sonra kapı yeşil.
- Kayıtlar `build/dalga36/{c,self}-*.log` ve
  `build/dalga36/seri-sabotaj-iki.log`.
- Panik, istisna, T045 ve derleme ölçümü geçti. Öz derleyici kabuk
  `--llvm` tepesi 222.800 KiB. Kayıt `build/dalga36/bolum1-regresyon.log`.

## 2. Konak seri koşucusu

- `tools/donanim/seri_kosucu.py` ham 8N1, süreli okuma/yazma,
  bölünmüş işaretler, zaman damgalı ve baytları koruyan günlük sunar.
- QEMU PTY üzerinden Türkçe `echo`, FAT okuma ve bulunamadı, yerel
  DHCP, kullanıcı ELF'si ve panik/HLT iki derleyiciyle geçti. Kâhin
  `--hedef pty:/dev/pts/N` ile çalışan konuğa da bağlanabilir.
- İki derleyicide panik metninden bitiş işareti çıkarılınca kâhin
  tam bayt karşılaştırmasında kırmızı verdi. Olumsuz PTY yolu ve
  gelmeyen işaret zaman aşımı ölçüldü.
- Kayıtlar `build/dalga36/pty.log` ve `build/dalga36/pty-sabotaj.log`.

## 3. UEFI PXE ve HTTP Boot

- Alt makefile'daki `ag_acilis_imaj` ağdan yüklenebilen `BOOTX64.EFI`
  ile ayrı ELF dosyasını üretiyor. EFI uygulaması iki açılış yolunda
  aynı ELF sınır ve başlık denetimlerini kullanıyor.
- C ve öz derleyiciyle sınırlı QEMU user ağı üzerinde PXE ve HTTP
  Boot seri kabuğa ulaştı. Ölçülen açılışlar PXE 7,35–7,45 sn,
  HTTP 11,29–12,34 sn. Her iki taşıma bozuk ELF başlığını reddetti.
- Konak TFTP ve HTTP okumaları SHA-256 ile doğrulandı. TFTP ilk onay
  kaybında aynı bloğu tekrarladı. İki protokol dizin dışı yolu reddetti.
- Yalıtılmış EFI derleme girdisinde ELF sihir denetimi kaldırılınca
  iki bozuk imaj da kabuğa ulaştı. Negatif kapının EFI hata işareti
  yerini açılış işaretine bıraktı.
- Kayıtlar `build/dalga36/ag-acilis.log`, `build/dalga36/ag-make.log`
  ve `build/dalga36/ag-sabotaj-{c,self}.log`.

## 4. Donanım raporu

- `donanim rapor` PCI kimlikleri, kesmeler ve BAR'lar, USB ağaç ayrıntıları,
  ACPI OEM, firmware GOP/SMBIOS ve CPUID ailesi/modelini bildirir.
  `donanim rapor usb` 112 satırlık seri raporu USB FAT32'ye aynı baytlarla
  yazdı. USB yokken raporu verip hata döndü.
- İki derleyicide QMP PCI kimlikleri ve BAR boyları karşılaştırıldı.
  QEMU SMBIOS değerleri, GOP ve USB ayrıntıları doğrulandı. Raporun
  PCI, USB uçları, SMBIOS, GOP ve CPUID satırları iki derleyicide eşit.
- PCI sınıfı sıfırlandığında iki QEMU kâhini NVMe sürücü adının
  eksikliğini yakaladı. PCI sınıflandırma birim kapısı ve lint geçti.
- Rapor mevcut kesim 0 PCI tarayıcısını kullanıyor. Kayıtlar
  `build/dalga36/donanim-son.log` ve `build/dalga36/rapor-sabotaj/`.

## 5. ACPI kapanış ve yeniden başlatma

- ACPI Reclaim/NVS aralıkları bitişik firmware tanımları üzerinden
  doğrulanır. 4 GiB üstündeki sayfalar çekirdeğin adres tablosuna
  eklenir. FADT'nin bildirdiği DSDT için mevcut Reserved desteği korunur.
- `yeniden` sırasıyla FADT, CF9 ve 8042 yollarını kullanabilir. C ve
  öz derleyiciyle seri koşucu ikinci EFI işaretini ve kabuğu bekledi.
  Gerçek QMP `guest-reset` ve `guest-shutdown` olayları elde edildi.
- Ayrı çekirdek girdilerinde FADT reset adresi sıfırlandığında CF9
  iki derleyicide de yeniden başlattı. Gerileme kapısı 8042 ve üçlü
  hata yolunu, DSDT kapısı 94.029 baytlık QEMU tablosunu doğruladı.
- S5 çağrısı kaldırılınca iki QMP kâhini 10 sn sonunda konuğu
  `running` gördü ve kırmızı verdi. Lint geçti. Kayıtlar
  `build/dalga36/guc.log`, `build/dalga36/guc-regresyon.log` ve
  `build/dalga36/guc-senaryo/`.

## Ara tam takım 5

- İlk `make -k -j10 --output-sync=target test_tumu_olcum` koşumu
  `85d8df35` üzerinde 19 dk 35 sn, 237/241 kapı ve `rc=2`.
- İki kapsam haritası üreteçleriyle güncellendi. Bellek kâhini, PE
  başlığından hesaplanan 6 EFI sayfasıyla aynı 53.137 sayfalık
  toplamı iki derleyicide yeniden doğruladı. Panik günlüğü, yeni
  panik iletisini içine almadan donduruldu. SMP kâhini iki derleyicide
  de tek panik iletisini ve durmuş işlemcileri doğruladı.
- İlk koşum kayıtları `build/dalga36/ara-takim-5-{rapor.txt,zaman.tsv}`.
- Düzeltmelerle aynı komut `03552ee6` üzerinde 19 dk 59 sn,
  240/240 ölçülen kapı ve `rc=0` verdi. Disk denetimi sıfır geçici
  dizin ve sıfır yeni kalıntı bildirdi.
- İlk koşumun zaman kaydında bulunan ARM `calistir_uart_merhaba_bare_metal`
  ikinci kayıtta görünmedi. Hedef ayrıca çalıştırıldı ve `rc=0` verdi.
  `calistir_bm_x86_belge15` 154,786 sn / 142 sn süre bütçesi uyarısı
  verdi, kapı geçti.
- Kayıtlar `build/dalga36/ara-takim-5-tekrar-{rapor.txt,zaman.tsv}` ve
  `build/dalga36/ara-takim-5-uart.log`.

## 6. Intel kablolu ağ

- Yerel Linux sürücü alias'ları ile PCI adlarından 43 I217/I218/I219
  kimliği e1000e, 7 I210/I211 kimliği igb ile eşleştirildi. `ag phy`
  MAC taşıyıcısı, hız, çift yön ve PHY BMSR durumunu raporlar.
- QEMU e1000e ve igb, iki derleyicide 1.000 Mbps tam çift yön ve PHY
  taşıyıcısı bildirdi. DHCP'den sonra loopback HTTP'deki 1.792 bayt
  FAT32'ye birebir indi. Fiziksel Intel modelleri için doğrulama açık.
- Sabotajda gigabit durumu 100 Mbps'e çevrildi. İki derleyicide de
  birim test `exit=9` verdi. Üretim kaynağı geri alınınca test geçti.
  Kayıtlar `build/dalga36/intel.log`, `build/dalga36/intel-sabotaj.log`.

## 7. DHCP yenileme ve taşıyıcı

- T1 atlanırsa doğrudan T2 yeni işlem kimliği kullanır. Geçersiz
  kiralık IPv4 adresleri elenir. ACK DNS sunucularını değiştirirse
  DNS önbelleği düşürülür.
- QEMU user ağında `set_link` ile e1000e ve igb taşıyıcıları iki
  derleyiciyle kesildi ve geri getirildi. İki DORA işlemi pcap'te
  farklı kimlikler taşıdı ve yerel HTTP yeniden çalıştı.
- Ayrı QEMU eşi 8 sn kira, tekil T1 isteği, yeni DNS ve `rota`
  çıktısındaki varsayılan geçidi iki derleyiciyle doğruladı.
- T2 kimliğini değiştirmeyen sabotaj iki derleyicide `exit=12` verdi.
  Kayıtlar `build/dalga36/dhcp.log`, `build/dalga36/dhcp-kisa.log` ve
  `build/dalga36/dhcp-sabotaj.log`.

## 8. VT100 ve ANSI öykünücüsü

- CSI silme, 16/256/24 bit SGR, ters renk, DECSTBM, 1049 alternatif
  ekran, imleç kaydet/yükle, sekme, bölünmüş UTF-8 ve OSC başlıklar
  bağımsız ızgara modülünde işlendi.
- İki derleyicinin oynattığı tam ekran kaydı `tmux capture-pane` ve
  sekiz satırlık bağımsız beklenen ızgarayla aynı. Eski VT, sınır ve
  bulanık testleri geçti.
- Sabotajda kısıtlı bölge yerine tüm ekran kaydırıldı. İki derleyicide
  sabit başlık satırı kayboldu. Kayıtlar `build/dalga36/vt-son.log`
  ve `build/dalga36/vt-sabotaj.log`.

## 9. Masaüstü terminali

- Her terminal penceresi çocuk sürecin çıktısını ANSI ve UTF-8 olarak işler,
  1.000 satırlık geçmişi saklar, kaydırır ve `ls /diskler` dizinlerini renkli
  gösterir. Fare seçimi orta düğmede birincil seçimi, Ctrl+Shift+C/V ise
  klavye panosunu kullanır.
- İki derleyicide GOP piksel kâhini renkli listeyi, seçimi, iki yapıştırma
  yolunu ve 1.002 satırlık bir çıktıdan sonra Page Up/Down hareketini
  doğruladı. Ayrıca bağımsız birim kâhini 1.000 arşiv satırının tamamını ölçtü.
- Sabotajda masaüstü glifleri tek renge zorlandı. Her iki derleyicide
  `usb0p2/` camgöbeği piksel karşılaştırması düştü. Kayıtlar
  `build/dalga36/masaustu-son-5.log` ve `build/dalga36/masa-9-sabotaj-*.log`.

## 10. Terminal klavyesi

- PS/2 ve USB HID'nin ortak Türkçe Q olayları çocuk sürecin standart
  girdisine UTF-8, Ctrl denetim baytları ve standart VT kaçışları olarak
  iletilir. Girdi borusu dolduğunda masaüstü olay döngüsü çalışmaya devam eder.
- İki derleyici ve iki QEMU klavyesi, QMP ile üretilen Türkçe harfler,
  AltGr, Ctrl+C/D/Z/L, oklar, Home/End, Page Up/Down, F1–F12 ve diğer
  temel tuşların 112 baytını GOP ızgarasında doğruladı. Pano ve geçmiş
  kapısı da değişiklikten sonra iki derleyicide geçti.
- Sabotajda küçük harflerin denetim baytı bir arttırıldı. İki derleyicide
  Ctrl+C için beklenen `03` karşılaştırması düştü. Kayıtlar
  `build/dalga36/tus-2.log`, `build/dalga36/tus-sabotaj.log` ve
  `build/dalga36/tus-terminal-regresyon.log`.

## Ara tam takım 10

- `make -k -j10 --output-sync=target test_tumu_olcum` (`72cbdd71`),
  ilk tur 19 dk 53 sn. 240 kapı geçti. Ölçümlü hedef `rc=2` döndü,
  çünkü disk denetimi başlangıçta bulunan yedi geçici dizini de saydı.
  Dizinler `build/dalga36/ara-takim-10-tani/` altına arşivlendi.
- Aynı commit ve komutla tekrar 19 dk 28 sn, `rc=0`. 240 ölçümlü kapı
  geçti. Geçici dizin sayısı başta ve sonda sıfır. T045 ve derleme
  belleği kapısı geçti. `calistir_bm_x86_belge15` 155,577 sn ile
  142 sn rapor bütçesini aştı ve davranış kapısı geçti.
- Kayıtlar `build/dalga36/ara-takim-10{,-tekrar}-{rapor.txt,zaman.tsv}`.

## 11. Var olan şifreleme vektörleri

- `calistir_dalga36_kripto`, x86 bare-metal QEMU çıktısını Python
  `hashlib`, `hmac` ve yerel `cryptography` ile karşılaştırır. FIPS
  SHA-256, RFC 4231 yedi HMAC-SHA256 girdisi, dolgu sınırlarında rastgele
  veriler ve ChaCha20 QR/blok/iki blok şifreleme/tek kullanımlık anahtar
  çalıştı. Son ölçüm C ve özde 35/37. C36-002/003 sapmaları iki derleyicinin
  ayrı günlükleriyle kaydedildi. Uyum kipi `--siki` iki turda da
  `rc=1` verdi.
- Standart x86 çekirdek bayrakları C ve özün LFENCE intrinsic'i ile
  çakıştı (C36-004). Ayrı konuk kapısı aynı LFENCE'i vektör yazmacı
  kullanmadan üretti. Mevcut stdlib dosyaları değiştirilmedi.
- Sabotajda ChaCha başlangıç sabitinin bir biti değişti. İki derleyicide
  RFC blok, şifreleme ve tek kullanımlık anahtar karşılaştırmaları düştü.
  Kayıtlar `build/dalga36/kripto-12-kapi.log` ve
  `build/dalga36/kripto-11-sab-*.log`.

## 12. SHA-512, HMAC-SHA512 ve HKDF-SHA256

- SHA-512 ve HMAC-SHA512 yeni modülde. RFC 5869 için ayrı HKDF arayüzü
  mevcut HMAC-SHA256'yı çağırır ve 8.160 bayt sınırını denetler.
- `calistir_stdlib_check` geçti. İki x86 çekirdek turunda 27/27 vektör
  geçti. FIPS ve RFC girdileri, SHA dolgusunun blok sınırı, 128 bayt
  HMAC anahtarı, üç HKDF vektörü, 255 blok ve sınır retleri ölçüldü.
- SHA-512 başlangıç sabitinin bir bitini değiştiren sabotaj iki
  derleyicide SHA-512 ve HMAC karşılaştırmalarını düşürdü. İlk Poly1305
  clamp sapması kâhindeki işaretli bayt genişletmesine indirildi
  (C36-005). Biçimlendirme açıkça sekiz bit kullandığında clamp iki
  derleyicide aynı. Eski HKDF XOR iskeleti C36-006 olarak ölçüldü.
- Kayıtlar `build/dalga36/kripto-12-kapi.log`,
  `build/dalga36/kripto-12-sab-*.log` ve `build/dalga36/kripto-12-eski-*.log`.

## 13. X25519 ve Ed25519

- RFC 7748 Montgomery merdiveni ve RFC 8032 Ed25519 açık anahtar,
  imza, doğrulama yeni kripto dosyalarında. Gizli skalerler ve ara
  alan değerleri `sabitsüre` tipinde. Merdiven sabit sayıda tur ve
  maskeli değişim kullanır. X25519 sıfır ortak sırrı, Ed25519 değişmiş
  iletiyi, kanonik olmayan skaler, geçersiz anahtar ve eksik imzayı reddeder.
- x86 QEMU'da C ve öz 25/25. ARM64 QEMU KVM'de iki derleyici 26/26,
  RFC 7748 1.000. tur `684cf59ba83309552800ef566f2f4d3c1c3887c49360e3875f2eb94d99532c51`.
  x86 TCG uzun turunun ilk 420 sn denemeleri süre sınırına ulaştı.
  `calistir_stdlib_check` geçti.
- X25519 eğri sabitini bir artıran sabotaj iki derleyicide yedi
  karşılaştırmayı düşürdü. Öz LLVM karşılaştırma-ifşa farkı C36-007.
  Kayıtlar `build/dalga36/kripto-13-ed-son-*.log`,
  `build/dalga36/kripto-13-arm-tam-*.log` ve `build/dalga36/kripto-13-sab-*.log`.

## 14. Rastgelelik aygıtı

- CPUID, RDSEED ve RDRAND seçimi, sınırlı denemeler ve donanım tekrar
  denetimi eklendi. Zamanlayıcı farkları tohuma katılır. ChaCha20
  üreticisi her bloktan sonra anahtarı yeniler ve tekrarda kapanır.
- QEMU'da RDRAND açık ve kapalı, C ve özde geçti. Bağımsız konak
  kâhini sabit tohumda iki blok ve anahtar yenilemeyi, konuk canlı
  okumayı ve kısa tohum reddini doğruladı. `calistir_stdlib_check` geçti.
  `donanim rapor` normal çekirdekten iki CPUID yetenek bitini gösterir.
- Sabotajda aynı blok zorlandı. İki derleyicide ve iki CPU kipinde
  tekrar reddedildi, sonraki okuma kilitli kaldı. Normal çekirdeğin
  VFS bağlantısı C36-004 ve C36-008 nedeniyle açık. Fiziksel CPU
  entropisi ve yalnız zamanlayıcı kipinin entropi miktarı ölçülmedi.
- Kayıtlar `build/dalga36/kripto-14-son.log` ve
  `build/dalga36/kripto-14-son-sab-*.log`.

## 15. Gerçek donanım deneme paketi

- `belgeler/Gercek_Donanim_Seri_Dongu.md` kablo, COM1 ve BIOS,
  Spark arayüzü, DHCP/PXE, HTTP Boot, ilk seri açılış ve geri getirilecek
  kayıtları açıklar.
- Kılavuzun üç çalıştırılabilir örneği doğrudan kâhine girdi oldu. C ve
  özde imaj üretildi, yerel TFTP ve HTTP SHA-256 eşleşti. Seri CLI,
  `donanim rapor`, DHCP ve QMP guest-reset sonrası ikinci HTTP
  açılışını aynı PTY oturumunda tamamladı.
- Kılavuzda `ag durum` yanlış yazıldığında iki derleyicinin kâhini
  ağ durumunu ölçemedi ve `rc=1` verdi. Kayıtlar
  `build/dalga36/paket-15-{kemgu,codegen}.log` ve `paket-15-sab-*.log`.

## Ara tam takım 15

- `make -k -j10 --output-sync=target test_tumu_olcum` (`fae11fdb`),
  ilk tur 33 dk 11 sn, 239/240 kapı, `rc=2`. `calistir_check_kapisi`
  birleşik paketi geçen üç kripto dosyasında tekil `T002` gördü.
- Ed25519 ve X25519 ortak alan koduyla aynı birime alındı. HKDF ve
  ChaCha DRBG mevcut ilkel sağlayıcılarını çağrı argümanı olarak
  alıyor. Ed25519 SHA-512 sağlayıcısı da açıkça bağlanıyor. Böylece
  modüller tekil denetleniyor ve aynı sağlayıcılarla aynı vektörler
  çalışıyor. Eski stdlib işlevleri yerinde kaldı.
- Başka QEMU işleri altında açılış kapısı 1.202 sn yeniden ölçüm
  bekledi. Öz derleyicide ilk konak medyanı 717,8 ms, son medyan
  517,2 ms, eşik 650 ms, kapı geçti. İlk rapor ve zaman kaydı
  `build/dalga36/ara-takim-15-{rapor.txt,zaman.tsv}`.
- `27c1bc89` ile aynı komutun tekrarı 19 dk 39 sn, 240/240, `rc=0`.
  Tekil tip denetimi 400 geçiş, 25 muaf, sıfır kırmızı. Geçici dizin
  sayısı başta ve sonda sıfır. `calistir_bm_x86_belge15` 155,515 sn ile
  142 sn rapor bütçesini aştı ve davranış kapısı geçti. Kayıtlar
  `build/dalga36/ara-takim-15-tekrar-{rapor.txt,zaman.tsv}`.

## 16. Hedefe yakın QEMU yapılandırması

- C ve öz OVMF, 4 vCPU ve 4 GiB, e1000e, AHCI, HDA ve USB klavye/
  fareyle HTTP Boot yaptı. Seri PTY kabuğu iki açılışta da çalıştı.
  PCI kimlikleri QMP'den karşılaştırıldı, HDA sürücüsünün bulunmadığı
  ve girişin USB olduğu görüldü.
- DHCP alındı. C 2.204.144, öz 2.953.704 baytlık çekirdek dosyasını
  loopback HTTP'den AHCI üzerindeki FAT32'ye yazdı. Bağımsız okuyucu
  SHA-256'yı ve FAT bilgisini doğruladı. `yeniden` tek guest-reset
  ve ikinci HTTP Boot ile bitti.
- Yazılabilir bağlama yapılmadan önce indirme iki derleyicide `-30`
  verdi. Son kapı veri bölümünü açıkça yazılabilir bağlar. Aktarımda
  tek bayt değiştiren sabotaj iki denemede indirmeye ve yeniden açılışa
  ulaştı, FAT32 SHA-256 karşılaştırması düştü. Günlükler
  `build/dalga36/donanim-16-{son2,sab2}-*.log`.

## 17. ARM64 terminal ve kripto paritesi

- Gerçek ARM64 QEMU KVM'de aynı kayıt C ve özde sekiz satırlık VT
  ızgarasını üretti. x86/konak VT ve `tmux capture-pane` kapısı da geçti.
- `calistir_dalga36_arm` iki derleyicide aynı 35/37 mevcut kripto,
  27/27 SHA-512/HMAC/HKDF ve 26/26 eğri vektörünü ölçtü. 1.000 tur
  X25519 ve sabit tohumla iki blok DRBG birebir. Poly1305 ve AEAD'de
  aynı C36-002/003 sapmaları görüldü. Donanım entropisi ölçümü x86'a ait.
- Kaydırma bölgesini tüm ızgaraya genişleten sabotaj C ve öz ARM
  çıktısında sabit başlığı sildi. Kayıtlar `build/dalga36/arm-17-tam.log`
  ve `build/dalga36/vt-17-sab-*.log`.

## 18. Kullanıcı kılavuzu

- Seri konsol, ağdan açılış, terminal ve donanım raporu başlıkları
  konuk dizinine alındı. Yeni komut örnekleri gerçek PTY, PXE/HTTP,
  yeniden başlatma, donanım raporu ve masaüstü kapılarına bağlı.
- C ve öz x86 QEMU kabuğu 68 konuyu listeledi ve dört yeni başlığın
  gövdesini kaynakla aynı verdi. Bilinmeyen konu kapısı iki derleyicide
  hata bildirdi. Lint 164 örnek ve 459 komutu 138 kâhinle eşleştirdi.
- `echo agdan-acilis` satırı kılavuzun test kopyasında değiştirildiğinde
  eşleşme denetimi o satırı reddetti. Kayıtlar
  `build/dalga36/kilavuz-18-{qemu,lint,sab}.log`.

## 19. Sabotaj envanteri ve teslim kapıları

- 19 bölümün mutasyonları ve gözlemleri ortak
  [sabotaj envanterinde](../../belgeler/KEMGU_OS_Sabotaj_Envanteri.md#dalga-36).
  Geçici kopyadan 16. bölüm çıkarılınca sıra denetimi düştü.
  Kayıt `build/dalga36/takim-19-envanter-sab.log`.
- `make -k -j10 --output-sync=target test_tumu_olcum` aynı `97ae36a6`
  kaynak ağacında art arda iki kez çalıştı. İlk koşum 19 dk 46 sn,
  ikinci 19 dk 30 sn. İkisi de 240 ölçülen kapı, `rc=0` ve sıfır
  geçici dizinle tamamlandı. T045 ve derleme belleği geçti.
- `make -f tests/drivers/Makefile.drivers test-drivers lint` geçti.
  Kayıt `build/dalga36/takim-19-surucu.log`.
- `calistir_bm_x86_belge15` iki koşumda da geçti. 142 sn bütçeye karşı
  159,072 ve 158,626 sn uyarıları kaydedildi. Günlükler
  `build/dalga36/takim-19-{1,2}.log`, zaman çizelgeleri
  `build/dalga36/takim-19-{1,2}-zaman.tsv` ve raporlar
  `build/dalga36/takim-19-{1,2}-rapor.txt`.

## Ek 0. RNDIS ve CDC-NCM

- RNDIS INIT, MAC sorgusu ve paket filtresi denetimi xHCI EP0'dan
  yürür. Tek çerçeveli RNDIS iletileri toplu IN/OUT uçlarına bağlandı.
  Çift kipli aygıtlar varsayılan ECM seçimini korur. QEMU kâhini
  çift kipli `usb-net` aygıtında RNDIS yapılandırmasını seçer.
- C ve özde gerçek `usb-net` aygıt MAC'i, DHCP kirası ve iki ICMP
  alışverişi doğrulandı. Pcap Ethernet kaynak adresi, DHCP ve iki
  ping isteğini doğruladı. İleti veri ofsetini 36'dan 35'e çeviren
  sabotaj iki QEMU konuğunda DHCP kirasını düşürdü.
- CDC-NCM 1.0 Union/işlev tanımı ve CRC'siz NTB16 kâhini iki
  datagramı ayırdı. Geçersiz sürümü, çakışan aralığı, döngülü tabloyu
  ve CRC kipini reddetti. NCM denetim ve toplu aktarım yolu donanıma
  bağlanmadı. Fiziksel Android aygıtı denenmedi.
- Kayıtlar `build/dalga36/ek0-rndis-son.log`, `ek0-sab-*.log`,
  `ek0-ncm-birim.log` ve `ek0-ecm-qemu.log`.

## Ek 1. SSH aktarımının anahtar değişimi

- `ssh_kex.elf`, SSH-2 sürüm satırı, KEXINIT, `curve25519-sha256`
  X25519 ortak sırrı, değişim özeti ve sabitlenmiş Ed25519 sunucu
  imzasını doğrular. Donanım rastgeleliği olmayan x86'da işlem durur.
  Akış `NEWKEYS` öncesinde kapanır.
- `ssh_kex_elf` örnek ELF'ini üretti. C ve öz QEMU konukları yerel
  `127.0.0.1` OpenSSH'ye bağlandı. OpenSSH TCP oturumunda sürümü,
  KEXINIT'i ve ECDH yanıtını kaydetti. Konuk geçerli imzayla sıfır,
  yanlış sabitlenmiş sunucu anahtarıyla bir döndürdü. Paket boyu,
  algoritma ve dolgu sınırları iki derleyicide birim kapısını geçti.
- Değişim özetindeki iki açık anahtarın sırası bozulunca iki konuk
  imzayı reddetti. Mevcut kullanıcı ELF LFENCE dönüşümü `ssh_kex` için
  de kullanıldı. Kayıtlar `build/dalga36/ek1-kapi.log` ve
  `build/dalga36/ek1-sab-*.log`.

## Ek 2. VT fare ve parantezli yapıştırma

- DEC 1000 düğme kenarlarını ve tekerleği açar. 1006 açıkken SGR,
  kapalıyken klasik X10 dizisi gönderilir. 2004, iki masaüstü pano
  yolunu `ESC[200~` ve `ESC[201~` ile çevreleyebilir. Çocuk çıkınca
  giriş kipleri sıfırlanır.
- C ve öz QEMU'da USB fareyle SGR sol ve klasik sağ bas/bırak,
  Ctrl+Shift+V ile parantezli ve ham pano, kapalı kipte normal
  klavye girdisi geçti. Birim kapısı tekerlek ve 223. sütundaki
  ham `FF` koordinatını ölçtü. Eski renk, pano, geçmiş ve iki klavye
  kapısı iki derleyicide geçti.
- Ctrl+Shift+V çevrelemesi kaldırıldığında iki çocuğun testinde
  `27` yerine ilk pano baytı `112` görüldü. Kayıtlar
  `build/dalga36/ek2-fare-son2.log`, `ek2-sab-son.log`,
  `ek2-sab-piksel.log` ve `ek2-gerileme.log`.

## Ek 3. Seri dosya aktarımı

- `seri dosya <yol>` 64 KiB'a kadar VFS dosyasını yerleşik seri
  porta, sıra numaralı Base64 parçaları ve CRC32 ile gönderir.
  `seri_kosucu.py --al --cikti` tüm parçaları doğrular ve dosyayı tek
  adımda yerleştirir. JSONL kaydı ayrı dosyaya yazılır.
- İki x86 QEMU PTY'sinde 65.536 baytlık ikili dosya eşleşti. SHA-256
  `9226bef57fdedb4768345585fa924a263bcbc59e3175c33f49439a24f80b217e`.
  Boş dosya ve 655 baytlık donanım raporu eşleşti. Eksik, büyük,
  sıra numarası bozuk veya bitişi kesilmiş dosya reddedildi.
- Başlıktaki CRC32'nin bir biti değişince iki seri alıcı eski hedefi
  korudu ve hata verdi. Kayıtlar `build/dalga36/ek3-son-*.log`,
  `ek3-sab-*.log` ve `ek3-kapi.log`.

## Ek havuz sonrası tam takım

- `95922647` kaynak ağacında `make -k -j10 --output-sync=target
  test_tumu_olcum` 19 dk 51 sn, 240 ölçülen kapı, `rc=0` ve sıfır
  geçici dizin verdi. Öz derleyici kabuk belleği `--llvm` 226.756 KiB
  ve `--check` 104.420 KiB. T045 geçti. `calistir_bm_x86_belge15`
  davranış kapısı geçti, süre raporu 160,367 sn / 142 sn uyarısı verdi.
- Günlük `build/dalga36/son-takim.log`, zaman çizelgesi
  `build/dalga36/son-takim-zaman.tsv`, rapor
  `build/dalga36/son-takim-rapor.txt`. Sürücü ve lint kapıları,
  kapsam haritaları ve son kılavuz QEMU turu da geçti.
