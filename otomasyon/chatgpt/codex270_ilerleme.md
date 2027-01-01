# Dalga 270 ilerleme

31 Aralık 2026 TSİ. Başlangıç 00.03, taban h0/k121 (0cb08bb52),
görev 4020bd864. Seri QEMU TCG, make -j1, elle deneyler sinirli.sh altında.
Tam, geniş ve dayanıklılık takımları paralel koşum eki gereği kapsam dışı.

1. 00.08 · Taban calistir_masa261 48/48 ve ikinci açılış geçti.
   Üretim ELF ARM64 1.369.392, x86_64 1.556.168 bayt.
   İlk test 1024 / 1,25 için 820 sütun bekliyordu. Son fiziksel
   piksel 1023, karşılığı 818 olduğundan 819 sütun var. Beklentiyi
   düzeltip erken çıkış tanısı ekledim. İkinci koşu 29,27 sn, 399/400.
   62. açılışta RET270 62 17, Dosyalar düğme indisi 7. Seçici
   (python3 -B tools/kapi/kapi_secici.py --taban 0cb08bb52) test_tumu
   önerdi, çalıştırılmadı.

2. 00.10 · Sığmayan dosya işlemleri başlıkta. 31,13 sn, 400/400.
   512 mantıksal pikselde 7 yerine 10 düğme. Bozma için önceki
   yerleşim 17 verdi. Seçici test_tumu. İlk PC ölçümünde altı nesne
   eksikti. X86_KAHIN_ON nesnelerini yerel make ile hazırladım.

3. 00.12 · %100 → %150 → %200 → %125 → %100, sol yarıya döşeli
   terminal ile Ayarlar. Önce sabit (399,235) noktasında iki geçişte
   imleç kaydı ve son iki oran yanlış çıktı (28,08 sn). Fiziksel
   koordinat saklanınca ve %125 sunumu eklenince 31,45 sn, 5 RAMFB
   karesi ve 400/400 geçti. Seçici test_tumu. Ortak ayar çözücüsü
   %125 kabul etmediğinden bu oran yalnız oturumda geçerli.

4. 00.13 · x86_64 TCG 2560×1440, gerçek GOP. İlk hız ölçümünde
   %125 eski %200 yatay tekrarı kullanıyor, karşılaştırmadan çıkarıldı.
   Doğru sürümde sırasıyla 9.730.846, 91.444.935, 72.540.121,
   49.488.744 komut. QMP görüntüsü eklendikten sonra dört sayı aynı
   (25,60 sn). Ölçekli üç kare ek turlara seçildi. Seçici test_tumu.

5. 00.14 · Üç yazı alanı × beş kare PSF ile eşit. Yazı ve Tema
   satır tabanları 24 mantıksal piksel aralıklı. Üç ölçekli karede
   dört başlangıç evresi ve kırpılmış alt kenar renk renk eşit.
   %125 sırasında saat değişikliği yazıldı, yeniden okunan ayar
   %200 ve +180 dk. İlk koşuda Python desen adı yerel değişkenle
   çakıştı. Düzeltilmiş koşu 5,84 sn (ELF isabeti). Seçici test_tumu.

6. 00.15 · calistir_olcek270 rc 0, hazır ARM çekirdeği ve ELF ile
   7,35 sn. Doğrudan soğuk sınama 30,20 sn. 60 sn sınırı. Kapı,
   ARM eşlik zincirinde. İlk kırmızılar 62/17, imlec ve oran.

Ek tur 2 · 00.15 · %125, %150 ve %200 için hizalı piksel çiftleri.
GOP 27,01 sn. Sırasıyla 17.755.004, 44.352.230 ve 17.715.558 komut.
%100 yine 9.730.846. QMP ile alınan dört RGB özeti ilk turla eşit.

Ek tur 3 · 00.17 · %150'de tek adımlı kaynağın ilk pikselini
ayırdım. Üç oranda döngü sınırlarını dışarı aldım. 32,21 sn.
Sırasıyla 15.437.912, 18.015.993 ve 13.372.097 komut.
Dört QMP RGB özeti yine eşit. calistir_olcek270 43,33 sn, geçti.
Haritanın ilk kontrolü 05 ile yinelenen deseni reddetti. 200 zaten
aynı kaynağı ARM zincirine bağladığı için fazla satırı kaldırdım.
Düzeltmeden sonra 13 hedef seçildi. Şemsiyeler yerine paralel koşum
ekinin sınırlı liste kuralını uyguladım.

