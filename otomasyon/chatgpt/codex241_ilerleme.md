# Dalga 241 ilerleme notu

30 Aralık 2026, başlangıç 16.05 TSİ. Taban `h0/k119-onar` (f88e6c9c5),
görev 1631bc81f. Dal `codex/dalga241`. Ölçümler aarch64 konakta,
x86_64 TCG ve OVMF ile. Her make çağrısı tek işli. Tam, geniş ve
dayanıklılık takımları paralel koşum eki gereği kapalı.

- 1 · Taban 75 sn, üç hata. UART 78/10 ve sıcak blok için CR3,
  boy, yeniden kullanım ve çıkış denetimi e8a0e69fe. Harita eklendi.
  `make -j1 test_secili TABAN=h0/k119-onar` 10 hedef seçti.
  GPT ve MBR geçti.
- 2 · Taban 167 sn, kesilmeyen yazının seri dökümü eksik.
  İki ölçümde de 22 yazma, 87 sektör ve kabuğa dönüşte 3 ek yazma.
  Sayaç ve kapanış düzeltmesi 6160f13ab.
- 3 · HIZ174 fd izleri, HIZ175 bölüm sayıları ve HIZ180 sabit
  dal giderleri 61efa1b4c. Üçü birlikte 9 sn, çıkış 0.
  HIZ187 ilk JSON ölçümünde duruyordu. 08ccda41f sonrasında
  eski 15 bozmanın hepsi yakalandı (13 sn). P010 için C241-001.
- 4 · HIZ195 tabanda geçti. 502.500 girdi, 11 komut tavanı,
  9 farklı bozma ve 25 bit deneyi. Eşleşmesi eksik satır bulunmadı.
- 5 · Atölye kılavuzunun dizin ve okuyucu bağı 2caf39b45.
  Belge154 yedi hatadan sıfıra indi. 26 bozma yakalandı, 7 sn.
