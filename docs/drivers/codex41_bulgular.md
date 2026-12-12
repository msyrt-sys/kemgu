# Dalga 41 bulguları

## C41-001 — Dolu hedefin korunması

`kur --onayla` mevcut bölümler veya tanımlanamayan ham veri bulunduğunda yazmayı reddeder. Boş hedef ve aynı USB'den yarım kurulumun yeniden denenmesi desteklenir. Mevcut bölümleri koruyarak boş bir aralığa kurulum için eski GPT girdilerinin ve iki kopyasının ayrı bir işlemsel güncelleme yoluna ihtiyacı var. Kâhin NVMe imajındaki tanık baytların ve imaj SHA-256 değerinin değişmediğini iki derleyicide ölçtü.

## C41-002 — İlk açılışta ayar dizini ve açılış günlüğü

Boş iç diske kurup USB'siz açtıktan sonra `ayarlar` çalıştırılınca iki derleyicide `dizi sinir ihlali (i=-1, boyut=3)` çıktı. İlk açılışta ayar dizini yazımı FAT32'yi kirli bırakıyordu. Açılış günlüğü bunu görünce veri bölümü sırasını `-1` yapıyordu. Dizin yazımı açılış günlüğünden önce kalıcılaştırıldı ve ayar komutu geçersiz bölüm sırasını açık hatayla reddediyor. C ve öz tanılar `build/dalga41/ayar-duzenle-c-tekrar.log` ve `build/dalga41/ayar-duzenle-self-tani.log` altında.

## C41-003 — Bölünmüş tam takımda aralıklı QEMU hataları

Bölüm 10'un ilk denemesinde ağ koşucusunun SNTP kâhini 3.594.974.001 µs ölçtü ve beklenen 3.600.000.000 µs değeri için 5.000.000 µs sınırını 25.999 µs aştı. Yerel koşucuda aynı kapı iki derleyiciyle üç ayrı koşumda geçti. İkinci denemede SNTP yeşildi. Ağ koşucusunda `calistir_kem_os_ayristirici` ilk konuk komutunun `a` tuşu için sekiz saniyelik tüketim sınırına ulaştı. Bu kapı üç yerel tekrarda ve üçüncü bölünmüş koşumda geçti. Üçüncü denemede ağ koşucusundaki `calistir_bm_x86_program15`, `baslat hesapla (2+3)*4` satırında `HATA usb okuma araligi` verdi.

İkinci ve üçüncü denemenin yerel parçaları çıkış 0 verdi. Üç denemenin arşivleri sırasıyla `build/dalga41/ara10-ilk.log`, `build/dalga41/ara10-ikinci.log` ve `build/dalga41/ara10-ucuncu.log` altında. Ağ koşucusunda görülen hataların ortak nedeni doğrulanamadı.
