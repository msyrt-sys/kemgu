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
