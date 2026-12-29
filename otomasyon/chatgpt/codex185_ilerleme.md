# Dalga 185 · yerel ARM64

29 Aralık 2026, başlangıç 21.08 TSİ. Görev commit’i `372d8f525`, ebeveyni
`28067cf71`. En çok -j2. Her bölümde seçici önce çalıştırmasız denetlendi.
Tam, geniş ve dayanıklılık takımları paralel koşum eki gereği başlatılmadı.

1. 21.10 · Vektör, görev ve kanal. Beş sonuç ve ARM64 komut kapısı geçti.
   Aynı sonuçlu üç toplamla çarpımı kaldırınca sayaç 1 → 0, kapı kırmızı.
   C185-001–003 kaydedildi. Seçili koşum ilk denemede henüz git dizinine
   eklenmemiş harita girdilerini ölü saydı.
   Dosyalar eklenince kayıt geçti. `make -j2 test_secili TABAN=372d8f525`
   eski yüzey haritası ve `calistir_hedef131` nedeniyle 2 döndü. Henüz hiçbir
   kitaplık dosyası değişmemişken tests/hizos173/is.kem birleşik x86_64-none
   kaynağında T002 (1979, 1996, 2000, 2019). Bu dosya kapsam dışında.
   Üretilenler kapanışa bırakıldı.
