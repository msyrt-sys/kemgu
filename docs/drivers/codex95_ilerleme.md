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

## C · Yeni programlar

- 05.38 · 80 ayrı nokta için 80 tek tanılı ret ve 80 kabul ikizi. Modül yolunu ayıran üç destek kaynağıyla 163 hüküm. İlk satır ret kodu, satırı, sütunu ve noktayı veya kabulü belirtiyor. Ret dosyalarının her birinde yalnız ilgili nokta kapatıldığında OK alındı.
- 66 ek deneme önceki iz boşluklarını sınadı. 16 nokta hâlâ izsiz. Her birine üç ayrı biçim ve gerekçe kaydedildi. 71 gizli, 28 farklı çıktı ama aynı karar, 18 aynı çıktı. Bu 117 nokta erişilebilir fakat tek başına kararı değiştiren ikiz bulunamadı. Tam kapanma iddiası yok.
- Korpus kapısı ve aynı tabanla altı hedefli seçili koşum geçti. Dil tanımı ayrıca kural korpusunu okuyor. Kitap kapısında 96 koşum ve 28 ret, QEMU belge15 kapısında 178 komut geçti.

## D · Kapılar

- 05.41 · Dört işte 131,2 saniye. 21.178 tanı veya bağımlılık çağrısında ve 1.597 LLVM çıktısında sıfır sabotaj eşitliği geçti. 585 noktadan iz, 133.745 tekil deneme, 468 yakalama. Tabloyu eksilten ve tarayıcıda bir izi saklayan iki ayrı değişiklik de doğru nedenle reddedildi.
- Ek yapısal doğrulama 12 korumada 24 nesne derlemesini ve satır kaymasında kimlik kararlılığını geçti. Kayıt kapısı geçti. Seçili koşumda üretilen yüzey haritası bayat. Paralel çalışma kuralıyla harita yenilemesi ve tekrar kapanışa bırakıldı.

### C ve D · İkinci geçiş

- 05.44 · Tek tanılı örnek araması 32 noktayı daha kapattı. 112 ret, 112 kabul ve dört destek modülü kısa kapıdan geçti. Sekiz yeni modül örneği için yerel görünürlük ve ad çakışması ayrı ayrı sınandı. Toplam 500 yakalama, 52 gizli, 15 kararı koruyan değişiklik, 18 aynı ve 16 izsiz.
- Köprü kapısı kart ve 321 testi geçti. Seçili koşum harita yenilemesinden sonra tekrar edilecek.

## Ek havuz

- 05.46 · Tohum 95, 500 ayrı nokta çifti. Tek başlarına reddi koruyan iki noktadan en az biri gizli. Birlikte 12 kabul ve 488 farklı tanılı ret. Girdi ve iki tekil sınıf `tests/kural/ciftler.tsv` içinde.
- Konumu kayıt anında kaydıran ilk ölçüm RT005'in sonradan yazılan yerini kaçırdı. Kaydırmayı çıktı aşamasına taşıdım. Dökümde bütün tanıların yalnız seçili eksende tam bir arttığını doğruladım. 1.061 ret girdisinde satırı 1.061, sütunu 1.020 girdi yakaladı. Dil tanımının 41 örneği sütun denetlemiyor. Dosya başına yakalayan testler `tests/kural/konumlar.tsv` içinde.

## Teslim öncesi son geçiş

- 05.50 · Yetki türü, fazla virgül, asm alanları, çeşit, doğrusal tüketim ve jenerik çağrılarda 10 ek nokta tek başına ayrıldı. Son korpus 122 çift ve dört destek dosyası. 510 yakalama, 43 gizli, 14 farklı döküm, 18 aynı ve 16 izsiz. 75 etkin açık için örnek ve iki döküm `tests/kural/tekil.tsv` içinde.
- Yeni çiftler gizli aday kümesini değiştirdiğinden aynı tohumla 500 çift yeniden seçildi. Son dağılım 9 kabul, 491 ret. Satır 1.071, sütun 1.030 girdide fark edildi. Ara sonuçlar yukarıda tarih sırasıyla korundu.
- VARSAYIM · Dalga 1'in sürücü uygulaması için koyduğu dil sınırları, Dalga 95'in ölçtüğü dil örneklerinden ayrı ele alındı. Örneğin yetki ve asm içeren metinler yalnız derleyici girdisidir. Hiçbir yeni sürücü veya ISR yazılmadı. Koruma başarısı için 12 noktada LLVM yapısı esas alındı. Yalnız 498 noktada kabul/ret değişti.
- `git fetch origin`, `git merge origin/main` ve `git merge origin/entegre/86-90` çalıştı. İki dal da zaten içeriliyor. Ana dal 2b0a4ccd, görev tabanı 2e93cf16. Tabanın 169 önceki commit'i PR farkına da giriyor. Kendi dosyalarımın kapsamı ayrıca 4ae4b73d üzerinden denetleniyor.

## E · Kapanış

25 Aralık 2026, 05.54 TSİ. Yaklaşık 38 dakika.

- [x] A ve B · `make -j4 -f Makefile -f tests/drivers/mk/95-kural.mk calistir_kural_korpus calistir_kural_sabotaj` geçti. Sıfır sabotajda 21.263 tanı ve bağımlılık çağrısı, 1.640 IR çıktısı eşit. 601 noktadan 585'inde iz, 133.955 tekil deney. Dört işte 142,5 saniye.
- [ ] C7 · 122 yeni tekil çift ve dört destek dosyasıyla 248 hüküm geçti. 75 etkin nokta için tek başına etkili çift bulunamadı. C8'in 16 izsiz noktasında üçer biçim doğrulandı. C9 için yeni C95 yok.
- [x] D ve ek havuz · Tablo satırı silme ve tarayıcıda iz düşürme kırmızı. 24 ARM64 nesnesi doğrulandı. 500 çift ve 1.071 konum girdisi tablolarla birebir eşleşti.
- [x] E · C'nin ikinci geçişi ve ek havuzdan sonra aynı bayat harita uyarısı alındı. Kapanışta `make -j4 uretilenler_yenile` yalnız kapı yüzey haritasını değiştirdi. Ardından `make -j4 test_secili TABAN=origin/entegre/86-90` altı kapıyla geçti. Belge15 x86_64 QEMU'da sekiz kaynak, 178 komut. Kitapta 96 koşum ve 28 ret. İç make iş sınırı uyarısı sarmalayıcıdan geliyor.
- [x] `make -j4 -f Makefile -f tests/drivers/Makefile.drivers calistir_kapi_kayit calistir_uretilenler calistir_kapi_yuzey lint` uyarısız geçti. 836 farklı kapı, 104 gerekçeli istisna, 65 güncel çıktı. `make -j4 calistir_chatgpt_kopru` kart ve 321 testle yeniden geçti.
- [x] 4ae4b73d sonrasında 267 yolun tamamı izinli. Ana dal farkında ayrıca 457 eski yol ve Claude'un görev dosyası var. Görev metni ve derleyici kaynağı değişmedi. Geçici derleyiciler kaldırıldı. Paralel koşum eki uyarınca tam takımlar koşulmadı.
