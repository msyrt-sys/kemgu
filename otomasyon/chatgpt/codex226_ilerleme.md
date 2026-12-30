# Dalga 226 · 30 Aralık 2026, ARM64

Taban 4d7084565, üst dalın o andaki ucu a208d3a1d. Başlangıç 09.58.
Sınırlı kapsamda make -j2, deneylerde sinirli.sh ve taskset. Seçim ön sorgusu
`python3 -B tools/kapi/kapi_secici.py --taban 4d7084565`. Tam takıma
genişlerse paralel koşum eki uyarınca yalnız bölüm kapıları çalıştı.

## 1. Sekiz gerileme · 10.04

- 0470e4f03 ile aynı derleyicide rastgele sıralama 1,19 / 1,31 / 1,54×.
  Dört öğelik ilk geçişten sonra küçükte başları saklama, büyükte iki adayı
  okuma. Tek yöntemle orta boy 0,90× kalmıştı. İstatistik küçükte 1,43×.
- Ayrı dallarda ekleme ile i genişletmesi 0,39× kaldı, kaldırıldı.
  Ortak ekleme ve vektörle ASCII denetimi 1,29×. Karma 1,33×.
  Kısa tekrarda eski ikiye katlama gövdesine döndüm (0,971×).
  Üç haneli sayıda önce yerleşik dönüşümü seçen kol 0,996×.
  Son ikisinde kazanç iddiası yok. 512 baytta toplu tekrar 0,70×, kaldırıldı.
- Üç grupta 10000'er eşlik, son kısa tekrar gövdesinde 2048 ek eşlik.
  lig215 iki kez yeşil (90 ölçüm, 29 bozma), lig206 yeşil (28 tavan).
  Dörtlüde üçüncüyü, büyük birleştirmede sağ adayı, İ'nin ikinci baytını,
  ASCII kuyruğunu ve ilk tekrar bloğunu bozmak ayrı ayrı FARK verdi.
  Seçici test_tumu döndürdü.
