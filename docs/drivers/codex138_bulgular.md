# Dalga 138 · Bulgular ve elenen ölçümler

## C138-001 · Sıfır tahliye eşiğiyle kabuk IR süresi

Ek stres denemesinde `KEMGU_TAHLIYE_ESIK=0 build/d138/taban --llvm --mimari x86_64-none build/d138/kabuk.kem`
90 saniyede bitmedi. `taban` değişiklik öncesi 2a4bbc52 LTO ikilisi.
Girdi `test/yukleyici138/girdi.py` içindeki `birlestir` ile hazırlanır.
Aynı derleyici olağan eşikte 11 çiftte ortanca 499050 µs CPU ile IR üretti.
Süre aşımı başvuru kolunda oldu, ASan koluna sıra gelmedi. Bu gözlemden
çökme ya da çıktı farkı sonucu çıkarılamaz. Tahliye kuralı değiştirilmedi.

## Geçiş ömrü ve gruplama

LLVM üretimi sırasında iki ayrıştırma zorunlu. İkinci ayrıştırmada taze
`Ayr` kullanımı korunuyor. Denetimin salt okunan kayıtlarını döngünün
ikinci turuyla sınırlamak, eşik aşılınca sonraki turda bunların tümünü
bırakıyor. Bu değişiklik tek başına 400 küçük kardeşin denetim belleğini
azaltmadı. Küçük girdiyle ilk turda tahliye bölgesi açılmayabilir.

Aşağıdaki arama aynı tohum ve `-O0` ile tekil tepe RSS ölçümleridir.
İlk tur için verilen KiB sınırı yeni gövdeye başlamadan önce sınanır.
Süre sıralaması bu tekil örneklerden yapılmadı. Her satırda ikinci
tur grubun kalanını işler.

| İlk tur, dosya | İlk tur, KiB | Küme | Kabuk IR KiB | Çekirdek IR KiB |
|---:|---:|---:|---:|---:|
| 1 | — | 24 | 158688 | 213764 |
| 8 | — | 64 | 111988 | 141148 |
| 1 | — | 64 | 158608 | 232456 |
| 6 | — | 24 | 118176 | 156796 |
| 12 | — | 64 | 115824 | 161744 |
| 16 | — | 96 | 112976 | 148164 |
| 10 | — | 72 | 116656 | 150880 |
| 12 | — | 80 | 118336 | 146292 |
| 16 | — | 128 | 114592 | 157936 |
| 12 | 2 | 64 | 158208 | 233120 |
| 12 | 4 | 64 | 158672 | 191368 |
| 12 | 8 | 64 | 143488 | 131244 |
| **12** | **16** | **64** | **109632** | **135280** |
| 12 | 2 | 48 | 158752 | 232860 |
| 12 | 4 | 48 | 135072 | 200488 |

Örneğin 8/64 yelpaze IR'ında 41952 KiB, 12/64 ise 28788 KiB
gerektirdi. 12/16 KiB/64 seçimi iki büyük girdiyi ve küçük kardeşleri
birlikte gözetiyor. Farklı grafiklerde en iyi olacağına dair garanti yok.

## İmza, metin ve dizi kapasitesi

- [B3 denemesi](codex138/b30.tsv), `-O0`, üç çift. 32–256 arası
  bağ sayısına yarım kat ek pay, üst sınır 512. Yelpaze IR'ı
  29056 → 26708 KiB. Ortak ve yıldızda tek ek yaprak 400'lük diziyi
  büyüttü. Tepeler 33056 → 34496 ve 38592 → 39872 KiB. Elendi.
- [B4 denemesi](codex138/b4.tsv), LTO, 11 çift. 256 üzerinde ortak
  alt modüle bir yer eklemek üç sığ grafikte IR tepelerini 28928 →
  26656, 33056 → 30432 ve 38528 → 35968 KiB'ye indirdi. Ancak
  `ku_yol` seçili adları da sayıyor. Kabuk arşivinde boş kapasite
  6346904 → 8871672 bayta çıktı. Bu nedenle genişlemeyi doğrudan
  yollara bağlayan B6 ölçüldü.
- [B5 denemesi](codex138/b50.tsv), `-O0`, beş çift. Hazır imza
  başına yalnız `ith.yaz` dizisini ayırıp LLVM ön geçişine ağaçları
  ve tam imzaları taşımadım. Kabuk IR'ı 109372 → 109312 KiB, çekirdek
  135424 → 135476 KiB. Çift süre oranları 0,9829 ve 0,9836, yelpazede
  1,0113. Bellek kazancı tutarlı değildi. İlk turdan taşınan bölgenin
  ömrü değişmediği için ek tabloyu tutmadım.
- Aynı adres iki kez sayılmadığında kabuktaki eş içerikli metinlerin
  fazlası 672682 bayt. Bu sayı eş dizgilerin tekilleştirilmesiyle
  kurtarılabilecek içerik için üst sınır. `ic` ile `mg_ic` aynı kaynağa
  başvuruyor. `yollari_cevir_metin` dönüşüm gerekmiyorsa özgün metni
  döndürüyor. Sözcüklemenin ayrı bayt dizisi değiştirilmiş yollara
  da yer açabiliyor. Onu salt okunur kaynakla birleştirmedim.
