# Dalga 95 · H2 ve H3

Çalışma ağacı `codex/dalga95`, taban `origin/entegre/86-90` (2e93cf16), görev 4ae4b73d. Konak ARM64. Başlangıç 25 Aralık 2026 05.16 TSİ.

## A · İşaretleme ve eşitlik

- 05.25 · 547 tanı, 42 muafiyet ve 12 çalışma zamanı noktası. Numara işlev, kod ve aynı işlevde bu kodun sıra sayısından türetiliyor. Yardımcı ve çağıranı ayrı ayrı susturulabiliyor.
- Geçici kopya `build/` altında. `--kural iz` kullanımları bildirir, `--kural ,NUMARA,` seçilen noktayı susturur. Bayrak yokken çıkış kodu, stdout ve stderr birebir karşılaştırıldı. 20.949 tanı ve bağımlılık çağrısı ile 1.507 IR çıktısında fark yok. Donmuş 17.982 bozuk program yalnız tanı kipinde.
- İlk denemede ayrıştırıcının 100 tanı sınırını da kaldırmak D-799 örneğinin ilerlemesini engelledi. O süreci durdurdum. Kopya artık susturulan tanıları da sınırda sayıyor. Geçici derleyicinin bağlanması için uzun süren `-O1` denemesini durdurup `-O0` kullandım.
- `make test_secili TABAN=origin/entegre/86-90` geçti. Beş hedef belge, belge15 (x86 QEMU, 178 komut), dil tanımı (80 örnek), kayıt ve seçici. İç make çağrısının sabit `-j10` seçeneğini bu koşumda `build/` altındaki MAKE sarmalayıcısı `-j4` ile sınırladı. Tam takımlar paralel koşum kuralı gereği entegrasyona bırakıldı.

## B · Mevcut yüzey

- 05.29 · Altın girdiler, korpuslar, garanti tablosu, dil tanımı ve bozulmuş örnekler. 601 noktanın 563'ünde iz, 133.072 tekil deneme. 388 yakalandı, 109 gizli, 49 çıktı değişti ama karar korunuyor, 17 aynı, 38 izsiz.
- Hüküm tanı için ret → kabul, muafiyet için kabul → ret. Üretilen denetimde ilgili IR korumasının kaybı ayrı ölçülüyor. `--checkdump` çıkış kodu tanı olsa da sıfır. Konum veya kod farkı tek başına yakalama sayılmıyor.
- Aynı tabanla `make test_secili` geçti. Beş kapı, atlama yok. Karşılaştırma için ilk tablo bu bölümün commit’inde.
