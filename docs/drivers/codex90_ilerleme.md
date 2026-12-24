# KEMGU dalga 90 · H2, H3, H8

Başlangıç 25.12.2026 00.03 TRT. Taban `origin/entegre/84-86` (ab38054f). Paralel koşum ekine göre tam takım entegrasyonda. Seçici `-j10` kullanıyor ve eşleşmeyen yolda tam takıma dönüyor. Bu nedenle seçimi çalıştırmadan inceledim ve yerel kapıları doğrudan çağırdım. Üretilen dosyalar yalnız kapanışta yazılır.

## A · Envanter ve sözleşme, 00.09

419 bildirim için imza, anlam, hata, süre ve test bağı. 13 ek program geçti (TCP tek bayt gidiş dönüşü dahil). `bit_ikinin_ussu(9)` çağrısını sabitle değiştirince “Testsiz stdlib/bit.kem bit_ikinin_ussu” hatası alındı. Geri yüklemede 419/419. `make -j2 calistir_stdlib_check calistir_stdlib_ithal` geçti, 29/29 ithal, 0 muaf. Seçici sonucu `test_tumu`, çalıştırılmadı.

## B · Bağımsız doğruluk, 00.19

`make -j2 -f Makefile -f tests/drivers/mk/90-stdlib.mk kahin90 calistir_stdlib_check calistir_stdlib_ithal` 174,85 saniyede geçti. 29 modül ve aynı ikilide 12 kripto kaynağı, her biri 2.004 girdi, düz ve ASan + tahliye. Toplam 82.164 modül-girdi çifti. Kripto vektörleri aynı ikiliyle 100'lük partilerde koştu. Test bağımlılığı blake3 yalnız build altında. Bit sayımını bir artırınca ilk satırda beklenen 0 yerine 1 geldi. Seçim tam takım olduğundan bölüm kapıları doğrudan koştu.

128 → 512 öğede öbek kurma 50.002 → 788.002 adımdan 1.756 → 7.216 adıma, ikili arama ve sıralı konum 290 → 1.066'dan 32 → 40'a indi. Beş boyut sorgusu 1 → 1, doğrusal kontrol 259 → 1.027. Bölge tepe kapasitesi 25.000 → 100.000 turda düz kipte 2.031.616 → 8.060.928 bayt, tahliyede 196.608 → 196.608 bayt ve 30 → 122 tahliye. Sonuçlar aynı.

Karekök ve asallık düzeltmesinden sonra üç ilgili modülün kâhini, 31 JSON ve 20 sayı sınaması iki kipte ve iki stdlib kapısı yeniden geçti.

## C · Altı örnek, 00.22

`ornek90` 248 çağrıyı çıkış kodu ve tam stdout ile doğruladı. Arama 82, JSON 94, CSV 11, LRU 7 (beşinde 200 komut), ifade 21 (1.500 geçerli ifade), kelime 33. Sırasıyla sütunu bir azaltma, silinen alanı tutma, toplam yerine fark, isabeti iki artırma, çarpma yerine toplama ve alt sınırı dışlama bozması derlendi ve kırmızı oldu. Seçici tam takımı gösterdi. C90-001 ve C90-002 bulgulara kaydedildi.

İlk doğrudan 248 çağrı geçti. Aynı kümenin make tekrarında kelime sayısı yanlış geldi (C90-003). İşçilerde geçici metin tahsisini kaldırdım ve 50 tekrar ekledim. Düzeltilmiş `ornek90` üç kez üst üste 298/298 ve altı bozma ile geçti.

## D · Dil kitabı, 00.33

37 kuralın 15'inde ayrı açıklama boşluğu vardı. Yedi yeni bölüm ve mevcut derslere eklerle 37 konu bağlandı. `tools/belge/ornek_denetle.py` 61 koşum ve 28 ret doğruladı, 0 parça. `ornek_test.py` 11/11 geçti. Yanlış tanı ve çıktı, sahipsiz blok ve dizin dışı dosya adı reddediliyor. İlk 15 tanı test/altin/sonuc.tsv içindeki check_korpus kayıtlarından sayıldı. Yeni C90-004 ve C90-005 kaydedildi. Seçim tam takım olduğundan yalnız bölüm kapıları çalıştırıldı.

## E · Birleştirme ve teslim

00.33 `git fetch origin` başarılı. `git merge origin/main` (147b8ada) ve `git merge origin/entegre/84-86` (ab38054f) zaten güncel. Tabanın main'e [#540](https://github.com/msyrt-sys/kemgu/pull/540) ile girmeyi bekleyen 217 dosyası var. Bu dalda tabandan sonra eklenen dosyalar ayrıca denetlendi. Taban geçmişi ve görev commit'i yeniden yazılmadı. Taslak PR son adımda açılır.

