- 25 dersin her birinde çalışan bir örnek ve bir alıştırma var.
- 25 başlangıç, 25 çözüm ve üç geçiş örneğiyle toplam 78 program geçti.
- 50 yanlışta derleyici beklenen 51 tanıyı verdi. 24 erken kullanım reddedildi.
- Tek dosyalık HTML, iki KEMGU-OS konuğunda da altı adımı geçti.
- Dört koşul alıştırmasında yakalanan hata sayısı 8/16'dan 16/16'ya çıktı.

# Dalga 291 · Dil turu

[Ders dizini](../../belgeler/tur/README.md) ·
[Çevrimdışı HTML](../../belgeler/tur/tur.html) ·
[İlerleme](../../otomasyon/chatgpt/codex291_ilerleme.md)

## Önce ve sonra

98a297717 tabanında kurulum, ilk proje ve kitaplık başvurusu vardı.
Sıralı tur yoktu. Şimdi ilk satırdan başlayıp hata nedeni taşımaya
kadar ilerleyen beş bölüm var. [C](../../belgeler/tur/c.md),
[Python](../../belgeler/tur/python.md) ve [Rust](../../belgeler/tur/rust.md)
sayfaları ayrı girişlerdir.

[Konak kapısı](../../tests/tur291/kapi.py) Markdown içindeki örneği
ve sayfanın bağlandığı iki kaynağı ayrı dizinlerde derler. Başarı için
çıkış 0, boş hata akışı ve satır sonu dahil beklenen çıktı gerekir.
Kurulu Linux paketinde de aynı 78 programı dene.kem adıyla çalıştırdım.

Yanlış parçalar derslerden, hangi parçanın değişeceği ve tanı konumları
[yanlış tablosundan](../../tests/tur291/yanlis.tsv) gelir. Her yanlış
çözümün temiz bir kopyasına uygulanır. Derleyicinin --check çıkışı 1,
tanı kodları ve UTF-8 bayt konumları sıralı ve tam olmalı. Ayrıca ilk
iletinin başlangıcı eşleşmeli. 22. derste in yazımı iki tanı verir.
Ders ilkini açıklar, sınama ikisini de arar.

[Sıra denetimi](../../tests/tur291/sira.py) 75 programın sözdizimi
ağacını okur. Örnek ve çözüm o dersin konusunu kullanır. Başlangıç
konuyu öğrenciye bırakabilir. İleri konular ve tanınmayan düğümler
reddedilir. Sınama, her örneği bir önceki dersin izinleriyle de dener.
Serbest açıklama metni ve yanlış yazımlar bu sıraya dahil değildir.

## Görüntüleyici

42.923 baytlık HTML dosyasında 79 hedef, 261 iç bağlantı ve 23.658
görünür karakter bulunuyor. KEMGU-OS metin okuyucusunun harfleri,
biçimleri, bağlantı ve çapa konumları ile 31 ve 79 sütundaki satır
uçları Python düzeniyle aynı. Bir ekranı 79 sütun ve 24 satır aldım.
25 ders ve üç geçiş sayfasının en uzunu 20 satır. Başlangıç ve çözüm
kodları kendi bağlantılarından açılır.

[Konuk deneyi](../../tests/tur291/konuk.py) yeni FAT imajında gerçek
masaüstüyle dosyayı açtı. İlk derse gitti, geri döndü, sona indi ve
arama yaptı. İlk bağlantı ikinci derse yöneldiğinde seçim ve geçiş
denetimleri reddetti.

## Ek turlar

[Deney](../../tests/tur291/sinir.py) karşılaştırmayla karar veren
12–15 çözümlerinde her koşulu ayrı ayrı doğru, yanlış, küçük eşit
ve büyük eşit biçimine çevirdi. Her kopya yeniden derlendi. Yalnız
başarıyla biten programın farklı çıktısı yakalama sayıldı.

| Ders | İlk | İkinci | Üçüncü | Son | Ek girdiler |
|---|---:|---:|---:|---:|---|
| 12 · Yaş | 2 | 3 | 4 | 4 | 14, sonra 13 |
| 13 · Stok | 2 | 3 | 4 | 4 | 6, sonra 5 |
| 14 · Kargo | 3 | 3 | 3 | 4 | Son kontrolde 39 |
| 15 · Saat | 1 | 3 | 4 | 4 | 9 ve 17, sonra 8 ve 18 |

Örneğin saat 7'de sürekli kapalı diyen çözüm doğru görünür. Saat 9
bu yanlışı yakalar. Saat 8 ise açılış sınırını bir saat erkene alan
çözümü ayırır. 14. derste yalnız 40 lira denenince her tutarı
ücretsiz sayan program geçiyordu. 39 lira bu son farkı gösterdi.

## Yeniden çalıştırma ve kalanlar

Depo kökünde aşağıdaki komutlar kullanılır. ARM hedefi hazırlıkta
KEMGU-OS imajını kurar. İki tarifin de deney sınırı 60 saniyedir.

```sh
make -j1 -f tests/drivers/Makefile.drivers calistir_tur291
make -j1 -f tests/drivers/Makefile.drivers calistir_tur291_arm
```

Dersleri değiştirdikten sonra `python3 -B tests/tur291/sayfa.py --yaz`
ile HTML kopyasını yenile. Normal kapı bayat kopyayı reddeder.

Konak ARM64 Linux. Düzenli konuk kapısı ARM64 kullanıyor.
Ek ölçümde aynı altı adım HTML273'ün x86_64 açılışıyla da geçti.
Bu ikinci koşum yerel deney olarak kaldı.
İlk saat hedefi için okur süresi ölçülmedi. Yeni derleyici kusuru
gözlenmedi. Tam, geniş ve dayanıklılık takımları paralel koşum
kuralı gereği çalıştırılmadı.
