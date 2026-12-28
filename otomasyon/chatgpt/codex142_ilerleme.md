| Madde | Önce | Sonra |
|---|---|---|
| G390 ca, 44 kat | 274.496 KiB, tek düğümde 16.525 hesap | 10.240 KiB, tek düğümde 137 hesap |
| G390 krg, 12 kat | 19.360 KiB, 112.983 ömür bayrağı sorgusu | 4.888 KiB, 844 sorgu |
| G390 ca / krg, 128 kat | 2 GiB sınırı nedeniyle tabanda denenmedi | 29.696 / 31.616 KiB |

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
