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
