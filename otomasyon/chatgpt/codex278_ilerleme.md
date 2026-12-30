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
