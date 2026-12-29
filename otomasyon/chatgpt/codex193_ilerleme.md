# Dalga 193 çalışma günlüğü

Taban e9a4b9bc6, görev 52d851d77. Başlangıç 29 Aralık 2026 23.33 TRT.
Paralel koşum kuralı gereği tam, geniş ve dayanıklılık takımları çalıştırılmadı.
Seçicinin tam takıma döndüğü yerde yalnız bölüm kapıları çalıştırılır.

1. Tasarım ve taban ölçümü. ARM TCG, HIZOS186 OK 126852.
   Disk 151 okuma, 2 144 768 bayt, 108 439 635 komut. Dizin ve dört
   oluştur/sil 59 okuma, 40 yazma, 24 flush, 13 726 235 komut.
   Bölüm 1 test_secili TABAN=codex/dalga186 (23.35–23.41), belge15 geçti.
   Kayıt denetimi henüz git dizinine eklenmemiş yolları ölü saydı. Harita
   parçalarını tüketicileriyle birlikte ekleyeceğim.

2. Yazma politikası, 23.42–23.48. Mevcut OUT ve flush sırası korundu.
   İlk sonraki erişimde bağ ve yazım sayaçlarıyla tüm takma adlar düşüyor.
   Başarısız OUT da yazım sayacını ilerletiyor. Ad tablosu ve havuz
   açılışta kuruluyor. x86_64 TCG deneyinde normal çıkış 0, 11 bozma
   3, 4, 8, 9, 10, 13–18 kodlarıyla kırmızı. İlk BIOS denemesinde
   rodata girişin önüne konmuştu. Bağlayıcı sırası düzeltildi.
   test_secili TABAN=codex/dalga186 geçti (9 hedef, ilk bölümdeki
   kayıt ve seçici dahil). HIZOS186 OK 126852. Üst bellek deneyi
   1 GiB ve altında kendi koşulu gereği çalışmıyor.

3. Tutarlılık, 23.49–23.52. İki ayrı açılışta 1 ve 2 vCPU, ayrı PID,
   yazma, kısaltma, taşıma, silme, yeniden yaratma, olumsuz ad,
   EIO (QMP 1 hata, bağımsız FAT okuyucusunda A), kapalı kip.
   calistir_onbellek193 7,97 sn. Her açık koşuda 260 sayfa isabeti,
   7 yer değiştirme, 1 önden okuma. calistir_hizos186 kapalı kipte geçti.
   test_secili TABAN=codex/dalga186 sunucu etkin alanı 248 → 264 → 248
   olduğu için omur140'ta durdu. Aynı imajda hedef tek başına tüm
   sütunlarda sıfır sapmayla geçti. calistir_uretilenler yeni kapı
   nedeniyle yüzey haritasını bayat buldu. Yenileme yalnız kapanışta.

4. Okuma yolu, 23.52–23.58. Tek CPU'da eşlenmiş aralık ve aynı kök
   bağlamında 67 kısa yol isabeti, SMP'de 0. Sınırı aşan ve hizasız
   okumalar, EOF, EFAULT ve önden okuma geçti. test_secili
   TABAN=codex/dalga186 ARM SMP, yığın, sürücü ve SSH sonrasında bayat
   KAPI_YUZEY_HARITASI nedeniyle durdu. SMP paralel hız satırı
   OLCULEMEDI CPU=1.00 1.273, işlevsel sonuçlar geçti.

5. Bellek, 23.58–00.08. test_secili TABAN=codex/dalga186 koşusunda
   SMP işlevleri geçti, paralel hız OLCULEMEDI CPU=0.99 1.363.
   omur140 sunucu etkin alanında 556. örnekte 248 → 264 → 248 sapması
   görüldü. Önbellek açık ve kapalıyken iki büyük dosya ve TCP'den sonra
   masaüstü ELF yüklemesi öbeği tüketti. Çözüm olarak havuz EL1'in
   öbek dışındaki sabit alanına taşındı. Büyük ELF ikinci dilim tamponu
   olmadan, FAT imleciyle yükleniyor. Aynı sırada masaüstü ve terminal
   geçti, 3 584 çerçevenin tümü döndü. 64 MiB ana imajda taban da ilk
   isteme gelemedi. Ayrı 64 MiB çekirdekte 32 sayfa, 224 tahliye ve
   sonraki 8 MiB tahsis geçti. calistir_onbellek193 9,58 sn, iki kipte
   803 sayfa isabeti, 460 yer değiştirme, ayırmada nesil yenilendi.
   HIZ173 35 ölçüm, 16 olumsuz denetim geçti. OVMF v1-kesinti 10 tur,
   kesinti93 11–13 noktaları ve yeniden açma geçti.
   Yeni çekirdekte omur140 bütün sütunlarda sıfır sapmayla geçti.
   ARM FAT kabuğu, FAT32, hız174 ve kapalı 186 da geçti. Yedi ayrı
   ARM64 bozması beklenen 14, 15, 17, 20, 21, 34, 32 kodlarını verdi.
