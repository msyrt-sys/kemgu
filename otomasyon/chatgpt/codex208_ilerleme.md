# Dalga 208 ilerleme

Başlangıç `4ede3f827` (ortak ata `4d8c1843f`). Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımı entegrasyona ait. Her bölümde seçicinin çıktısı önce çalıştırmadan incelenir. Tam takıma genişlerse yalnız bölüm kapıları çalışır.

## 1. Harita

`tools/kosucu/harita208.py` zaman dökümünü, profil CPU saniyesini, 12 paylık kabul tablosunu ve make önkoşullarını birleştiriyor. 1.518 kayıt, 2 hata, duvar 3.681,595 sn. İlk graf 361 hedef. Ölçüm eksiği olan genis189 tek başına 11/11 geçti (2,38 sn). Eski günlüğün anahtar tekrarları ve süreç senaryoları ayrı sayıldı.

`hiz179_arm` 11,962 sn, `akis184_arm` soğuk 200,647 sn (kâhin 199,72 sn), ARM KVM ve 42 açılış denetimi başarılı. `dalga64_test.py` 12/12. `make -j1 test_secili TABAN=4ede3f827` 5 kapı seçti, yüzey haritası bayat olduğundan rc=2. Üretim son commit'e bırakıldı.

## 2. Ortak ürün

IR çalışma zamanı ile tarihsel RAMFB imajı doğrulanan ortak depoya alındı. `calistir_takim208` 3/3, 0,99 sn. Aynı boy ve zaman damgasında araç, kaynak, modül, çalışma zamanı ve bayrak değişimleri ayrıştı. İki okuyucu bir kez üretti. Yabancı damga, eksik grup ve bayat bayt reddedildi. Seçici 19 hedefe genişledi. Paralel koşum eki gereği bundan sonra bölüm kapıları ve kapanış listesi kullanıldı.

## 3. Sıra

Eski sırayı ve yeni tek pay önceliğini aynı önkoşul grafında karşılaştırdım. 12 CPU payı ve 16 GiB tavanla üç etkin yuva varsayımı 75,55 dk veriyor. 74 dk koşumunun yuva kaydı yok. Sıra denemesi ve 182 geçti (5 + 22 test). Bütçe kapısında 58 koşucu testinden shellcheck gerektiren biri atlandı. Köprü kart + 323 geçti. ARM akışının sıcak tekrarı 19,544 sn.
