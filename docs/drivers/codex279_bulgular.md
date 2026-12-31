# Dalga 279 · H5 açılış maliyeti

1. ARM64 çekirdek girişinden masaüstünün ilk olay isteğine kadar ortanca etkin komut 33.674.044 → 24.785.299 (%26,40 azalma).
2. x86_64 ilk kare 19.655.324 → 17.930.524 (%8,78 azalma). Toplamdaki %2,53 fark kazanç eşiğinin altında.
3. ARM64 ELF yükleme işi %55,55 azaldı. Her iki ekranda da 16 piksellik tam gruplar işleniyor.
4. ARM64 çekirdek ELF'i 2.261.160 → 2.195.624 bayt. Dalga 223'ün 2.250.000 baytlık tavanı yeniden geçildi.
5. Yeni kapı iki mimaride 11 saniyede geçti. Dört tekrar açılışında eski kodu reddetti. Aygıt süreleri ve güvenlik denetimleri korundu.

## 1. Kabuğa ve ilk kareye kadar

[428 evre kaydı](codex279_olcum.tsv) içinde her satır adını taşıdığı simgenin ilk girişinde başlar. Son pencerenin bitişi ARM64'te av_elf_olay, PC'de kv_olay girişidir. Terminal 1 başlığının pikselleri ayrıca okundu. Karşılaştırma h0/k121 ile aynı üretim kaynaklarını içeren b35c7efb5 ve son üretim kodu (115a37555) arasındadır.

| Etkin konuk komutu, üç koşumun ortancası | ARM64 önce | ARM64 sonra | x86_64 önce | x86_64 sonra |
|---|---:|---:|---:|---:|
| Çekirdekten kabuk yordamına | 1.696.889 | 1.799.057 | 14.927.265 | 14.931.741 |
| Masaüstü yüklemeye girişten kullanıcı ELF girişine | 11.596.494 | 5.155.067 | 7.816.029 | 7.946.945 |
| İlk kare, elf.masa_yurut | 13.029.874 | 10.724.739 | 19.655.324 | 17.930.524 |
| Çekirdekten ilk olaya toplam | 33.674.044 | 24.785.299 | 49.871.155 | 48.611.293 |

Kabuk sınırı av_kabuk veya kabuk girişidir. İstem hazırlığı devam eder. PC'de ke_kabuk_hazir girişine kadar ortanca 18.272.921 → 18.350.707 komut. ARM64'te PL011 istemine gönderilen `baslat masaustu oturum` komutunun işlenmesi de toplamda. Yüklemenin başlangıcı av_elf_baslat veya ks_masa_baslat. Pencereler arasında başka işler de var. Ortancalar ayrı hesaplandı.

| Çekirdekten ilk olaya, ms | Toplam önce | Toplam sonra | Bekleme önce | Bekleme sonra |
|---|---:|---:|---:|---:|
| ARM64 | 372,531 | 305,224 | 13,334 | 22,326 |
| x86_64 | 771,141 | 767,106 | 214,218 | 242,687 |

QEMU 8.2.2, ABI 1, TCG, tek vCPU, 1280×800. Dalga 223 sayacı yürütülen her çevrilmiş bloğun komutlarını toplar. Kesilen bloklar, x86 REP ve satır içine açılmış işlevler nedeniyle donanım sayacıyla birebir örtüşmez. Etkin değer toplamdan BEKLE simgelerindeki blokların çıkarılmasıyla bulunur. Aygıt yazılımı ayrı tutulur. Bunun dışındaki yoklamalar, alt çağrılar ve kesme işleyicileri etkin sayılabilir. Monoton konak saati çeviriyi, eklentiyi ve konak yükünü de kapsar. Örneğin ARM64 son kabuk girişi 1.696.181–2.736.155 komut arasında değişti. Kabuk için hızlanma sonucu çıkarmadım.

TSV'de taban, taban2, taban3 ile son, son2, son3 aynı masaüstü ELF'ini çalıştırır. İkinci ve üçüncü örnekler her mimaride taban → son → son → taban sırasıyla alındı. tur0 alt evreli taban, tur2 ve tur3 ara derlemeler, sade ve eksik aygıtsız taban, yokson aygıtsız son koddur. son ile tur0 daha çok simge sınırı içerir. Aynı iki sınır arasındaki tüm alt satırlar toplanır. Ara deneyler ve aygıtsız koşumlar ortancaya katılmadı.

## 2. Sabit beklemeler

[Bekleme dökümünde](codex279_bekleme.md) USB olay halkasıyla kesilebilen bekleme ile bağlantı kararlılığı ve fiziksel toparlanma için gereken süreler ayrıldı. Ek olay denetimi adayı bm_yurut için ölçülen toplam 0,033 ms. Sabit sürelerde değişiklik tutulmadı.

