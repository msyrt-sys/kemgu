# Dalga 223 · Açılış süresi ve boyut

1. ARM64'te çekirdek girişinden masaüstüne bekleme dışı iş 95,52 milyondan 43,22 milyon komuta indi (%54,75).
2. x86_64'te aynı ölçü 140,04 milyondan 60,32 milyona indi (%56,93). OVMF tek başına yaklaşık 940 milyon komut yürütüyor.
3. En büyük kazançlar FAT zincirini tekrar yürümekten kaçınma ve USB okuma dizisine önceden yer ayırmadan geldi.
4. Küçük profil çekirdek dosyalarını %4,49 ve %8,18, masaüstlerini %8,12 ve %8,92 küçülttü. Bu profil isteğe bağlı.
5. İki konukta ilk kare doğrulandı. Yeni kapı 11 tavan aşımını ve iki yarım izi reddetti. Gerçek donanım sınanmadı.

## 1. Ölçüm

[Adım tabloları](codex223_olcum.md) tabanı, üçüncü turu ve küçük profili kapsıyor. Taban, değişikliklerden önce saklanan olağan ELF'lerdir. Son karşılaştırmada aynı eklenti ile yeniden ölçüldü. İlk deneyden farklı olarak PIT kalibrasyonu da bekleme grubunda.

| Konuk | Çekirdekten ilk olaya komut | Aynı aralık, ms | Bekleme, ms | Başlangıç dahil, ms |
|---|---:|---:|---:|---:|
| ARM64 | 95.529.172 → 43.227.397 | 291,157 → 228,937 | 9,427 → 20,029 | 327,525 → 265,443 |
| x86_64 | 162.128.480 → 78.966.020 | 1.054,920 → 726,669 | 262,333 → 226,260 | 4.611,955 → 4.289,022 |

QEMU 8 eklenti ABI 1, TCG, tek vCPU. Eklenti kurulumundan çekirdek girişine kadar olan pencere ayrı. ARM64 virt doğrudan -kernel ile başlıyor. PL011 isteminde `baslat masaustu oturum` gönderiliyor. Bu pencere konak yanıtını da içeriyor. x86_64 OVMF, USB GPT ESP, PS/2 klavye, dışa kapalı e1000 ve sessiz HDA ile otomatik oturum açıyor. İki konuk da 1280×800. İlk sunumdan sonraki olay isteğinde sayaç duruyor. Ayrı bir denetim PSF ile Terminal 1 başlığının piksellerini okuyor.

Çalışan her çevrilmiş bloğun komut sayısını topladım. İlk simge girişleri evre sınırlarıdır. Blok ortasında kesilme, x86 REP ve satır içine açılan kod nedeniyle bu yöntem donanımın emekli komut sayacına eşdeğer değildir. Bekleme hesabı olc.py içindeki BEKLE işlevlerinde başlayan blokları kapsar. Alt yordamlar, kesmeler ve adı kalmayan döngüler ayrı iş sayılabilir. Monoton konak saati çeviriyi ve eklenti maliyetini de içerir. Süreler yüklü makineden tekil gözlemlerdir. Kararları konuk komutlarıyla verdim. %3 altındaki farkları hız kazancı saymadım.

| QMP anlık ölçüsü | Taban | Üçüncü tur | Küçük profil |
|---|---:|---:|---:|
| ARM64 heap, bayt | 3.176.384 | 3.176.384 | 3.176.384 |
| ARM64 boş çerçeve | 2.786 | 2.786 | 2.817 |
| x86_64 heap, bayt | 3.967.328 | 4.000.160 | 4.000.160 |
| x86_64 boş çerçeve | 41.190 | 41.189 | 41.238 |

Heap değeri ayırıcı üst sınırından başlangıcın çıkarılmasıyla elde edilir. QMP okumaları piksel denetiminden, x86_64'te ayrıca sürücülerin bağlanmasından sonradır. Canlı nesnelerin toplamı ya da koşu boyunca en yüksek bellek ölçülmedi.

## 2. Gereksiz bekleme