00.19 · İlk bozma deneyi 41 yerleşim hatası yakaladı. %150'de
özel şerit denetimi sessizdi. 1280 pikselin mantıksal karşılığı
853 olduğundan bir eklemek adımı çift yapıyordu. Adımı en düşük
bit ile tek yaptım. İkinci deneme 31,15 sn, KIRMIZI270 10 bozma.
Saat başlığı 6, Dosyalar 17 ve Düzenle 40. Döşemeyi sağa çekmek
pencere, fiziksel x'i sıfırlamak imlec, ortak oranı 150 yazmak
kayit verdi. Yazıyı bir satır kaydırınca (129,168), üç paketli
yazmayı bozunca %125 (8,762), %150 (6,755), %200 (2,738)
ayrıldı. Ardından temiz kapı 43,02 sn, 400/400 ve 5/5. Üretim
boyutları 44,86 sn, ARM64 1.365.296 ve PC 1.556.168 bayt.

### Masaüstü regresyonları

Seri komut `make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 HEDEF`.
Hazır işareti ilk ARM çekirdek yapımından sonra kullanıldı. Bu bölümde
bütün hedefler rc 0 ile bitti. Atlanan hedef yok.

| Hedef | Saniye | Sonuç |
|---|---:|---|
| calistir_olcek270 | 43,02 | 400 açılış, beş kare |
| calistir_masa261 | 40,81 | 48/48, ikinci açılış ve FAT |
| calistir_masa254 | 29,79 | 42/42 ve FAT |
| calistir_masa248 | 60,14 | 7 ölçüm, 1000 aç-kapa ve 27 bozma |
| calistir_x86_masa100 | 80,03 | x86_64 masaüstü ve izleyici |
| calistir_masa139 | 121,94 | 144 GOP karesi ve 68 tek piksel bozması |
| calistir_chatgpt_kopru | 77,31 | Kart ve 323 test |

### Ek x86_64 denetimleri

00.29 · Beş gerçek GOP açılışında 400 başlık ve 540 araç etiketi
PSF ile eşleşti (73,97 sn). Her etiketin tek pikselini değiştirip
karşılaştırmayı yineleyen sürüm 940/940 bozmayı yakaladı (72,59 sn).
2560×1440'ta maliyet deneyi dört görüntü ve dört komut sınırını
geçti, sekiz bozmayı yakaladı (8,57 sn). İki betik de rc 0.
Belge aracı kök ve belgeler/ altındaki Markdown dosyalarını tarıyor.
Yeni belgeler docs/drivers/ altında olduğundan envanter yalnız başlık
içeriyor. [Bulgular](../../docs/drivers/codex270_bulgular.md) üç
sorunun küçük örneklerine ve yamalarına bağlanıyor.

### Kapanış

00.31 · Harita satırlarını ve dayandıkları dosyaları commit'ledikten
sonra seçici 13 hedef bildirdi. Şemsiye hedefleri çalıştırmadan paralel
koşum ekindeki listeyle devam ettim. `python3 -B tools/sabotaj/denetle.py --yaz`
ve `make -j1 uretilenler_yenile` birer kez çalıştı. Yüzey haritasında
496 → 497 kapı, sabotaj envanterinde 1195 → 1211 kayıt. Yeni 16
dolaylı çağrı statik çözülemiyor. Kaynak dönüşümleri geçici ELF
üretilirken ve konukta sınandı.

| Hedef | Saniye | Sonuç |
|---|---:|---|
| calistir_olcek270 | 5,97 | Önbellekle 400/400, geçiş hatası yok |
| calistir_sabotaj158 | 3,69 | 23 test, 1211 kayıt, 482 çözülemedi, 0 hata |
| calistir_kapi_kayit | 5,33 | 1383 canlı satır, 1075 ayrı kapı |
| calistir_kapi178 | 6,02 | 10 test, 4 bozma |
| calistir_kapi_kapsam | 2,76 | 631/631 |
| calistir_uretilenler | 8,98 | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 2,27 | 163 belge |
| calistir_tarif_tasinabilir | 0,46 | 238 dosya |
| lint | 16,89 | Uyarı yok |

İki tablodaki 15 farklı hedefin hepsi rc 0, atlanan hedef yok.
Sabotaj158 geniş koşum kaydı bulamadı. Yerleşim, ölçüm yaşı ve
kaynak farkının doğrulanması entegrasyona kaldı. Tam, geniş ve
dayanıklılık takımları çalıştırılmadı.

Görev commit'ine göre 19 yol kapsamda. `git diff --check 0cb08bb52`
temiz. Görev dosyası, derleyici, kök Makefile ve dal adı değişmedi.
Yalnız iki üretilen tablo son ayrı commit'te. Push, PR ve birleştirme yok.
