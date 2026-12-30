
# Dalga 261 ilerleme

30 Aralık 2026, başlangıç 20.50 TSİ. h0/k120 = 808494326, görev a5dd63cd9.
Seri kapılar, hazırlıkta en çok iki derleme, tek QEMU. Bölüm denetimi
için `python3 -B tools/kapi/kapi_secici.py --taban h0/k120` ilk bölümde
`test_tumu` seçti. Paralel koşum eki gereği çalıştırma kipini kullanmadım.
Elle deneylerde `/home/msyrt/sinirli.sh`, TCG ve ELF önbelleği açık.

1. 20.55 · calistir_kem_os_arm geçti. masa231_boy 50 sn, ARM64 1360824,
   x86_64 1547816 bayt. `tests/masa261/masa.py --olc` 27,74 sn,
   41/45. basa_sec, sona_sec, pid ve ters kırmızı. FAT ile ikinci açılış
   yeşil. Kapıyı ürün düzeltmelerinden sonra bağlıyorum.

2. 20.56 · Terminal 14/14, tüm dizi 43/45 (28,33 sn). Shift+Home
   ve Shift+End satır seçiminin çapasını koruyor. Önceki iki kırmızı
   kapandı. Seçici test_tumu önerdi. PID ve ters geçiş hâlâ açık.

3. 21.02 · Sekiz ayar senaryosu geçti. Geçersiz +14:01 ve Esc ilk
   +03:00 değerini korudu. -03:30, US ve Açık, ikinci açılışta geri geldi.
   FAT üzerinde sistem ve kullanıcı kaydı ayrı doğrulandı. Yedi kare
   yeniden çizimle eşit, UTC girişi PSF ile aynı. 43/45, 27,79 sn.
   Seçici test_tumu. Kalıcılıkta ürün yaması gerekmedi.

4. 21.03 · 44/45, 30,40 sn. Seçici test_tumu. Başarılı PID kopyası
   artık durum satırında. Sekiz dolu yuva, onayda Home, Esc, tekrar
   Delete ve Enter, bekleme sonucu 143 ve yedi kalan süreç geçti.
   Kendi PID'si korundu. Bin resim ve bir metin dosyasında End,
   kesik PNG, Esc ile dönüş ve Home geçti. Açık tek madde ters geçiş.

5. 21.04 · Alt basılıyken ters yön, ilkten sona ve sondan başa sarma
   aynı pencere sırasını kullanıyor. Tab, Enter, geri getirme ve iki
   köşeye sürükleme geçti. 48/48 ve sekiz RGB çifti, 29,08 sn.
   Seçici test_tumu.

6. 21.06 · calistir_masa261 31,47 sn (çekirdek dahil), 48/48 ve FAT.
   Önkoşulun seri kaydında RAM ≤1 GiB nedeniyle üst bellek satırı
   atlandı. Yeni kapıda atlama yok. İlk bozma denemesinde Home
   kutuda süzüldü, iç işleyicideki bozma sessiz kaldı. Seçimi onay
   açılırken düşüren bozmayla yedi değişiklik on ret üretti (28,46 sn).
   basa_sec, sona_sec, tavan, asagi, pid, kilit, yakin, ters, ters_sar,
   ileri_sar. İlk tam ölçüm 48/48, 29,37 sn.

Ek tur 2 · 21.08. İlk üç işte komut sayıları eksi 39093695 → 14546930,
gecersiz 34702794 → 10153580, tema 29254337 → 19189774.
Seçici 13 hedef ve şemsiyeler önerdi. Hazır çekirdekle calistir_masa261
29,59 sn, 48/48 ve on RGB çifti. Saat seçili satırı ve istemi PSF ile
sınandı. Ölçüm kipinde kare beklemeleri kapalı.