xHCI olay halkası devrinde HCHalted bırakıldıktan sonra etkin yuvaların tamamı SuperSpeed ise hedef PORTSC okunuyor. Hız kimliği 4, bağlantı ve etkinlik bitleri açık, bağlantı durumu U0 ise hazır. USB 2.0, karışık hat, belirsiz port veya diğer durumlar 30 ms bekliyor. Denetleyici zaman aşımı aynı.

Kaynaklar USB 2.0 §7.1.7.6 ve §7.1.7.7 (askı ve devam, 10 ms devam sonrası toparlanma), xHCI §4.15.2.2 ve §5.4.8 (port durumu). Depodaki xhci_cekirdek.kem gerçek USB 2.0 hata gözlemini de içeriyor. Bağlantının 100 ms kararlılık süresi ve 150 ms gözlem korunuyor. Yeniden ölçümde bd_usb_diskleri 36,721 → 7,073 ms, bunun beklemesi 29,965 → 0,011 ms.

## 3. Bağımsız aygıtlar

Yerel ESP'de otomatik masaüstü varsa ağ ve HDA ilk giriş bekleyişine taşındı. Uygulama açılamazsa veya biterse hemen, beklemeye girmezse 200 tık eşiğinde ana döngü devralır. Kurulu sistem, giriş, açılış betiği, tanı, özel açılış ve PXE yollarında eski sıra korunuyor. ARM64'te ölçülen yolda bu iki çağrı yok.

Tabanda ag_kur, ag_ntp_kur ve ks_ses_kesfet pencerelerinde toplam 2.497.788 komut vardı. Yeni izde ilk olaydan önce ağ veya HDA keşfi görülürse kapı durur. Ardından QMP ile ag_model ve ses_hda_pci dolana kadar bekler. Ertelenen iş oturum açıldıktan sonra yine yapılır.

## 4. Boyut

[Her ELF için en büyük yirmi kod simgesi](codex223_simgeler.md) dosya, PT_LOAD ve eş gövde sayılarıyla birlikte verilmiştir. Varsayılan EFI menüsünü soğuk ve ayrı işlev tutmak BOOTX64.EFI boyunu 34.304 → 31.744 bayta indirdi (%7,46). Yalnız kopya yordamını ayırmak 33.792, küçük endian okumasını ayırmak 34.816 bayt verdi. İkisini de eledim.

| ELF, bayt | Taban | Olağan son | Küçük profil |
|---|---:|---:|---:|
| ARM64 çekirdek | 2.191.216 | 2.191.216 | 2.092.912 |
| x86_64 çekirdek | 3.176.392 | 3.184.664 | 2.916.632 |
| ARM64 masaüstü | 1.372.392 | 1.372.392 | 1.260.896 |
| x86_64 masaüstü | 1.547.376 | 1.547.376 | 1.409.408 |

- x86_64'te birleşik birimin tek kod bölümü kullanılmayan yordamları da taşıyor. -O2 ile işlevleri ve veriyi bölüp --gc-sections kullanınca 1.460 bölüm atıldı. Örneğin runtime.kem_kesirli.ks_oku ve drivers.ortak.gc.gc_aralik. Döküm pc/atilan.txt içinde. -Os çekirdek deneyi ilk turda 181,72 milyon komuta çıktı ve elendi.
- ARM64'te 4 KiB bağlayıcı hizası tek başına 2.105.200 bayt verdi. --icf=safe ile 2.092.912 oldu. Dosyadaki hizalama boşluğu ile RAM gereksinimi farklıdır.
- Eş gövdeler arasında işaretçi ve tam64 dizi yordamları, NTP ve takvim yardımcıları, iki masaüstü CRC yordamı var. Baytları aynı olan farklı adresleri saydım. Adres kimliği ve yer değiştirmeler yüzünden her eş gövdenin birleştirilebileceği varsayılmadı.
- Masaüstünde en büyük işlev iki mimaride de masa_yurut. Kullanıcı tarifinin önbellek anahtarına giren derleme seçeneklerinde -Oz ve --icf=safe denendi. Son küçük profilde etkin iş 43,55 ve 61,92 milyon. Bu bir boyut seçeneği. Kök yapım ve sürüm tarifi değiştirilmedi.

## 5. Kısa kayıt ve tekrar

Depo kökünde olağan ARM ürünlerini hazırladıktan sonra aşağıdaki komutlar çalışır. Küçük profil hedef dizininin yeni olmasını bekler.

