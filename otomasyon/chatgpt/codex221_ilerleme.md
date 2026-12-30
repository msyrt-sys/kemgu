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
- [x] 3 · Her yamayı ayrı uyguladım. Yamalı sonucu tabanda isteyince 13 tanığın 13’ü kırmızı.
  Ters sırada geri alınca geçici kaynaklar asıllarıyla bayt bayt aynı. G414 için iki kipte de
  işaretli deyim T001, yalnız onu çıkarınca OK. G415 için 40131 altılı demette iki kipte de 0 kusurlu.
  Yeni kapı ve harita ayrı commit’lerde. Harita sonrasındaki seçim sekiz kapıya indi.
  `make -j1 test_secili TABAN=9328d6bb1` iki ara denemede de eski yüzey haritasında durdu.
  `calistir_sabotaj158` da envanter güncellemesi istedi. İki tabloyu son adıma bıraktım.
  Kayıt, kapsam, belge bağlantıları ve tarif taşınabilirliği ara denetimleri geçti.
- [x] Ek havuz · İlk ölçümde gerileyen G412, G418 ve G423’ü tekrar ele aldım.
  İkinci turda G412’yi doğrudan kurucuya daralttım, G418’de eski tanıları ve p28’i korudum.
  G423’te geniş hata yükünün IR’ını düzelttim. Üçüncü turda G412’de sıfır ve parametre,
  G418’de başvuru ile öteki argüman, G423’te ters sıra ve art arda boş dizi sınandı.
  G423 iç dizi ve sonuç kolları ayrı kökler. İki T014 beklentisine dokunan sonuç yaması ayrı kaldı.
  G420 ek turunda geniş öğe ikinci konumdayken T043 buldum. İlk deneme p05’i yanlış kabul etti,
  iki optimizasyon düzeyinde de 1 döndü. Düzeltmeyi çağrı argümanlarına sınırlayıp p05’i ret tanığı yaptım.
  72 çalıştırılabilir örnek × iki optimizasyon düzeyi, 144 kez 42. G523 yerel ad ve ters sıra da bu ölçüme dahil.
- [x] İlk birleşik kapı · `calistir_yama221` 13 yama, 52 değişim, 22 sabit, 33 yakın ret ve 1667 ile geçti.
  `--temel --tara` ile sonuç kolları hariç 12 yamada 5.718 dosyanın tamamında 0 kabul/ret farkı.
  `codex221_belgeler.tsv` yalnız başlıktan oluşuyor. Envanter aracı kökteki ve belgeler altındaki Markdown’ı sayıyor.
