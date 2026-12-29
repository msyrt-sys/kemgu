# Dalga 191 ilerlemesi

29 Aralık 2026, TSİ 23.00. Taban `entegre/paket117` (20d7ae3a3),
görev 75362f5cb, dal `codex/dalga191`. Son koşum talimatına göre
`src/` ve `selfhost/` değişmedi. Bölümlerde seçicinin listesini
`python3 -B tools/kapi/kapi_secici.py --taban entegre/paket117` ile okudum.
Tam, geniş ve dayanıklılık takımları kapsam dışı.

1. **23.03 · İşlemler.** C191-001 ve C191-002 nedeniyle yeni yerleşik
   desteği engelli. Kullanıcı işlevleriyle dokuz denetimli örnek
   `calistir_vektor191` ve `dogrula.sh` ile geçti. Tablo üst sınırını
   17 yapmak ve 1. biti 0'a yazmak ayrı ayrı çıkış 1, yarıları takas
   etmek çıkış 6 verdi. SIMD LLVM kapısı 5/5. İlk kayıtta Git'e
   alınmamış yollar ölü satır sayıldı. Seçim sekiz kapı.
   Yolları ekledikten sonra kayıt denetimi geçti (995 kapı).

2. **23.08 · Matris.** 486 dönüşüm, 66 karıştırma (55'inde yarılar),
   6 maske boyu ve 1 bayt tablosu. Her şekil için 100.000 rastgele vektör
   ve ek uçlar, ARM64'te -O0 ve -O2 geçti. İkinci şeridi ilkinden alınca
   `cevir_0_2_1 tur=-16 şerit=1` ile çıkış 1. x86_64 için iki nesne
   derlendi. qemu-user yok. Kâhin işlevlerini ayrı derleterek kapı süresi
   46,67 saniyeden 20,75 saniyeye indi. Seçim dokuz kapı.

3. **23.09 · Makine kodu.** İki hedefte onar gövde, clang 18.1.3 -O2.
   Değişken şerit okuma yerine 16 sabit seçim ve maske için ağırlıklı
   toplam kullanıldı. Döngülü tablo bozması ARM64'te b.ne, x86_64'te
   jmp nedeniyle reddedildi. İşlev kapısı 21,40 saniyede geçti. Tablo ve
   maske için birkaç komut hedefi açık. Seçim dokuz kapı.

4. **23.11 · Tip ve sınır.** 11 tek değişiklikli ret ve 11 karşı örnek
   hem --check hem --llvm ile geçti. V001, V002, V009, T001, E004,
   CT002 ve CT003 kodları birebir okundu. Şerit -1/4 ve kaydırma -1/32
   iki kipte beklenen sekiz paniği verdi. Geçersiz dört sabit seçim
   üreteçte reddedildi. Yeni yerleşikler için derleyici içi tanı
   sabotajı uygulanamadı. Seçim dokuz kapı.

5. **23.15 · Tarama.** Beş desen × 513 uzunluk × dört iş, 65.536 süzme
   maskesi ve UTF-8 örneği iki kipte geçti. A, devam baytı, ters eğik çizgi
   ve dört şeritlik kaydırma bozmalarının dördü çıkış 1 verdi. Sonuncuda
   uzunluk aynı kaldı, bayt karşılaştırması yakaladı. CPU 0 medyanında
   SIMD C'ye göre bayt %86,3, UTF-8 %107,2, JSON %96,8, süzme %34,5.
   Süzme hedefin altında. Seçim dokuz kapı.
