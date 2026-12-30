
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
