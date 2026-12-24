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
