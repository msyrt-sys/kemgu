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
