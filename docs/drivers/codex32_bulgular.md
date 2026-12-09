# Dalga 32 bulguları

## ext3 kâhini

- `debugfs` 1.47.0, iç günlükteki tanımlayıcı etiketine sıfır UUID
  yazdı. Gerçek UUID günlük süper bloğunda kaldı. KEMGU iç günlükte
  sıfır UUID'yi ve süper bloktaki UUID'yi kabul ediyor.
- `e2fsck -fn` kirli imajda günlük oynatmayı atladığını yazıyor.
  Kâhin önce kopyada `debugfs journal_run`, ardından `e2fsck -fn`
  çalıştırıyor. Konuk diski ayrı tutuluyor ve SHA-256 ile doğrulanıyor.
