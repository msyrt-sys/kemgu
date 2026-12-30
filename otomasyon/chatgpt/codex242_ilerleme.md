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
