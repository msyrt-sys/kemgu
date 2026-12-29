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
