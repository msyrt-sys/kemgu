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

6. Ölçüm, 00.08–00.12. 9 ve 31 çift, tek vCPU KVM, Linux ve konuk CPU
   12'de. 31 çiftte sıcak 4 KiB 656 ns (0,84 kat), sıcak 1 MiB
   86 368 ns (0,60 kat). İlk okumada çift oranlarının ortancaları
   0,922 ve 0,992. Dokuz çiftlik ek sıcak dizin 8 670 ns (1,54 kat).
   İlk tur dahil 186 dizin ölçüsü hedef dışında kaldı. Başlatma ve
   soğuk okuma değişkenliği bulgularda. TCG'de tüm disk komutu
   165 → 92 istek, 103 653 503 → 50 174 088 komut. Dizin ve yazma
   40 yazım, 24 flush korundu. ARM dosya sisteminde 50 kesinti,
   3 yetim küme onarımı, çapraz zincirde yazma reddi geçti.

## Kapanış

30 Aralık 00.10–00.37 TRT. calistir_kesinti adlı tek bir hedef yok.
calistir_bm_x86_v1_kesinti, kesinti93, calistir_x86_bolum_kesinti
(80 ve 81 tohumlarında 10'ar kesim, 22 flush), dalga49-arm-fs geçti.
calistir_ext2_meta, calistir_ext2_buyuk, calistir_ext2_vfs ve
calistir_dalga28_arm_ext2 geçti. Normal ARM çekirdeği ve SMP geçti.

Kapanışta python3 -B tools/sabotaj/denetle.py --yaz ile dört aday
ve make -j1 uretilenler_yenile ile bir yüzey haritası yenilendi.
Sabotaj158 toplam 850 kayıt, 125 otomatik çözülemeyen, 0 hata.
Dalga 193'ün dört dinamik dönüşümü de otomatik çözülemeyenler arasında.
Bozma sonuçları ayrıca QEMU'da doğrulandı. İlk belge bağları koşusu
iki sürücü raporunu fazla buldu. Envanter yalnız kök ve belgeler
altındaki Markdown dosyalarını kabul ediyor. Dalga 186 gibi başlıkla
bırakıldı. calistir_belge_baglari ve calistir_belge154 tekrar geçti.

00.14–00.36 make -j1 -k test_secili TABAN=codex/dalga186 geçti.
18 hedef. Son önbellek kapısı 7,98 sn. HIZOS186 kapalı, HIZ173,
omur140 ve calistir_chatgpt_kopru geçti. ARM SMP 1/2/4/8 vCPU geçti.
Ayrı paralel hız deneyi OLCULEMEDI CPU=1.00 hızlanma 1,412
(eşik 1,50). Üst bellek, RAM koşulu nedeniyle atlandı. Çekirdek
tahsisleri için 64 MiB sonucu ayrı deneydir. KVM ve TCG sınırları,
açık tanıtıcı ve x86_64 üretim yolu istisnaları bulgulardadır.

Kök ve tests/drivers/Makefile.drivers birlikte, -j1 ile
calistir_sabotaj158, calistir_kapi_kayit, calistir_kapi178,
calistir_kapi_kapsam, calistir_kapi_butcesi, calistir_uretilenler,
calistir_tarif_tasinabilir ve lint geçti. Koşucu birim sınamalarında
bir atlama raporlandı. Yalnız belirtilen kapılar ve seçici çalıştırıldı.
Görev metninde ayrı bir ek havuz listesi yok. Derleyici kusuru
saptanmadı. 52d851d77'den itibaren değişen 22 dosya izinli.
Tabana karşı tek ek yol başlangıçtaki görev metni, içeriği korunuyor.
