# Dalga 221 · Yerel ilerleme

ARM64 Linux, 30 Aralık, başlangıç 09.23. Dalın ilk commit’i `9328d6bb1`, ebeveyni `644a6c0e1` (h0/k118-onar).
Kaynakları bu commit’ten okudum. Yamaları yalnız `build/` içindeki geçici kopyalara uyguladım.
Çalıştırılan deneyleri `/home/msyrt/sinirli.sh` ile sınırladım. Tam, geniş ve dayanıklılık takımlarını çalıştırmadım.

- [x] 1 · 5.718 izlenen KEMGU dosyasında `--check` tabanı 3.440 kabul, 2.278 ret, başka dönüş yok.
  G400, G398 metot ve G411 yerel işlev kopyası 42 döndü. G412’nin üç biçimi ile G422 Clang aşamasında kırmızı.
  G414, G415 ve G424 tohumlarını hem olağan hem açık kusur kipinde ölçtüm.
  İlk seçim önizlemesi eşlenmemiş dosyalar için tam takım istedi. Paralel koşum eki uyarınca başlatmadım.
- [x] 2 · G414 için 1667 tek program ve altılı demette KABUL → reddedildi.
  G415 küçültmesinde yalnız önceki parametreyi yeniden adlandırmak E003’ü kaldırdı.
  G411’in dört biçimiyle G412’nin dört IR tanığı 42. G422’de her iki alanı diğer argümanla tamamladım.
  G418 ortak yaması G398, G417, G419, G420 başvuru ve G421’i de kapsıyor.
  G423’te eksik sonuç kolları ve iç dizi, G427’de tanı, G524’te çıkışsız blok ayrı kökler.
  G520 ilk turda metin hedefi geçersiz IR üretti. İkinci turda bunu T001 ile durduran denetimi ekledim.
