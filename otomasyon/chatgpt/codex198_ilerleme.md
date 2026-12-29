# Dalga 198 ilerleme kaydı

Yerel dal `codex/dalga198`, görev `fa9dc0082`, kitaplık tabanı `6e264a93f`.
Başlangıç 30 Aralık 2026 01.00 +03. En çok iki make işi, ligde 2 GiB adres alanı.
Tam, geniş, dayanıklılık ve QEMU koşulmadı. Entegrasyon Claude'da.

## 1. Lig

- 417 genel işlev, kurulmayan 13 şablon girişi ve iç bayt sayacı ayrı sayıldı.
  195 genel işlev ve sayaç için toplam 586 boy karşılaştırması geçti.
  Tohum ve üretici okumasında sözleşme 4096 baytta biter.
- İlk çift ölçümde 8 KiB tabanının son sırası düz desen derleme,
  liste birleştirme ve seçimlik metin. Değişiklik öncesinde de aynı
  gövdenin süreleri farklılaşabiliyor. Süre eşik olarak kullanılmıyor.
- C sayımındaki işaret genişletme hatasını karşılaştırma yakaladı
  (−32336 yerine 432). Düzeltilip yeniden koşuldu.
- `python3 -B tools/kapi/kapi_secici.py --taban 6e264a93f` önizlemesi
  QEMU kullanan `calistir_bm_x86_belge15` seçti. Bu yüzden `test_secili`
  çalıştırılmadı. Kitaplık değişince aynı önizleme `test_tumu` seçiyor.
