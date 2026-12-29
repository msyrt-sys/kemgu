# Dalga 197 ilerleme notu

Başlangıç 30 Aralık 2026 00.45 TRT. Taban ecf9e3cc4, bir önceki
f7aafd57a. Paylaşımlı koşumda tam, geniş ve dayanıklılık takımı yok.

1. 00.45–00.53. 52d851d77 ve ecf9e3cc4 kaynaklarıyla tekrar ölçüldü.
   9 çiftte 804748 → 738882 ns. Önceki %17 fark yinelenmedi. İlk
   aşama deneyinde LLVM yalnız QMP'nin okuduğu sayaçları sildi, geçici
   IR'de dış görünürlükle tekrarlandı. 16 sıcak açılışta 960496 →
   857264 → 80368 ns. Küçük ELF artık ortak havuzda. Eski imaj
   ikinci açılışta 9728 baytla kırmızı, yeni imajda 0 istek ve 545113
   TCG komutu. 193 kapısı önce ELF sayfalarını veri isabetine kattı.
   Pencereler eşitlenince ikinci büyük dosyada üç gerçek okuma kaldı.
   320 yuvanın son 16'sı küçük ELF'ye ayrılınca ONBELLEK193 OK 9,62 sn
   (11 bozma, 1 ve 2 vCPU, hata enjeksiyonu ve kapalı kip).
