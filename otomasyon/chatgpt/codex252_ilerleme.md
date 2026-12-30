# Dalga 252 · Dil kılavuzu

30 Aralık 2026, ARM64 Linux, başlangıç 19.19 TSİ. İlk commit
`22f568a38`, ebeveyn `h0/k120` (`973a9b0c1`). Seçimde görev commit'i
taban alındı. Her seçimden önce liste denetlendi. Paylaşımlı koşumda
tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. **19.28 · Bölümler** — Çay ocağı örneğinde 10 program. Bellek
   sınırıyla `python3 -B tools/belge/ornek_denetle.py belgeler/kilavuz/README.md`
   10/10 çıktı. Kopyada üst sınırı dahil etmek 4 ve çıkış 0 yerine
   5 ve çıkış 1 verdi. `make -j2 test_secili TABAN=22f568a38` iki
   hedefle geçti. Belge 9/9, QEMU BELGE15 8 kaynak ve 178 komut.

2. **Sık hatalar** — On bölümde 10 ret, toplam 11 tanı başlığı.
   Modülde T041 ardından T002 geldi. Örnek denetimi 10 kabul ve
   10 ret verdi. Kopyada tırnakları kaldırınca T001 bekleyen kapı
   çıkış 0 gördü ve düştü. Aynı seçili iki kapı yine geçti.
