# Dalga 98 · H1, H2 ve H8

25 Aralık 2026, ARM64 Linux. Başlangıç 08.35, taban `origin/main` (5638dc5e), görev 41577baf. Paralel koşum eki gereği tam, geniş sürücü ve dayanıklılık takımları entegrasyona bırakıldı. Bölüm seçimleri `make test_secili TABAN=origin/main` ile yapıldı. Yerel make sarmalayıcısı seçicinin sabit 10 işini iki işe indiriyor ve üç takım adını reddediyor. Hiçbir uzak test makinesi kullanılmadı.

## Ön inceleme

- CLI kâhini tek kipleri, hedefleri, hatalı dosyayı, BOM, CRLF ve yolları donduruyor. Burada kiplerin **sıralı** etkileşimi ve yazma hataları ölçülüyor.
- LSP korpusu kısa ileti dizileri, 200 değişim, 5 bin satır ve tek UTF-16 örneği içeriyor. Dalga 72 editör paketini ve anlam belirteçlerini, 95 kopya derleyicide tekil kuralları ve tanı kaymalarını sınamış. Burada çalışan derleyiciye aynı metni iki kanaldan veriyoruz.
- Ölçüm kontrolü sırasında Python çocuğunda doğrudan wait4 ile 11.024 KiB, GNU time ile 2.972 KiB görüldü. İlkinde ebeveynin belleği de tepeye giriyor. GNU time ve her çağrı için yeni ölçüm kullanıldı. P318b gibi son ekli kodların da sayıldığı stderr başlık sayısıyla sınanıyor.

## A · Yazarken düzenleme

- 08.39 · `python3 -B tests/girdi98/yarim.py` ile 300 farklı geçerli kaynak, 2.100 değişiklik, 2.084 tanılı ret, 16 kabul. Kısa kapı 7 satır ve 3 küçük örnek. Sabotajda kesme beklentisi P071 yerine P070 olunca make 2, geri alınınca 0.
- Seçim 6 hedef. Kayıt 838 kapı ile geçti. Yeni kapının yüzey haritası henüz yenilenmediği için üretilenler kırmızı. Takım kuralı gereği yenileme son commit'te.

## B · Büyük girdiler

- 08.46 · Sekiz derinlik ve yedi boyut serisinde altışar nokta. İlk 8–128 taramasından sonra başlangıç maliyetini ayırmak için derinlik aralığını 32–192 yaptım. 10.000 modülün tamamı listelendi. En uzun tek çağrı 100.000 yerel için 142,47 s. 16 bayt örneği ve iki satır sonu denetimi. CRLF konumu 2 → 3 sabotajı make 2, geri dönüş 0.
- A ve B seçimleri 74,7 ve 84,0 s. İkisinde de 321 köprü testi geçti, tek hata yenilenmeyi bekleyen yüzey haritası. Make seçimin kalan bağımlılıklarını bu hatadan sonra durdurdu.

## C · Düzenleyici

- 08.47 · 18.400 adımda her adım için taze CLI ve UTF-16 karşılaştırması. İlk denemede sayı değiştiren betik `tam32` içindeki 2'yi de değiştiriyordu. Değişikliği dönüş ifadesine sınırlayıp tüm oturumları baştan çalıştırdım. Dokuz protokol dizisi ve kısa 80 adım geçti. Tamamlama türü 3 → 4 sabotajı make 2, geri dönüş 0.
- Seçim 73,1 s. Köprü 321/321. Kayıt geçti, harita önceki bölümlerle aynı nedenle kırmızı.

## D · Komut satırı

- 08.49 · 361 seçenek çifti ve 15 dosya, argüman ve çıktı denemesi. `--check` için `ana.kem` beklentisi `yan.kem` yapılınca make 2, geri alınınca 0. Dolu ve kapalı çıkışta sessiz başarı ayrı kaydedildi.
- D seçimi 75,7 s. Köprü 321/321. Kayıt geçti, üretilenler haritayı bekliyor.

## E · Kapılar

- 08.51 · `make -j2 -f Makefile -f tests/drivers/mk/98-girdi.mk calistir_girdi98` 11,43 s, 22 açık belirti denetimi. Beşinci sabotajda T047 konumunu düzelmiş gibi bildirdim. “C98-001 ver-satiri düzeldi, listeden çıkar” ile make 2 ve geri alınca 0. Kaydı olmayan değişiklik ve okunmayan kayıt da kapıyı durdurur.
- Kök yapım dosyası yeni mk dosyalarını doğrudan okumuyor. `tools/kapi/kayit_denetimi.py` ile iki make veritabanını gezdim. `calistir_girdi98` yalnız tam takımda (seri şemsiyesinin alt make çağrısında, QEMU varlık testinden önce), `girdi98_genis` yalnız dayanıklılıkta (`dalga41-uzun` önkoşulu). Geniş sürücü takımında ikisi de yok. Kök Makefile değişmedi.
- Geniş deneyleri tek başına çalıştırmak için aynı iki `-f` ile `girdi98_genis` çağrılır. Linux, GNU time, Python 3 ve /proc gerekir. Derleyici konak ARM64 ikilisi. Bütün geçici kaynaklar ve ham ölçümler benzersiz `build/girdi98-*` dizinlerindedir.
- E seçimi 72,9 s. Köprü 321/321 ve kayıt geçti. Üretilenler yine aynı tek belge için kırmızı.

## Ek havuz

- 08.54 · Tohum 98 ile 200 tek belirteç hatası. İlk tanıda doğru konum 146, neden 88, her ikisi 64. Her iki ölçütte de yetersiz 30 örneğe kaynak bağlamında ayrı metin yazıldı. `--check` ve `--llvm` arasında 2.100 kararda sıfır fark. Ek ölçümler geniş hedefte A'nın sonuna bağlı, tek başına `python3 -B tests/girdi98/ek.py build/girdi98-a-…` ile yinelenebilir.
- Geniş hedefte A yinelendi. Yine 2.084 ret ve 16 kabul. İlk süre aşımı 34, eşli tekrar sonrası kalıcı aşım 0. Kararlar, ilk tanı sınıfları ve en ağır örnekler değişmedi.