## 3. Bağımsız aygıtlar

NVMe ve AHCI kurulumu USB kök portu gözlemi sırasında zaten ilerliyor. PC'de ilk olaydan önce ağ ve ses keşfine girilmediği, sonra ikisinin de bağlandığı doğrulandı. ARM64'te disk ile RAMFB ilk oturumun girdileri. Sırayı değiştirecek ölçülebilir bir kazanç bulunmadı.

## 4. İsteğe bağlı aygıtlar çıkarıldığında

| Son üretim kodu, tekil gözlemler | Kabuğa ms | İlk olaya ms | Bekleme ms | Etkin komut |
|---|---:|---:|---:|---:|
| ARM64 olağan | 81,944 | 305,224 | 55,383 | 25.772.419 |
| ARM64 tablet ve klavyesiz | 57,467 | 405,168 | 24,317 | 24.740.843 |
| PC olağan | 360,919 | 817,920 | 242,687 | 48.611.293 |
| PC NVMe, SATA diski, e1000 ve HDA olmadan | 372,050 | 760,833 | 267,134 | 47.894.764 |

ARM64'te RTC, seri port, blok ve ekran kaldı. PC USB'den açıldı, SATA denetleyicisi yerinde. Diskler QMP blok istatistikleri, NVMe, Ethernet ve ses PCI sınıfları, ağ yokluğu ayrıca seri çıktı ile denetlendi. NVMe, HDA ve e1000 tek tek geri takıldığında üç kontrol de ilgili hatayı yakaladı. USB gözlemi son PC koşumunda 163,060 ms, sade durumda 165,204 ms sürdü. Aygıt yokluğunda bu gözlem kaldırılmadı. Tekil sürelerden hız kazancı çıkarmadım.

## 5. İmaj boyutu ve ELF çözme

| Dosya | Dosya baytı önce → sonra | PT_LOAD dosya baytı önce → sonra | PT_LOAD bellek baytı önce → sonra |
|---|---:|---:|---:|
| ARM64 çekirdek | 2.261.160 → 2.195.624 | 1.993.854 → 1.965.182 | 2.044.662 → 2.015.990 |
| ARM64 masaüstü | 1.374.808 | 1.306.696 | 1.306.796 |
| x86_64 çekirdek | 3.246.632 | 3.037.947 → 3.038.187 | 33.199.667 → 33.199.907 |
| x86_64 masaüstü | 1.565.104 | 1.521.665 | 1.521.765 |

Tek değerli hücreler değişmedi. ARM64 ham imaj iki sürümde 33.039.136, BOOTX64.EFI 31.744 bayt. Dosya hizalaması nedeniyle ARM64 ELF'inde 65.536 bayt azalırken yüklenen baytlar 28.672 azaldı. Eşzamanlı HTTP taşıyıcısı ağ kaydını ve geri çağrılarda TCP durumunu başvuruyla kullanıyor. llvm-nm -S ile atls_ kod simgelerinin boy toplamı 36.008 → 6.240 bayt. Ek komut yolu değişikliği aynı ELF boyunu verdi ve elendi. Yerel HTTPS ile biletli yeniden bağlantı deneyi geçti. Dosya boyundaki %2,90 farkı hız kazancı saymadım.

Ölçülen imajlar sıkıştırılmamış. Masaüstü ELF64 planlayıcısının kendi blokları ARM64'te 709, PC'de 752 komut. Son ayrıntılı izde planlayıcı girişinden bir sonraki simgeye kadar 41.800 ve 2.312.622 etkin komut var. Bu aralıklara dönüş sonrasındaki işlemler de girer. ael_yukle ile kullanıcı girişi arası 5.035.034, ks_elf_aktar ile kullanıcı girişi arası 3.536.463 etkin komut. OVMF, EFI yükleyicisi ve çekirdek öncesi G/Ç aynı firmware penceresinde. PC son koşumunda 952.018.939 komutluk bu pencerenin tamamını ELF çözmeye yüklemedim.

## 6. Kapı ve tekrar

Kök tarife ek yapılmadı. Mevcut ARM parite hedefi alt tariften kapıyı çağırır. Önkoşullar hazır olduktan sonra tüm kapıya tek 60 saniye sınırı uygulanır. ELF önbelleği açıkken ölçülen 11 saniyeye iki piksel deneyi, iki olağan masaüstü ve iki ek FAT açılışı girer. Ayrıca `make -j1 -f tests/drivers/Makefile.drivers calistir_acilis279` ARM önkoşulunu yeniden derleyip çalıştırarak 42 saniyede geçti. Aşağıdaki ikinci komut yalnız aynı çalışmada ARM hedefi başarıyla tamamlandıktan sonra kullanılır.

