# Dalga 177 · Dil kararları

29.12.2026, başlangıç 18.40 TSİ. Görev 79d2356ee, taban
`entegre/paket117` (f67912ba1). Dal `codex/dalga177`.

1. 18.44 · Derleyici ölçüldü. Taze üretilen LLVM ara kodu ile
   `build/codegen.ll` bayt bayt aynı. Eski 171 A bölümünde 39 örnek ve
   39 ters beklenti geçti. B, sekiz karar için dokuz taşıma bildirdi.
   [50 program ve C177-001](../../docs/drivers/codex177_bulgular.md)
   için 26 ret, 24 çalışan kabul. Değişiklikten önce
   `make -j2 test_secili TABAN=79d2356ee` değişiklik seçmedi.
   Paket tabanıyla seçim QEMU kapısı içerdiğinden sonraki seçimlerde
   önce hedef listesi denetlenir. Dalga 177'de QEMU ve tam takım yasak.

2–4. 18.48 · Dokuz kararı tanıma, gramer sayfasına, ilgili beş derse
ve sürüm notundaki on geçişe işledim. İlk deneme eski gramer bağını
yakaladı. Düzeltmeden sonra dil tanımı 40 DT, 146 doğrulama ve 137
korpus çiftiyle geçti. Gramer 150'de 68 üretim, 406 dal ve 0 fark.
Dilkural 129'da 204 örnek ve 121 ek soru geçti. Önceden kayıtlı
C129-002 sürüyor. Seçici QEMU istediği için konak hedefleri ayrı
çağrıldı. Belge kapısında 9/9 kaçış kolu ölçüldü.