```bash
make -j1 calistir_kem_os_arm
export KEMGU_ELF_ONBELLEK=1 KEMGU_ARM_HIZ=tcg KEMGU_HIZLANDIRICI=tcg
yollar="tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex"
python3 -B -u -X utf8 tools/kapi/konak.py konak $yollar -- tests/acilis223/olc.py --kayit
python3 -B -u -X utf8 tools/kapi/konak.py konak $yollar -- tests/acilis223/olc.py --ayrinti --simgeler
python3 -B -u -X utf8 tools/kapi/konak.py konak $yollar -- tests/acilis223/kucult.py build/kucuk223
```

--kayit konakta mimari başına tek satır süre basar. Olağan konuk seri çıktısı değişmez. --ayrinti komutları, beklemeleri ve sıcak simgeleri ekler. --simgeler ELF raporunu basar.

## 6. Kapı ve bozmalar

```bash
make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 calistir_acilis223
```

D84_ARM_HAZIR yalnız aynı kaynaklardan ARM kapısı geçtikten sonra kullanılır. Tek başına çağrıda bu atamayı çıkararak önkoşulu yeniden üretmek mümkündür. Kök yapım değişmeden sürücü şemsiyesinden erişilir. Hazır ARM ürünleri ve ELF önbelleğiyle ilk ölçüm 9,502 saniye. Son kapı hazır kullanıcı ve x86_64 ELF önbelleğiyle ARM önkoşulunu yeniden üreterek 35,679 saniyede geçti. Soğuk derleme maliyeti makineye bağlı.

- Gerçek izlerin dört ARM64 ve yedi x86_64 sınırı birer birim aşılınca her biri kendi adıyla reddedildi. Her iki izde son olayın çıkarılması da reddedildi. Süre satırını zorla açan ve zorla kapatan iki bozma da reddedildi.
- Taban çekirdeği yeni sırada dört erken ağ ve ses simgesiyle kırmızı. Eski yaklaşık 46 milyonluk plan ve 42 milyonluk aktarım sırasıyla 5 ve 11 milyon sınırlarını aşıyor. İkinci turdaki 18,62 milyon ARM yüklemesi 18 milyon sınırını aşıyor.
- Karışık USB, PLS ve PED koşullarını ayrı ayrı bozan geçici sürücüler 4, 8, 7 ile çıktı. İlk ara FAT planını son plan sayan bozma 4 ile çıktı. Parçalı zincirde sektör ve bayt konumları, döngü ve kısa zincir hataları ayrıca sınandı.

## Ek havuz ve kalanlar

| Bekleme dışı komut | Taban | İkinci tur | Üçüncü tur |
|---|---:|---:|---:|
| ARM64 av_elf_baslat | 67.914.403 | 18.621.862 | 15.611.392 |
| x86_64 ks_masa_baslat | 45.993.407 | 2.975.282 | 3.111.518 |
| x86_64 kxs_hazirla | 42.416.902 | 12.572.450 | 8.409.864 |

İkinci turda uzak FAT isteğinde her 64 kümede doğrulanmış ara konum alındı. x86_64'te tek dosyalık planda mevcut imleç açıldı. Tek BOT okumasının bağımsız sonuç dizisine baştan kapasite ayrıldı. Çok parçalı aktarım ve doğrudan DMA aynı kaldı.

Üçüncü turda ara konumlar 128 bağlantılık FAT sektörünün olası sınırına taşındı. Bitişiklik varsayılmıyor. Sürüm, ilk küme, Floyd yürüyüşü ve 257 eksik sektör bütçesi korunuyor. x86_64'te USB planı ilk sektörün iç ofseti dahil 64 KiB ile sınırlı. Plan tek başına %4,6 pahalandı. Plan ve aktarım birlikte 15,55 milyondan 11,52 milyon komuta düştü. Karşılığı 32.832 bayt ek heap oldu.

OVMF, bağlantının zorunlu kararlılık süresi ve masaüstünün ilk çizimi önemli kalan maliyetler. Donanım gecikmelerine ve diğer konuk yapılandırmalarına genelleme yapılmadı. Derleyici kusuru saptanmadı.
