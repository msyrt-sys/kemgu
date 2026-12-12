# Dalga 41 bulguları

## C41-001 — Dolu hedefin korunması

`kur --onayla` mevcut bölümler veya tanımlanamayan ham veri bulunduğunda yazmayı reddeder. Boş hedef ve aynı USB'den yarım kurulumun yeniden denenmesi desteklenir. Mevcut bölümleri koruyarak boş bir aralığa kurulum için eski GPT girdilerinin ve iki kopyasının ayrı bir işlemsel güncelleme yoluna ihtiyacı var. Kâhin NVMe imajındaki tanık baytların ve imaj SHA-256 değerinin değişmediğini iki derleyicide ölçtü.

## C41-002 — İlk açılışta ayar dizini ve açılış günlüğü

Boş iç diske kurup USB'siz açtıktan sonra `ayarlar` çalıştırılınca iki derleyicide `dizi sinir ihlali (i=-1, boyut=3)` çıktı. İlk açılışta ayar dizini yazımı FAT32'yi kirli bırakıyordu. Açılış günlüğü bunu görünce veri bölümü sırasını `-1` yapıyordu. Dizin yazımı açılış günlüğünden önce kalıcılaştırıldı ve ayar komutu geçersiz bölüm sırasını açık hatayla reddediyor. C ve öz tanılar `build/dalga41/ayar-duzenle-c-tekrar.log` ve `build/dalga41/ayar-duzenle-self-tani.log` altında.
