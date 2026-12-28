| Madde | Önce | Sonra |
|---|---|---|
| G390 ca, 44 kat | 274.496 KiB, tek düğümde 16.525 hesap | 10.240 KiB, tek düğümde 137 hesap |
| G390 krg, 12 kat | 19.360 KiB, 112.983 ömür bayrağı sorgusu | 4.888 KiB, 844 sorgu |
| G390 ca / krg, 128 kat | 2 GiB sınırı nedeniyle tabanda denenmedi | 29.696 / 31.616 KiB |
| G154 generic 2.000 → 8.000, -O0 | 91.605 → 1.861.399 µs (20,32×) | 106.994 → 425.233 µs (3,97×) |
| G154 üç dizin işlevinde dallanma | 3.067.936 → 552.730.506 | 1.013.289 → 4.096.800 (4,04×) |
| G400 2/3/5 kat, 6 değer | 15 panik, 3 doğru | 18 doğru, 0 panik |
| G399 bağlamsız −(2^63+1), −(2^64−1) | 2 kabul | 2 T043 |

# Dalga 142

Taban `a4ff099f`, AArch64 Linux. 8 MiB yığın, 2 GiB kullanıcı kapsamı.
Deneyler 29 Aralık 2026 TSİ 01.50'de başladı. Sayaçlar geçici LLVM kopyasında,
RSS ayrı süreçte ölçüldü. İlk taban ölçümü hazır -O2/LTO, ilk aday -O0.
Tohumun ürettiği taban IR'ı hazır IR ile aynı.

## A1 · G390

- Kapalı generic ağaçta D-1296 ön geçişinin iki eş yanıtı aynı çağda paylaşılır.
  Asıl geçişte her argüman denetlenir. Beklenen tip dizininde son kayıt kazanır.
  Ömür bayraklarında her alt tipin sonucu aynı örneklemede yeniden kullanılır.
- 128 katta ca için 61.907 doğal tip hesabı (düğüm başına en çok 305),
  krg için 9.428 ömür bayrağı sorgusu. Aday kendini derledi, IR karşılaştırması geçti.
- `selfhost/*` seçimi `test_tumu` olduğundan paralel koşum eki gereği doğrudan bölüm kapıları kullanıldı.

## A2 · G154

- `tests/girdi98/sekiller.py` içindeki generic üreticisi, --llvm, CPU 9, yedi koşunun
  en küçük kullanıcı + sistem süresi. İki boyutta da tabanla aynı IR.
  `kh_ara`, `km_ekle`, `kh_ekle_k` içindeki LLVM dal komutları sayıldı.
  Adın bütün baytları başlangıç kovasını belirler. Eşitlik ve sıra aynı kaldı.

## B3 · G400

- Üretici blokta değerli dönüş ararken denetleyicinin boş fn_psay dizisini okuyordu.
  Denetleyici yine eksik tipleri sayar. Üretici yalnız değerli dönüşün varlığını sorar.
- İki ve üstü yerinde kapanışta yalnız T → T zincirinden geçen birim değerde
  beklenen sayı tipi içe taşınır. Tam32 bir(), tam64 bir() ve 8589934599,
  metin "İz", kesirli64 42.75 ve bir() derlendi, her biri 42 döndü.

## B4 · G399

- Tekli eksi gezintisinde doğrudan tamsayı operandı için lit_sigar kullanıldı.
  7 sınır × 5 bağlamda 35 deneme. Dört değişim, ikisi bağlamsız, ikisi
  kesirli64 bağlamında mevcut T001'e eklenen T043. Tam64 alt sınırı ve
  dtam64 üst sınırı korundu. 8 MiB altında kurucu ve aday IR'ı aynı.
