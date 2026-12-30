# Dalga 274 ilerleme kaydı

31 Aralık 2026 TSİ, başlangıç 01.21. h0/k121 fcaaea2be, görev
3ab0a7f5b. Yerel TCG, make -j1, elle çalıştırmalar sinirli.sh altında.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok.
Seçici için görev commit'i kullanıldı. Şemsiye veya tam takım
önerisinde yalnız istenen bölüm ve teslim kapıları çalıştırıldı.

1. [Kayıt listesi](../../docs/drivers/codex274_ayarlar.md) hazır.
   Taban ARM64 ELF 1.370.056, x86_64 ELF 1.560.632 bayt.
   calistir_olcek270 400/400, çekirdek dahil 60,98 sn.
   calistir_x86_masa100 geçti, dört iş 145,28 sn. test_secili iki belge kapısını seçti.
   test_secili TABAN=3ab0a7f5b geçti, 263,63 sn, 9/9 kol, 178 komut.

2. 01.29 · Önceki okuyucu %200 görüyor. Masaüstü aynı dosyanın
   yorum satırından %125'i uyguluyor. İlk iki mimarili deneme 35,09 sn,
   her birinde yazma ve tekrar açma başarılı. Açık %100 ile ayarı
   bulunmayan makineyi ayırdım. Seçici dokuz hedef ve iki şemsiye verdi.
   calistir_olcek270 400/400 geçti. Çekirdek dahil 61,46 sn.

3. 01.30 · İki gerçek açılış × iki mimari ve konakta FAT denetimi
   40,39 sn geçti. İlk PC denemesinde klavye için özel kayıt
   bekledim. Hesapsız PC ortak dosyayı kullanıyor. İkinci denemede
   US düzende komuttaki eğik çizgi değişti. Dalga 43'ün US tuşlarını
   kullandım. ARM'de klavye kaydı F11'i siliyordu. İlk FAT'ta tema
   satırı yoktu. Düzeltmeden sonra iki diskte de tema=otomatik.
   Seçici eşlenmemiş yeni dizin için test_tumu önerdi, koşulmadı.
