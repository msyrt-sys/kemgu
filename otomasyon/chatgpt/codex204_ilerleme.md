# Dalga 204 ilerleme notu

Taban `h0/k118-onar` = `be861bf07`. Başlangıç `0d067e6e4`, ARM64 Linux,
Clang 18.1.3. İkili ile kaynak `build/d204/eski` ve `eski.kem` olarak ayrıldı.
Paralel koşum ekine göre tam, geniş ve dayanıklılık takımları ile QEMU yok.
Her adımda seçiciyi önce çalıştırmadan sorguladım. Tam takımı seçtiğinde
`make test_secili` çağrısı da aynı takımı çalıştıracağı için onu başlatmadım.

1. 51 biçim × 6 boy, ısınma sonrası 9 tur. C sarmalayıcısının tek taraflı
   açılmasını engelledim. Her tur dönüş ve üç tampon karşılaştırması geçti.
   Taban 64 / 8192 / 1048576 öğede sırasıyla 33 / 48 / 49 eşik geçişi.
   Seçici yeni dizin nedeniyle `test_tumu` seçti.
2. Taban IR ve geçici kapı deneyi. `opt -passes=verify` geçti.
   Deneyde 140/153 eşik, adım 2 toplamı iki hedefte vektörleşti.
   Seçim yine `test_tumu`.
3. Boş başlığı denetimli kola ayıran kapı ve yalnız hızlı kopyada
   kanıtlanmış sayaç artışı. Eski tohumla kurulum geçti. Sabit nokta
   343281 satır, 754 tanı eşit. İlk koşuda 42/49/50, adım 2 vektörleşti.
   Ligde değişen 40 işlevde 40 boşluk dalı ve iki sayaç işareti dışında
   fark yok. Seçim `selfhost/*` nedeniyle `test_tumu`.
4. İki hedefe Clang -O3. Vektör yükü veya yazması yalnız döngü
   gövdesinde sayıldı. ARM64 46 → 47, x86-64 36 → 37. Yabancı
   ikili çalıştırılmadı. Seçici `test_tumu`. Konak altın denetimi
   4055 satır eşit, 16 çekirdek birimi ve beş x86 nesnesi derlendi.
   Ortak dal ilerlediği için sonraki seçimlerde görev commit'i
   `0d067e6e4` sabit tutuldu.
5. `calistir_dongu204` 16,27 sn. 51 komut tavanı, 100000 rastgele
   eşlik ve 12 rastgele sınır aşımı (tam ileti, SIGABRT, panik öncesi
   tampon) geçti. ASan+UBSan ile aynı sonuç. Beş ayrı IR bozması
   yakalandı. Geçici derleyicilerde boşluk dalı ve sayaç işareti
   ayrı ayrı kaldırıldı, ikisi de kırmızı. İzlenen 5710 kaynakta
   `--check` ve iki çıplak IR eşit. Konakta 295 dosyada 649 işlev,
   yalnız 832 boş başlık dalı ve 6 artış işareti. Değişenlerin tümü
   opt doğrulamasını geçti. Seçici `test_tumu`.
