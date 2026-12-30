# Dalga 221 · Yerel ilerleme

ARM64 Linux, 30 Aralık, başlangıç 09.23. Dalın ilk commit’i `9328d6bb1`, ebeveyni `644a6c0e1` (h0/k118-onar).
Kaynakları bu commit’ten okudum. Yamaları yalnız `build/` içindeki geçici kopyalara uyguladım.
Çalıştırılan deneyleri `/home/msyrt/sinirli.sh` ile sınırladım. Tam, geniş ve dayanıklılık takımlarını çalıştırmadım.

- [x] 1 · 5.718 izlenen KEMGU dosyasında `--check` tabanı 3.440 kabul, 2.278 ret, başka dönüş yok.
  G400, G398 metot ve G411 yerel işlev kopyası 42 döndü. G412’nin üç biçimi ile G422 Clang aşamasında kırmızı.
  G414, G415 ve G424 tohumlarını hem olağan hem açık kusur kipinde ölçtüm.
  İlk seçim önizlemesi eşlenmemiş dosyalar için tam takım istedi. Paralel koşum eki uyarınca başlatmadım.