Ek tur 3 · 21.10. Seçici 13 hedef. İlk denemede her satırda geçmiş
yolu kullanıldı. Sağ alt köşe 24031287 → 25853322, tema 19189774 →
22515677 komuta çıktı. O biçim bırakılmadı. Canlı satırda mevcut dizi
tarayıcısıyla tavan 25008553 → 11252859, sag_alt 24031287 → 22393674,
ters_sar 22305857 → 15150729. Tam kare referansında satır kısaltma
devre dışı. calistir_masa261 hazır çekirdekle 37,68 sn, 48/48 ve
10/10 kare.

### Regresyon ve ek bozmalar

21.10–21.19 · Hazır ARM çekirdeğiyle seri geçiş, tümü rc 0. Atlanan
kapı yok. calistir_masa254 28 sn (42/42 ve FAT), calistir_masa248 62 sn
(7 ölçüm, 1000 aç-kapa, 27 bozma), calistir_x86_masa100 103 sn,
calistir_masa139 125 sn (21 ARM64 adımı, 144 GOP karesi, 68 tek
piksel bozması), dalga43-kilit 64 sn (3131 tik), calistir_chatgpt_kopru
65 sn (kart ve 323 test). masa231_boy 49 sn, ARM 1365064, PC 1551992.

21.21 · Son calistir_masa261 ve boz.py birlikte 157,97 sn. 48/48.
Sekiz davranış bozması ilk on rete kalici ekledi. Geçmişte yazıyı
boş sayınca tavan (106,132), seçimde eski satırı boyamayınca saat
(120,160) ilk farkları yakalandı. 47 senaryo ve 48 satırda yinelenen
tek ad da ayrı ayrı reddedildi. Bozmalar geçici ELF'e uygulandı.

21.22 · Son kâhinle --olc 28,72 sn, 48 iş 417138312 komut. İlk
ölçüme göre %23,29 azalma. Ön denetimde 158 yalnız bayat tabloyu
bildirdi. Belge aracı kök ve belgeler/ altındaki Markdown dosyalarını
kapsıyor, bu nedenle codex261_belgeler.tsv yalnız başlık içeriyor.
[Bulgular](../../docs/drivers/codex261_bulgular.md) üç örneğe bağlanır.

### Kapanış

Harita parçası ve başvurduğu kaynaklar commit'lendikten sonra seçimde
13 kapı görüldü. Şemsiyeler nedeniyle paralel koşum ekindeki sınırlı
listeyi kullandım. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.
`python3 -B tools/sabotaj/denetle.py --yaz` ve
`make -j1 uretilenler_yenile` birer kez çalıştı. Yüzey haritası
485 → 486, sabotaj envanteri 1159 → 1166. Yeni yedi dolaylı dönüşüm
statik çözülemiyor. Çalışırken her dönüşüm tek eşleşme gerektiriyor.

21.23 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1`
ile son geçiş. Bütün hedefler rc 0, atlanan hedef yok. Süreler saniye.

| Hedef | Süre | Kanıt |
|---|---:|---|
| calistir_masa261 | 4 | Önbellekte 48/48, 10 RGB, FAT, ikinci açılış |
| calistir_sabotaj158 | 3 | 23 test, 1166 kayıt, 437 çözülemedi, 0 hata |
| calistir_kapi_kayit | 6 | 1316 canlı satır ve 1064 farklı kapı |
| calistir_kapi178 | 5 | 10 test ve 4 bozma |
| calistir_kapi_kapsam | 2 | 631/631 |
| calistir_uretilenler | 7 | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 2 | 163 belge |
| calistir_tarif_tasinabilir | <1 | 227 dosya |
| lint | 12 | Uyarı yok |

Sabotaj158 geniş koşum kaydı bulunamadığından yerleşim ve ölçüm yaşı
için uyarı verdi. Bu doğrulama entegrasyona kaldı. Yaklaşık 34 dakika.
Görev commit'ine göre 14 yol kapsamda. `git diff --check h0/k120` temiz.
Görev dosyası, derleyici ve kök Makefile değişmedi. Son iki tablo
tek ayrı commit'te. Dal aynı, yerel commit dışında işlem yapılmadı.
