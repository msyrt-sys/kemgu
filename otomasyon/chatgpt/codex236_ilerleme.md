# Dalga 236 ilerlemesi

30 Aralık 2026 TSİ. Taban 10cf87887, görev 3f2ab6808. Paralel koşum
eki gereği seçici önce çalıştırmadan sorgulanır. Tam, geniş ve dayanıklılık
takımları yok. Elle koşulan programlar sinirli.sh altında.

- 14.34 · 1. Hazırlık 24 sn, ilk VirtIO ölçümü 32 sn, ikisi de rc=0.
  16 MiB/yön, 1000 kısa bağ, 0 kayıp, dört bildirim bozması reddedildi.
  LLVM ve llvm-objdump dökümü x86_64'te 20, ARM64'te 24 işlev gösterdi.
  İlk ARM denemesi yalnız x86 simgesi aradığı için durdu. İki giriş adıyla
  denetlendi. Seçici 3f2ab6808 için test_tumu önerdi, çalıştırılmadı.
- 14.38 · 2. Yerinde soket alanları ve salt okuma. x86 dökümünde 20 → 8
  işlev. VirtIO 4,0070 / 7,0870 komut/bayt, kısa 55157, 30 sn, rc=0.
  E1000 kayıp, tekrar, sırasızlık ve 50000 sağlama örneği 9 sn, rc=0.
  Oku gövdesi 0, yanlış sahip 30, hatada erken yazma 32, sarma 33,
  tüketim 34, pencere 35. İlk test adres dönüşümü E002 verdi, geçerli
  gösterici dönüşümüyle yeniden derlendi. Seçici test_tumu, koşulmadı.
- 14.41 · 3. Kurulum, yankı, kapatma 16 ayrı üçlüde sırasıyla 59151,
  40665, 8206 → 37833, 16743, 6932 komut (iki kez 6 sn). 1000 kısa
  bağda yön başına 30907, ag_tcp_adim 5,89 milyon (32 sn). Zamanlayıcı
  bozmaları 42–49, aygıt reddi 51, uygulama 52, sayaç 55 (2 sn, rc=0).
  İlk derleme T002 verdi, koşullu blokla düzeltildi. Seçici test_tumu.
- 14.43 · 4. QEMU E1000, 1/8/32 açık bağ, her düzeyde 256 ayrı yankı.
  Toplanan TCP simgeleri 8649/21902/78981 → 6590/6599/6590 komut.
  Her düzeyde QMP sayımı, sıra ve içerik geçti, sonunda 0 açık yuva.
  İlk derlemede sola kaydırmanın tipi açık yazıldı. Kova çakışması ve
  yüksek bit dahil 7, yeniden uyanma ve saat için 3 yeni bozma. Kayıp
  7 sn, çoklu 6 sn, 26 derlenmiş bozma 4 sn. Seçici test_tumu.
- 14.45 · 5. Üç taban ve üç ilk tur, VirtIO 16 MiB/yön + 1000 kısa
  istek (30–32 sn/koşum, rc=0, SHA-256 eşit, kayıp yok). Ortanca
  4,3798 / 7,2797 / 8929 / 61613 → 3,9990 / 7,0934 / 5976 / 29946.
  Linux imajı yok. Payda Dalga 213, yerel çekirdek verilirse araç aynı
  koşuda ölçüyor. Seçici test_tumu, çalıştırılmadı.
- 14.45 · 6. calistir_ag236 rc=0, 18,93 sn. Dört olumlu program, 26
  derlenmiş bozma ve 15 sayaç bozması. Aynı sayaç denetimi taban ELF'iyle
  rc=1, kısa 51933, 32 bağ 80813. Seçici test_tumu, çalıştırılmadı.
- 14.47 · Ek 2. 16 MiB gönderme 7,0934 → 5,8133. Dolu TX halkasında
  sk_veri 6882054 → 34528, ag_kopya_topla alışta 11801834 → 10767509,
  gönderimde ag_tcp_paket 1393436 → 886578. ag_tcp_girdi adres okuması
  %1,94 kaldığı için geri alındı. Çoklu 6 sn, VirtIO 30 sn. Harita kaydı
  ve kapsam geçti, 214 hedef seçildi, paralel ek gereği topluca koşulmadı.
- 14.54 · Ek 3. Adresleri ilerleten sağlama döngüsü pahalılaştı,
  birleştirilmiş IPv4 çözümünün kazancı %3'ü bulmadı. İkisini çıkardım.
  IPv4 yazımında iki simgenin toplamı 5998794 → 4501974. Son üç ölçüm
  97 sn, ortanca 3,9340 / 5,7406 / 5888 / 30152, 0 düşen. Kurulum,
  yankı ve kapatma 37199 / 15683 / 6936 (7 sn). İlk genişletilmiş kapıda
  testin soket hata kodu ve UDP port türleri T020/T001 verdi. Düzeltilince
  6 olumlu ve 34 bozma beklenen kodlarla geçti (7 sn). Kısa kapının komut
  sınırlarını son ölçümlere göre daralttım. ARM64 imajı 26 sn, rc=0.
