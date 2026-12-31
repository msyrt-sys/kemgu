# Dalga 174 disk, bellek ve açılış ölçümleri

Taban `07125dffd`. `make -j1 calistir_hiz174` üretim işlevlerini geçici dizinde yeniden derler. Sayılar iş miktarıdır. Duvar süresi ve gerçek aygıt verimi bu tablodan çıkarılamaz. Zaman modeli kullanan satırlarda konuk saatini test ilerletir.

| Madde ve deney | Önce | Sonra | Denetlenen sınır |
|---|---:|---:|---|
| 1. 40 µs'de hazır, NVMe / AHCI / USB ilk gözlem (µs) | 1000 / 1000 / 125 | 56 / 56 / 56 | Her biri ≤56, yanıt yoksa bütçe tam |
| 2. ARM VirtIO, 67 sektör için bildirim | 67 | 3 | 32 + 32 + 3 |
| 3. FAT32, 32 × 16 KiB için bağlantı okuması | 25280 | 1534 | Son kümeye kadar hızlı ve yavaş işaretçi |
| 4. ARM NVMe, 64 KiB veri kopyasında bariyer | 8192 | 1 | CQ'da ayrıca iki yük arasında bir bariyer |
| 5. x86, 3594 kirli sayfaya yazma adımı | 14721024 | 1840128 | 14721024 bayt ve iki bekçi |
| 6. 256 sabit sayfadan sonra 256 tekil ayırmada bit okuması | 98432 | 256 | Dört dolu sözcük ayrıca atlanır |
| 7. 256 kayıt, 256 isabet ve 256 ıskalamada LBA karşılaştırması | 131072 | 256 | ≤512 |
| 7. 17 ardışık FAT sektöründe aygıt çağrısı | 17 | 3 | 1 + 8 + 8 |
| 8. 8 vCPU, x86 sabit INIT ve SIPI beklemesi (µs) | 71400 | 11400 | 1 × 10000 + 7 × 200 |
| 8. ARM, yedi AP'nin hazır olmasını bekleyen sayaç modeli | 2107 | 313 | ≤320 |
| 8. 48 ms PIT ile HPET toplam model süresi (µs) | 68020 | 48020 | ≤48100 |
| 8. 2 GHz modelde TSC tahmininin bağıl hatası | %0,05 | %0 | ≤%0,05 |

Konak kapısı x86 çıktısında yön bayrağını, `rep stosq` komutunu ve tekrar sayısının kaynağını denetler. Tablodaki gerçek yazma sayacı ve bekçi sınaması için `make -j1 hiz174_sifir_qemu` çalıştırılır. Bu konuk, `calistir_bm_x86_surec` kapısının da önkoşuludur.

## Tamamlama ve aktarım

1. İlk milisaniyede 8, 16, 32, 64, 128, 256, 496 µs beklenir. Sonraki aralık 1000 µs. Sayaç sürücünün istediği toplam beklemedir. NVMe CAP.TO ve AHCI hazır yoklamaları ile AHCI COMRESET darbesi değişmedi. AHCI normal komut 1 s, FLUSH 30 s. USB zaten 125 µs ile başlıyordu. Aynı olay yuvasında 999000 µs ve SYNCHRONIZE CACHE durum aşamasında 30 s sınırı korundu.
2. ARM okuması kapasiteyi denetler. Bir bitişik veri tanımlayıcısı kullanır. Aygıtın sunduğu SIZE_MAX ve SEG_MAX aynı yapılandırma neslinden okunur. 16 KiB veri + 272 bayt başlık alanı ayrık DMA penceresine sığar. Durum baytı kullanılan halkanın sonu ile başlığın arasındadır. Eksik used.len veya aygıt hatasında `ab_parcali_oku` yalnız tam biten sektör sayısını hata değeri olarak verir. Eski `ab_oku` çağrısı hata döndürür, eksik diziyi yayımlamaz. Yazma ve flush tek istek olarak kaldı.
3. ARM dosya yuvasında beş sayısal alan saklanır. Açılışta ilk küme temizlenir. Geri aramada veya ilk küme ya da bağ nesli değiştiğinde zincir baştan yürünür. Ortak FAT yazma, kısaltma, yeniden adlandırma ve silme yolunda başarılı işlem `kd_bag_degisti` çağırır. Kesik yazma okumayı engeller. Dizin ve izin denetimleri her okumada sürer. İmleç mutlak adım ve yavaş kümeyi birlikte taşır. Başarısız plan dosya konumunu ilerletmez.
4. 16 baytlık CQ girdisinde faz bitini taşıyan üst sözcük, `dsb sy`, alt sözcük sırası korunur. Sürücü doğru fazı gördükten sonra girdiyi yeniden okur. Denetleyicinin veriyi tamamlanmadan önce yayımladığı ve DMA'nın tutarlı olduğu ARM virt yolunda fazdan sonraki tek bariyer bütün veri yüklerini bu gözlemin arkasında tutar. Sözcüklerin kendi aralarındaki sıra önemli değildir. QEMU zayıf bellek sıralamasını kanıtlayamaz. Tutarsız DMA için ayrıca önbellek bakımı gerekir.

## Süreç ve çerçeve

