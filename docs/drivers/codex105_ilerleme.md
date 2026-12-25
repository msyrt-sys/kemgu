# Dalga 105 ilerleme notu

25 Aralık 2026, 21.09. Dal `codex/dalga105`, taban `origin/codex/dalga104` (7bac118e). Görev 6c353a2d değişmedi. İlk birleşim 052e3d63 ile `origin/h1/kucukler` (ee6c6aaf). Dört çakışan çıktı üreticiyle kuruldu. Kılavuz testinde aynı yalın imaj sözlüğünü kullanan dalga 104 denetimi korundu.

## A — Betik ve programlar

- 21.19–21.21, `make -j2 -k calistir_kem_os_arm calistir_kabuk102 calistir_arm_surec103` geçti. İki ve dört işlemcide kabuk eşliği, 100 çocuk ve 100 aç-kapat sonrası 3.584 çerçeve.
- 21.22–21.23, `make -j1 D84_ARM_HAZIR=1 calistir_betik105` iki mimaride geçti. Önceki komutun sınadığı aynı ARM çekirdeği kullanıldı. Argüman, koşul, kod, bozuk plan, iki eşzamanlı iş, iptal, izleyiciden durdurma, Ctrl+C ve kapalı FAT doğrulandı.
- `python3 -B tools/kapi/kapi_secici.py --taban origin/codex/dalga104` seçimi `test_tumu`. Son koşum kuralı gereği tam ve geniş takımlar çalıştırılmadı. Seçici yürütme kipinde ayrıca sabit -j10 kullanıyor.
