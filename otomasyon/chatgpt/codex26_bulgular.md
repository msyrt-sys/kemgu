# Dalga 26 bulguları

## C26-009 — ARM virt USB

ARM virt QEMU 8.2.2, `qemu-xhci` denetleyicisini PCI `00:01.0` üzerinde gösterdi. QMP, aynı denetleyicide klavye ve USB MSD doğruladı. BAR0, 16 KiB ve 64 bit. Doğrudan çekirdek açılışından önce adres atanmamıştı.

Deneme çekirdeği `virt,highmem-ecam=off` ile kök veri yolunda BAR0'ı `0x10000000` adresine kurdu. C ve self-host ile klavye basma ve bırakma raporları, USB BOT sektör verisi ve hata yolları doğrulandı. Açık iş genel ARM imajında DTB'den PCI pencerelerinin seçimi, kabuk klavye girdisinin bağlanması ve USB blok aygıtının VFS'de sunulması.

## C26-011 — FAT32 işlemlerinde canlı heap büyümesi

C ile derlenen x86 QEMU konuğunda beş ısınma işlemi sonrasında on FAT32 oluşturma, yazma, okuma ve silme çevrimi canlı heap'i 3.507.024 → 7.442.064 bayta çıkardı. Boş fiziksel çerçeve 45.395, süreç ve soket tabloları sıfırda kaldı. Kâhin canlı heap'i ayırıcının serbest listesi ile ayırma üst sınırının farkından ölçer. Büyümenin kaynağı giderilene kadar 1.000 FAT32 çevrimi sızıntısızlık kapısı açık.

1.000 süreç başlatıp toplayan ilk ölçümde heap 1.473.920 → 1.605.088 bayt oldu. Fiziksel çerçeve, süreç, soket ve TCP sayaçları başlangıca döndü.

İkinci C ölçümünde QMP, on dosya turunda `kem_global_bolge` kapasitesini 3.267.088 → 7.068.176 bayt, kullanılan veriyi 3.094.344 → 6.926.040 bayt olarak ölçtü. Küresel bölgenin kapasite farkı, o koşumdaki 3.869.456 bayt canlı heap artışının yaklaşık %98'ini açıklıyor. Küresel bölgedeki tahsislerin hangi çağrılardan kaldığı ayrıştırılmadı. 1.000 tur hedefinde C 67 turdan sonra dosya hatası verdi, self-host tahsis paniği verdi. Self-host 1.000 süreç ölçümünde heap 2.064.432 → 2.261.248 bayt oldu.

Dalga 26'nın ilk profil ikilisinde de artış ölçüldü. Aynı testle on FAT32 turu 3.441.440 → 7.310.896 bayt, 1.000 süreç 1.473.920 → 1.539.504 bayt canlı heap verdi. İki taban ölçümünde boş çerçeve 45.398, üç tablo sıfırda kaldı.

ARM'da FAT32 oluşturma–okuma–silme çevrimi C ile 251 tamamlanmış turdan sonra hata verdi. Canlı heap 1.240.624 → 16.521.696 bayt oldu. Self-host 232 tamamlanmış turdan sonra tahsis paniği verdi. Son tamamlanmış onluk örnekte canlı heap 16.128.320 bayttı. İki koşumda 256 boş çerçeve ve 0 etkin süreç korundu.

## C26-012 — 30 dakikalık karışık yükün kesilmesi

Kısa karışık yük iki derleyiciyle tamamlandı. 1.800 saniyelik denemede C konuğu 29.314.592 bayt heap üst sınırından sonra dosya alt komutunda çıkış 21 verdi. Self-host 29.175.216 bayttan sonra `dizi buyutulemedi (tahsis basarisiz)` paniğine düştü. İki koşum 1.800 saniyeden önce kırmızı verdi.
