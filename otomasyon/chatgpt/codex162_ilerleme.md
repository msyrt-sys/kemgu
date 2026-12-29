# Dalga 162 çalışma günlüğü

Taban `c81b64986`, dal `codex/dalga162`. Başlangıç 29 Aralık 2026 09.53 (+03).
Makine ARM64. Derleyici ve clang yerel. Kitap 01, 02, 03, 05–07, 09–11, 16 ile
dil tanımının ilgili kuralları ve yerleşik imzaları kullanıldı.

## 1–4 · Program, ilk deneme, kâhin ve iyileştirme

Bu dört ölçüm aynı program üzerinde yapıldı. Her grup için önce kaynak ve
beklenen değerler yazıldı. İlk tip ve LLVM günlükleri `build/g162/*.first`
altında saklandı. Deneme aracı yalnız tamamlanan grubu ölçtü. 40 program
zorunluluğu olan son kapı tüm grupları baştan derler.

- 09.58 · İlk 10 program ve bunların tek dosyalı eşleri, 42 girdi, 168 koşum geçti.
  İlk denemede ret yok. Hesap defteri, takvim, matris, çizge, öncelik kuyruğu,
  ifade, sanal makine, iki sıralama, kesir ve gişe benzetimi.