```sh
/home/msyrt/sinirli.sh make -j1 calistir_kem_os_arm
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 calistir_acilis279
```

Ayrıntılı iz için kökten aşağıdaki komut çalışır. İkinci mimari için arm yerine pc, isteğe bağlı aygıtlar olmadan ölçmek için sona --sade yazılır. Sade koşumun aygıt doğrulamaları farklıdır, olağan imajın tavanları bu koşuma uygulanmaz.

```sh
KEMGU_ELF_ONBELLEK=1 /home/msyrt/sinirli.sh python3 -B -u -X utf8 tools/kapi/konak.py konak \
  tests/acilis223 tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex \
  -- tests/acilis279/olcum.py arm --dok
```

| Tavan | ARM64 | x86_64 |
|---|---:|---:|
| Kabuk girişi | 5.000.000 | 20.000.000 |
| Toplam etkin | 32.500.000 | 56.000.000 |
| İlk kare | 11.700.000 | 18.800.000 |
| av_elf_ekran veya ksv_gop_satir | 900.000 | 2.000.000 |
| ELF64 planlayıcısı | 1.000 | 1.000 |
| FAT aralık planı | 650.000 | — |
| Bayt sıfırlama | 680.000 | — |

Toplam tavanlar disk yoklamasındaki değişkenliğe pay bırakır. Doğrudan simge ölçümleri en sıcak yirmi simgeye girmese de sayılır. Her sayaç için sıfır ve sınırın bir fazlası reddedilir. İlk olayın eksikliği ve olaydan önce ağ veya ses kurulması da Dalga 223'ün ortak denetiminden geçemez. Eski iki ELF'in kayıtları ve dört yeni taban açılışı gerçek tavanları aştı.

## Ek havuz · üç maliyet, iki iyileştirme turu

| Ölçülen iş | Taban | İkinci tur | Üçüncü tur | Son ayrıntılı koşum |
|---|---:|---:|---:|---:|
| ARM64 ELF yükleme penceresi | 11.811.177 | 7.249.594 | 5.083.871 | 5.155.067 |
| ARM64 av_elf_ekran | 3.088.574 | 1.168.579 | 784.580 | 784.580 |
| x86_64 ksv_gop_satir | 3.604.800 | 2.200.000 | 1.880.000 | 1.880.000 |

- İkinci turda FAT sürümü, ilk küme, adım, güncel küme ve Floyd yavaş imleci bir sonraki 64 KiB parçasına geçirildi. Geçici belleğin adresi taşınmaz. Geçerlilik ve ileri yön denetimi sürer. FAT aralık planı 1.447.653 → 475.824 komut.
- Üçüncü turda sayfa eksikliği bilinen parçada ikinci tam tampon ve önbellek okuması kaldırıldı. Bayt sıfırlama 928.735 → 519.146 komut. Sürece verilecek sayfalar yine sıfırlanır. İkinci parçada kesik zincir kısa okuma hatası verdi. İkinci ve dördüncü dilimleri yer değiştirmiş imajda bağımsız FAT okuyucusu özgün ELF'i, konuk doğru başlığı okudu.
- İki ekranda önce dört, sonra sekiz adet 64 bitlik sözcük işlendi. Kalan çiftler ve tek pikseller ayrı. x86_64 renk maskesi korunuyor. İkinci turdan üçüncüye PC ilk karesindeki fark %3'ün altında, satır yordamındaki fark %14,55. Konuk başına 260 uzunluk, hizalama ve kaynak birleşiminde bekçiler ve pikseller kontrol edildi. İki mimaride de bir sözcük yazması çıkarılan kod derlendi ve beklenen piksel hatasını verdi.

İki ayrı geçici ARM64 çekirdeğinde toplam tavanı aşmadan gerileme üretildi. Beş alanı taşımayan sürüm 32.138.883 etkin komutla açıldı ve FAT planı tavanında reddedildi (1.447.653 > 650.000). İkinci tamponu geri getiren sürüm 25.418.244 komutla açıldı ve sıfırlama tavanında reddedildi (928.735 > 680.000).

## Kalanlar

PC'de aygıt yazılımı, USB kararlılık beklemesi ve doğrulama özeti, ARM64'te disk yoklaması, metin uzunluğu aramaları ve kullanıcı tarafı çizim hâlâ belirgin. İmza, özet, erişim, ELF ve aygıt denetimleri korunuyor. Gerçek donanım, farklı çözünürlükler ve çok vCPU'lu açılış için bu ölçümlerden sonuç çıkarılamaz. Derleyici kusuru saptanmadı. C279 yama kaydı yok. [İlerleme ve kapı sonuçları](../../otomasyon/chatgpt/codex279_ilerleme.md) ayrı tutuldu.
