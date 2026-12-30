# Dalga 234 — on küçük proje

Başlangıç 30 Aralık 12.39, ARM64 Linux, dal `codex/dalga234`. Taban `h0/k119-onar` (699d706f7), görev d8b6f7409. Seçici için dalın ilk commit'i d8b6f7409 kullanıldı. Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları çalıştırılmadı. Seçim yasak takım veya ağ kapısı içeriyorsa bunun yerine bölüm kapısı koşuldu. Üretilen ikililer sinirli.sh kapsamında.

1. 12.42. Satır numaralı arama, yazımı koruyan JSON biçimi ve son sütun CSV özeti. dogrula.sh ve calistir_ornek234 geçti. 6 birim, 15 Python eşliği, 19 ret ve özgün yazım sınaması. Bozma kopyalarında sıra, girinti ve işaret değişiklikleri 11, 21, 31 verdi. Seçici test_tumu istedi.

1 devam. Harita satırından sonra test_secili sekiz hedef seçti. İlk koşu statik grafın alt yapımdaki beş kaynağı görmediğini bildirdi. Köprü kartına tek başına modül denetimi eklendi. Beşinin de tip denetimi geçti. Yüzey denetimi şimdi yalnız beklenen bayat tabloyu bildiriyor. Grafik dogrula.sh içindeki --kart dalını diğer çağrılardan ayıramıyor, 169 tüketici bağımsız yürütme sayısı değildir.

2. 12.45. HTTP/1.0 örneğinde KEMGU istek üretir, yanıtı çözer ve sunucu yanıtı kurar. Python soket taşıyıcısı yalnız 127.0.0.1 kullanır. İlk Python çalışmasında ayrılmış is adını düzelttim. dogrula.sh ve dört projenin kapısı geçti. 3 yeni yanıt eşliği, 5 ret, Python HTTPServer, http.client ve ortak koşuda toplam 5 TCP alışverişi. Content-Length +1 bozulunca kod 41. test_secili rc=2, yalnız KAPI_YUZEY_HARITASI.md bayat.

3. 12.46. Günlüğün sekiz ayrı açılışında yazma, yeniden oynatma, silme, hatalı toplu istek, yarım ve bozuk kaydın korunması geçti. RLE için beş çift yön ve altı ret. dogrula.sh ve altı projenin kapısı geçti. Değer yerine anahtar yazma 51, koşuyu iki artırma 61. test_secili rc=2, yüzey tablosu bayat.

4. 12.49. Öncelik ve parantezli yorumlayıcı, yasal hamle listesi, iki küreli PGM ve kesirli dönüşüm eklendi. Satranç kâhini ışınlarla aday üretir, KEMGU tüm hedefleri dener. Şah açan geçiş, rok, terfi ve mat dahil 8 konum eşit. dogrula.sh ve on projenin kapısı geçti. Çarpma, son sütunlar, parlaklık ve sıcaklık ofseti bozulunca 71, 81, 91, 101. test_secili rc=2, yüzey tablosu bayat.

5. 12.50. Çerçeveli akış kipinde de 57 yanıt bayt bayt eşit. taskset -c 5, bir ısınma sonrası 11 ölçümün en küçüğü. İlk tam tabloda K/P oranları sik 9,26, ara 5,35 ve depo 4,73 ile başta. Kalanları 0,02–1,21. Ham veriler build/234-ilk.tsv. dogrula.sh ve calistir_ornek234 geçti. test_secili rc=2, yüzey tablosu bayat.

Ek havuz, ikinci tur. 12.51. Sıkıştırmada UTF-8 bayt dizisinden kesit, aramada bol_metin ile tek geçiş ve depoda tam anahtar denetimli zincirler. CPU 5 üzerinde 11 tur en az süreler sırasıyla 5634 → 579, 1118 → 484 ve 514 → 196 µs. Üç değişiklik de korundu. Kova 56'ya düşen 8 ve 20 için ayrı zincir sınaması eklendi.

Ek havuz, üçüncü tur. 12.52. İkinci tur oranlarında ara, depo ve json en gerideydi. İlk üçlüyü tamamlamak için sik de yeniden ölçüldü. JSON bayt taraması 498 → 249 µs, günlük satırlarını bol_metin ile ayırma 196 → 163 µs, RLE geçici metinlerini kaldırma 579 → 407 µs. Aramada satır numarasını ayrı ekleme 484 → 478 µs ile %3 altında kaldı, doğrudan satır taraması 503 µs verdi. İkisi de çıkarıldı. Yeniden ölçüm build/234-son.tsv. On projenin kapısı, dogrula.sh ve 11 bozma geçti. Kayıt, kapsam, kapi178 ve taşınabilirlik geçti, sabotaj158 yeni bozma betiğini envanterde bekliyor.

Boru denetimi. 12.53. Sıkıştırma ve HTTP çıktılarında komutun eklediği LF kaldırıldı. Boş metin dahil beş boru tam eşit. Kapının kendisinde üç bozma denendi. Sayacı kaydırmak birim 11, dosya kipinde LF eklemek istemci, ham girdiyi döndürmek akış sınamasında düştü. Üç make rc=2. Geçici kaynaklar geri yüklendi, derlemeler özel dizinle silindi.