5. Derlenmiş x86 kodunda bayt yazmalarını veya `rep stosq` tekrar sayısını ölçen konuk, alanı önceden doldurur, tüm sözcükleri ve iki sınırı doğrular. Bu bir işlemci çevrimi ölçümü değildir. Adres sınırından önce belleğe dokunulmaz. İstemli sayfalama bu dalgada uygulanmadı. Ayrı bir tasarımda sayfa tabloları, ELF içeriği ve başlangıç yığını kurulur. Boş öbek ve yığın sayfaları ilk geçerli erişimde ayrılır, sıfırlanır ve sonra kullanıcıya eşlenir. Koruma sayfası, NX, yazma ve kullanıcı izinleri korunmalı. Aynı sayfa için eşzamanlı hata, çekirdekten kullanıcıya kopyalama, RAM tükenmesi, TLB geçersizleştirme ve çıkışta kısmi iade ayrıca sınanmalı. Örneğin 3584 kullanıcı sayfasının yalnız 128'ine dokunan programda aynı 10 tablo sayfası varsayımıyla 3456 sayfa (13,5 MiB) sıfırlama önlenebilir. Bu örnek bir tahmindir.
6. İpucu ilk olası boş bitten ilerler, önceki kısa boşluğu atlamaz, iadede geriler. İpucu ve boş sayısı eşlemle aynı ömürde ve değer kopyaları arasında ortaktır. Kilit sırası değişmedi. 4096 işlem boyunca ilk uygun adres, boş sayısı ve her bit bağımsız bayt modeliyle karşılaştırılır.
7. Kova çakışmaları zincirle çözülür. Çift bağlı LRU sıfırıncı yuvayı en eski kayıt olarak tutar. Kirli plan aynı sırayla gezilir. ARM'de yalnız açık dosyanın okuma planı içinde ardışık sektörler önden alınır. İlk istekte ek okuma yapılmaz. Pencere bölüm sonunda kesilir ve nesil değişince atılır. Ek sektör hatasında talep edilen sektör tek başına denenir. Modelde bu kötü durumda 17 istek için 25 çağrı ölçüldü. Aygıt zaman aşımında mevcut kuyruk kilidi korunur.

## Açılış ve doğruluk

8. x86 her AP'ye INIT teslimini doğrular. Son teslimden itibaren 10 ms beklemek bütün hedefler için en az 10 ms sağlar. Paylaşılan trambolin ve yığın seçimi nedeniyle iki SIPI, aradaki 200 µs ve çevrimiçi bildirimi hâlâ sıralıdır. Zaman aşımı her AP'nin gerçek INIT damgasından sayılır. ARM'de her PSCI çağrısı farklı kayıt ve yığın alır. Başlatmalar peş peşe gönderilir, her çevrimiçi işareti edinme yüküyle okunur. İki saniyelik çalışan vCPU bütçesi, PSCI hata yolu ve MMU öncesi önbellek temizliği korundu. ARM modeli son çağrıdan 300 sayaç adımı sonra bütün AP'leri hazır gösterir. Bu koşul altında beklemeler örtüşür. QEMU'da konak kuyruğu ve TCG zamanlaması değişkendir. Örtüşen CPU_ON sürelerinin toplamı açılış süresi değildir.

PIT'in iki kanalı zaten koşut çalışıyordu. Kanal 0'ın iki başlangıç ve on ölçüm kesmesi ile kanal 2'nin üç örneği korundu. Geniş HPET'in ilk örneği APIC kurulumundan önce alınır. Örnek aralığı uygunsa ayrı 20 ms bekleme gerekmez. 32 bit sayaçta veya uzayan açılışta eski pencere kullanılır. HPET yoksa veya ilerlemiyorsa PIT sonucu kalır. Model saati 10 µs adımlı, HPET 10 MHz ve TSC 2 GHz. Ölçülen TSC 2001000 → 2000000 çevrim/ms. Gerçek QEMU kapısı ayrıca MMIO, IRQ yönlendirmesi, LAPIC tık sayısı ve PIT'in durmasını sınar.

Son x86 QEMU koşumunda 10 açılışta 8 saniyede 790–805 LAPIC kesmesi, sıfır PIT kesmesi ölçüldü. Saklanan dokuz seri çıktıdaki HPET tahmini 999996–1000088, PIT referansı 999000–1000000 çevrim/ms aralığında kaldı. Bunlar bağımsız bir dış saate göre doğruluk ölçümü değildir. 8 vCPU açılışında yedinci AP için INIT ile bildirim arası 15646 µs idi. ARM'de 1/2/4/8 vCPU ile TCG GICv2, TCG GICv3 ve KVM GICv3 için DTB, QMP ve seri kayıtlar eşleşti.

## Deneylerin sınırları

- VirtIO için ek ARM TCG ve KVM koşumlarında 128 sektörlük imajdan LBA 7'de başlayan 67 sektör okundu. Konuk her baytı, konak değişmeyen imajı doğruladı. Kullanılan halka sayacındaki artış iki kipte de 67 → 3 oldu.
- FAT bağlantı ölçümü bellekte hazır sektörlerle yapılır. Diskte eksik sektör için yeniden deneme ve dizin çözme maliyeti bu sayıya dahil değildir. FD modeli üretim okuma ve mutasyon yollarını kısa zincir döndüren bir yazıcıyla birleştirir. Taşıma, hedefe yazma ve kaynağı silmeden oluşur.
- Kova deneyinde 256 isabet aynı kayda, 256 ıskalama boş kovaya gider. Ayrı çakışma deneyinde bütün anahtarlar aynı kovadadır. En kötü arama hâlâ doğrusaldır.
- Bütün hız karşılaştırmaları aynı senaryolara aittir. Fiziksel aygıtta süre, enerji veya bellek sıralaması için sonuç çıkarılmadı.
