# Dalga 278 ilerleme kaydı

31 Aralık 2026, TSİ. h0/k121 e27680137, görev ve seçim tabanı
9f1d15994. Yerel TCG, seri make. Paralel ek gereği tam, geniş ve
dayanıklılık takımı yok. Şemsiye seçilirse bölüm kapıları kullanılır.

1. 02.40 · [Erişim envanteri](../../docs/drivers/codex278_erisim.md).
   Üretim ELF boyu x86_64 1.565.104, ARM64 1.374.808 bayt.
   make -j1 test_secili TABAN=9f1d15994 geçti. 383 sn, iki hedef,
   9/9 kol, 178 komut, atlama yok. calistir_kem_os_arm geçti.

2. 02.49 · Alt+Insert, işaretçi, onay seçimi, sayaçta seçim korunumu.
   Taban QEMU iki düğmede de 0x223042 döndürdü. Yeni ARM64 üretim
   ELF'i ile 2/2 iş, beş RGB kontrolü, 31 sn. Tek virtio klavye.
   Yedi uygulama kolu aynı oturum yazımını paylaşıyor.
   Seçici yeni klasörü tanımıyor, test_tumu önerdi. Koşulmadı.

3. 02.49 · Üç pencerede ters geçiş, taşıma, boyutlama, küçültme,
   geri getirme, Tab ve ters Tab, Esc ve seçili çarpıdan kapatma.
   Üretim ELF'i ile 3/3 iş, toplam 12 RGB kontrolü. Seçici test_tumu
   önerdi, paralel ek nedeniyle çalıştırılmadı.

4. 02.50 · Menüde ters sekme, Dosyalar ve çöpte ayrı F1, Super+F1
   ve yardım penceresinden küçültme geçti. Üretim ARM64 QEMU
   4/4, 27 sn. Seçici test_tumu önerdi. Önceki bölüm 28 sn.

5. 02.52 · Gerçek virtio tuşlarıyla Ctrl+S (Q ve F), F'de Alt+A,
   kirli belgede H ve E, güç sorusunda ğ reddi ve H geçti. İlk test
   F düzenindeki S için yanlışlıkla nokta gönderdi. Sürücü tablosu
   Set 1 kodu 50, QMP m. Düzeltilmiş test 5/5, 5 sn (ELF isabeti).
   Üretim PC ELF 1.569.272 bayt. Seçici test_tumu önerdi.

6. 02.56 · calistir_klavye278 5/5, 7 sn. İlk sürüklemede artı
   imleci başlık metnini örttü. Tutma noktası metnin sağına alındı.
   query-mice boş. Tablet eklenince QEMU Virtio Tablet reddedildi.
   Geçici konukta altı bozma (ters sekme, 64 ve 1 piksel, sol ok,
   harf, ters menü) 15 işte yedi ret verdi. Asıl konukta 15/15.
   İlk ölçümde Dalga 261 ikinci açılış dalına girildi, saat dilimi
   girdisi eklendi. Bozma aracında ikinci QMP dizini ayrıldı.
   Harita commit'i 0f1bce13e sonrasında seçici 17 hedef döndürdü.
   ARM ve x86 şemsiyeleri yerine kapanış listesi kullanılıyor.

Ek tur 2 · 02.57 · 13/13, 30 sn. En yüksek üç işten soru
6.072.195 → 1.539.848, Sol 5.846.279 → 37.078, Tab
5.846.275 → 37.074 komut. calistir_klavye278 5/5, 34 sn.

Ek tur 3 · 02.59 · 13/13, 30 sn. İleri 5.565.748 → 238.080,
geri 5.565.744 → 238.076, başlık 5.553.728 → 234.807 komut.
calistir_klavye278 5/5, 31 sn. Ek menü sınaması 15/15, 4 sn.
İki web penceresi de başlık odaklıyken 8 piksel sağa taşındı.

03.03 · Kısmi çizim denetimi. İlk karşılaştırma 12/13.
Sıfırlama sorusunda ilk fark (120, 132) oldu. Açılan kutu
metin istemi sanıldığından tam çizim araç çubuğunu değiştiriyordu.
İstem bayrağı düzeltildi. Yeniden 13/13 kare aynı. İki alandan da
birer satır eksiltilince dört başlık karesinde (860, 120), dört
düğme karesinde (506, 425) fark görüldü. Kare çifti başına
3.072.000 RGB baytı, 62 sn (asıl ve bozuk konuk birlikte).

03.04 · Yol166 ilk denemede masa_yurut içinde üçüncü
masa_tus_yolla noktasını reddetti. E ve H tek gönderimde birleştirildi.
Denetleyiciye dokunulmadı. 35/35 grup ve durum programı geçti.

03.06 · ARM64 Shift+PrintScreen denemesinde iki klavye olayı
kayıp sayıldı (C278-003). Super+Shift+F12 yoluyla klavyeden sürükleme,
seçim kenarı ve FAT'taki ekran_001.png geçti. PNG boyutu 65 × 17.
Yeni kapıda altı grup ve 13 RGB kontrolü var. İki çalıştırma da
8 sn sürdü. Üretim ELF'leri x86_64 1.569.352, ARM64 1.375.088 bayt.

03.07 · Başlangıçtaki Ayarlar karesini ilk sayaçtan önce bütünüyle
çizip üç turu aynı araçla tekrarladım. 0f1bce13e, 10d29525f ve
son masaüstü kaynağı (04d1b3dc1) sırasıyla 51.913.546, 24.144.837,
2.838.117 komut verdi. Toplam 39/39 iş, 81 sn. Ön kayıtlardaki
küçük farklar kazanç olarak sayılmadı. Sonuç tablosu yeniden
ölçülen değerleri kullanıyor.
