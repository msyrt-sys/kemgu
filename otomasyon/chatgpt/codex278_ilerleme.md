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

03.11 · Ayar274 iki kez x86 aşamasında 60 sn sınırına geldi.
Aynı kapı, aynı sınır ve önbellekte hazır ELF ile 29 sn'de iki
mimaride geçti. C278-001 için ayrıca taban ve yeni ARM ELF'ini
karşılaştırdım. Geçici kaynak adı masaustu.kem olmalı. İlk denemede
bağlama yardımcıları eklenmedi. Hata kutusu farklı renk kullanıyor
ve bu konukta “Kapatma desteklenmiyor.” metnini veriyor. Doğru
renklerle eski ve yeni davranış ayrı ayrı okundu (7 sn).

03.12–03.14 · İlk envanter yazımı Sabotaj108 Alt+Sol kalıbı
bulunmadığı için dosyaya yazmadan durdu. Başlık koşulunu içerik
koşulunun dışına aldım. a2720cd37 sonrası eski bozma yine tek bir
gerçek geçmiş kararını değiştiriyor. İki web penceresi dahil 15/15
uygulama ve kesit sınaması 3 sn'de geçti. Aynı 13 işin son ölçümü
2.836.935 komut, 25 sn. 04d1b3dc1 ile fark %3'ün altında.
[Bulgu tablosu](../../docs/drivers/codex278_bulgular.md) bu son
ölçümü içeriyor. x86_64 ve ARM64 boyları değişmedi.

Ön denetimde bayat görünen Sabotaj158 envanteri yalnız
`python3 -B tools/sabotaj/denetle.py --yaz` ile yenilendi.
`olcum.py` içindeki dolaylı çağrı için bir aday satırı eklendi.
Geniş takımın ölçülmüş kaydı yok. Yerleşim, yaş ve kaynak farkı
bu denetimle doğrulanamadı. `make -j1 uretilenler_yenile` bir kez
çalıştı. 65 dosyadan yalnız kapı yüzey haritası değişti (505 → 506).
Genel kılavuzun kaydı codex220_belgeler.tsv satır 9'da mevcut.
Yeni genel okur belgesi olmadığından 278 envanteri yalnız başlıktır.

## Kapanış · 03.18 TSİ

17 hedef geçti. Eksik hedef ve atlama yok. Süreler saniye cinsindendir.
Kök ve sürücü tarifleri birlikte, make -j1, D84_ARM_HAZIR=1 ile
önceden oluşturulan ARM64 çekirdeği kullanıldı. Yalnız QEMU TCG,
eşzamanlı en fazla iki konuk. Her adımın son başarılı koşumu aşağıda.

| Hedef | sn | Sonuç |
|---|---:|---|
| calistir_klavye278 | 53 | 6/6, 13 RGB, PSF, PNG ve FAT, ELF yeniden derlendi |
| calistir_masa261 | 10 | 48/48, 10 tam kare, FAT ve ikinci açılış |
| calistir_masa254 | 52 | 42/42 ve FAT |
| calistir_masa248 | 59 | 7 ölçüm, 1.000 aç-kapa, 27 bozma |
| calistir_olcek270 | 9 | 400/400 |
| calistir_ayar274 | 37 | ARM64 ve x86_64, yazma, okuma, sıfırlama ve bozuk girdi |
| calistir_yol166 | 2 | 35 çağrı ve atama grubu, durum programı |
| calistir_x86_masa100 | 96 | Terminal, dosya, ayar ve izleyici |
| calistir_sabotaj158 | 6 | 23 test, 1.230 kayıt, 501 çözülemedi, 0 hata |
| calistir_kapi_kayit | 11 | 1.425 canlı satır, 1.084 kapı, 94 gerekçeli istisna |
| calistir_kapi178 | 7 | 10 test ve 4 bozma |
| calistir_kapi_kapsam | 3 | 631/631 |
| calistir_uretilenler | 14 | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 2 | 163 belge |
| calistir_tarif_tasinabilir | <1 | 247 dosya |
| calistir_chatgpt_kopru | 126 | Dil kartı ve 323 test |
| lint | 27 | Uyarı yok |

calistir_masa261, calistir_olcek270 ilk denemede süre sınırına geldi.
Aynı sınırlarla ve hazır ELF ile tekrar edildi. Son kare deneyi
85 sn, 13/13 eş kare ve 8/8 beklenen fark verdi. Son bozma deneyi
70 sn, tablet reddi ve asıl konukta 16/16 verdi. Yedi kaynak
bozmasıyla geri, hızlı, ince, sol, ters, harf, menü, kesit reddedildi.

Harita satırları, dosyaların ve testlerin commit'lerinden sonra
9f1d15994 ile denetlendi. Seçici 17 hedef önerdi. ARM ve x86
şemsiyeleri için paralel ekte belirtilen yerel kapılar kullanıldı.
Tam, geniş ve dayanıklılık takımları çalıştırılmadı. Sonraki
birleştirme ve teslim takımı entegrasyona ait.

`git diff --check 9f1d15994` temiz. 18 yolun tümü görev kapsamında.
Dal ve ilk görev commit'i değişmedi. Son commit yalnız iki üretilen
tabloya ayrıldı. Push, PR ve birleştirme yapılmadı.
