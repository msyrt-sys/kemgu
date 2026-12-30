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
- [x] 4 · Her son yamayı tek başına altı kapıdan ve 5.718 dosya taramasından geçirdim.
  12 yama ayrı ayrı 6/6. G423-sonuc 4/6, iki altın kapıda aynı iki T014 kaybı.
  G414’te geçici arşive eksik konak dosyasını ekleyip sabit noktayı yeniden koştum, 365.099 satır eşleşti.
  Üretici için değişmeyen derleyiciyle ayrı `--tek 414 --tara` çalıştırması 0 fark verdi.
- [x] 5 · Önerilen 12 yama birleşik 6/6, 366.573 IR satırı. 13’ü birlikte 4/6,
  366.762 satır, G423-sonuc ile aynı iki altın fark. Bütün seçimlerde 3.440 kabul, 2.278 ret.
  Son `--tek` koşumları 13/13, `--temel` 47 değişim, 22 sabit, 33 ret ve 1667.
  `calistir_kapi178` 10 sınama ile dört bozmayı, `calistir_chatgpt_kopru` kart ve 323 sınamayı geçti.
- [x] Kapanış · İki G423 parçasını da dışarıda tutan ek kontrol 6/6, 366.504 satır ve 0 kabul/ret farkı.
  `python3 -B tools/sabotaj/denetle.py --yaz` ile envanteri, `make -j1 uretilenler_yenile` ile yüzey haritasını
  birer kez güncelledim. Araç ayrıca lig680’in iki mevcut satır numarasını düzeltti.
  `calistir_kapi_kayit calistir_sabotaj158 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir`
  geçti. 65 üretilmiş dosya güncel. Sabotaj envanterinde 999 kayıt, 272 çözülemeyen aday, 0 hata.
  Geniş koşum kaydı bulunmadığı için yerleşim doğrulaması uyarı verdi. Geniş takımı başlatmadım.
  `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_yama221 calistir_kapi178 lint` geçti.
- [!] `make -j1 test_secili TABAN=9328d6bb1` dokuz hedef seçti. BELGE15 x86_64 QEMU’da 8 kaynak ve 178 komut,
  köprüde kart ve 323 test, senaryo denetiminde 374 betik ve 228 senaryo geçti.
  Konak şemsiyesi HIZ185 sıralama sayacında durdu. Sıralama doğru, 81 yerine 83 saklama.
  HIZ185’in kalan altı deneyini ayrıca çalıştırdım, geçti. `make -j1 -k calistir_surucu_konak`
  ile devam edince HEDEF131 konuk imzası ile yardımcı işlev eksikliği de görüldü.
  Üçünü de `git archive 9328d6bb1` kopyasında yamasız derleyiciyi yeniden kurarak doğruladım.
  Ayrıntılar ve öneriler C221-020, C221-021, C221-022’de. Kapsam dışı ölçütleri değiştirmedim.
