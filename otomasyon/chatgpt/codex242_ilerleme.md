# Dalga 242 ilerleme

30 Aralık 2026, 16.05 TSİ. Taban f88e6c9c5, görev b5c83d170.
Tek QEMU, make en çok -j2. Seçiciyi önce çalıştırmadan sorguladım.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. 16.10 · ARM64 eski 210 ölçümü 210099 komut. KEMGU ve Linux için
   iki mimaride üçer TCG açılışı, dört pencere ve yarım boru turu.
   Üç bozuk ELF reddedildi. Çocuk çıkışını pencere dışına aldım.
   Seçici yeni dosyaları eşleyemedi ve test_tumu seçti. Koşulmadı.
2. 16.10 · Pencere başına ilk on simge codex242_ilk.tsv içinde.
   Büyük ELF Linux oranı ARM64 2,48 ve x86 2,70. En büyük iki
   kalem ael_parca ve memcpy. Seçim yine test_tumu, koşulmadı.
3. 16.11 · calistir_kem_os_arm ve iki yükleyici penceresi yeşil.
   Büyük ELF pencere toplamları ARM64 3410368 → 1882120, PC
   3362455 → 656774. X izni tek başına, ters mimari ve kısa başlık
   reddedildi. Seçim test_tumu, koşulmadı.
4. 16.14 · İlk 250 dizinin ham UART çıktısı cmp ile eşit, 4206 bayt.
   kb_* + bm_esit + kem_nul_ara toplamı 13858513 → 8120571.
   PC süreç penceresi 401016, boru ve boş çağrı sınandı. Seçici
   test_tumu istedi, koşulmadı.
5. 16.15 · 40 FAT betiği × 250 rastgele dizi. f88e6c9c5 ve yeni
   çekirdek, Python beklentileri ve ham UART cmp eşit, 177858 bayt.
   Açılış dahil 23,23 ve 19,12 sn. Seçim test_tumu, koşulmadı.
6. 16.17 · calistir_surec242 yeşil, hazır ARM görüntüsüyle 26,65 sn.
   Sayaç boş, yalnız kullanıcı ve tavan sınırı için 24 kırmızı.
   Gerçek ARM konuğunda geçersiz örnekleri geçerli çocukla değiştirme
   2/3/4, büyük ELF son bayt bozması 6 verdi. Taban görüntüleri
   ARM büyük 3410368 ve PC süreç 457720 ile kırmızı. Yalnız konuk
   betiğinde D0000 → F0000 ilk satırda yakalandı. Seçim test_tumu.

Ek havuz, ikinci tur · 16.19. İlk turdan sonra Linux'a göre en yüksek
üç oran ARM büyük, ARM boş süreç ve x86 boş çağrı. Toplu çerçeve
ayırma ve sahip tablosuna üst sınırla 1882120 → 1762868 ve
1670986 → 1503338. x86 üst çağrı aralığını vekile doğrudan
göndermek 114700 → 107020. ARM 42 işaret ve iki mimari yeşil.
Harita çakışması ayrıştırıldı. x86 süreç dosyasının ana kuralı
yok, seçici test_tumu döndürüyor.

Ek havuz, üçüncü tur · 16.21. Süreç kaydındaki tam satırlar DC ZVA,
uçlar sözcüklerle. Tek dolu yuvada çocuksuz tur. x86 üst aralık
süre sayacının içinde vekile gider. ARM 64 KiB tek okumada
1762868 → 1719048 (%2,49, diğer değişikliklerle birlikte), geri alındı.
Son durumda ARM OS ve üçer TCG açılışı geçti. PC ad, uzantı ve
bulunmayan komut da sınandı. Seçim test_tumu, koşulmadı.