## Ek havuz · Alıştırmalar

15 bölümde üçer alıştırma ve ayrı çözümler dosyası. `python3 -B tools/belge/ornek_denetle.py belgeler/kitap/cozumler.md` ile 45/45 koşum, 0 parça. Bağlantı ve çözüm sayısı denetimiyle `ornek_test.py` 12/12 geçti.

## Ek havuz · Karşılaştırma

`make -j2 -f Makefile -f tests/drivers/mk/90-stdlib.mk karsilastir90` ile altı dilde programlar çalıştırıldı. Java 1, C 0, Go 7, C++ 1, Rust 9 iki tarafta aynı. Python'da 2147483648, KEMGU `tam32` ile -2147483648 ölçüldü. Eski genellemeler ve geçersiz durum tablosu düzeltildi. Go ve Rust araçlarını yalnız bu ağacın build dizinine çıkardım.

## B · Kapanış kontrolü

Eski `bol` ile yeni boş parça testinin çıkışı 4, düzeltmeyle 0. Metin ve tablo kâhinleri 2.004'er girdide iki kipte tekrar geçti. Boyut karşılaştırmasını 21 işleme genişlettim. Tekrar sayısı 128'den 512'ye çıkınca `tekrarla` için 52 → 64 dal/dönüş ölçüldü. Karesel kontrol `benzersiz` 25.283 → 396.035. `omur` deneyinde KEMGU IR'ına da ASan ekledim ve aynı tepe değerlerini aldım.

## E · Sonuç, 00.47 TRT

A–E ve iki ek iş tamamlandı. Başlangıçtan son kapıya yaklaşık 44 dakika. Konak Linux aarch64. 00.43 ve kapanışta `git fetch origin` ile iki birleştirme tekrarlandı. Her iki dal zaten günceldi. Dal adı ve görev dosyası korundu. Tam takım ve dayanıklılık takımları çalıştırılmadı. Son seçici önerisi yine `test_tumu`. QEMU gerektiren bir Dalga 90 kapısı yok.

- `PYTHONPATH=build/kahin90 make -j2 -f Makefile -f tests/drivers/mk/90-stdlib.mk stdlib90` geçti. 408 işlev, 10 yapı ve bir çeşit, 14 ek program. 41 kaynak × 2.004 girdi × 2 kip, 21 adım oranı, 51 uç durum × 2 kip ve 100.000 turluk ömür deneyi geçti. Seçilen işlemler ve ölçüm sınırları `tests/stdlib/README.md` içinde.
- Altı uygulamanın 298 çağrısı ve altı bozması tekrar geçti. A'daki çağrı kaldırma ve B'deki bit sayma bozmalarıyla toplam sekiz kasıtlı bozma yakalandı. C90-001–005 açık. Derleyici ve çalışma zamanı değişmedi.
- `make -j2 calistir_kapi_kayit calistir_uretilenler calistir_kitap calistir_belge_baglari calistir_stdlib_check calistir_stdlib_ithal calistir_kapi_yuzey` geçti. 822 kayıt, 62 güncel türev, 121 belge, 13 araç testi, kitap ve kök README ile toplam 91 koşum, 28 ret, 0 parça. İthal 29/29, 0 muaf. `karsilastir90` altı dil için yeniden geçti. `make -j2 calistir_chatgpt_kopru` dil kartı ve 319 testle geçti.
- İlk taramada 16 yeni KEMGU kaynağı kapısızdı. Kitap denetimi bunları ve altı uygulamayı LLVM'ye derliyor. `stdlib90` davranışlarını ayrıca ölçüyor. Yeni belge kayıtları ayrı TSV içinde. Üretilen beş dosya yalnız `b60c1091` commit'inde.
- `make -j2 -f tests/drivers/Makefile.drivers lint` ilkinde yalnız 84–86'yı tanıdı. Dalga 90'ın özgün görev nesnesi ve kapsamı eklendi. Tekrarı uyarısız geçti. Yalnız Dalga 90 için dokuz yasak yolun reddini ayrıca sınadım. `git diff --check origin/entegre/84-86` temiz.
- Dalga tabanından 83 yolun 82'si bu çalışmanın, biri mevcut görev dosyası. `origin/main` karşılaştırmasında 295 yolun 212'si yalnız #540'tan, beş yol ortak. İlk beş çalışma commit'inde yerel Git varsayılanı nedeniyle yazar Claude görünüyor. Devamında Codex adını kullandım. Geçmişi değiştirmedim.
