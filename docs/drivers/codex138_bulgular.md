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

## Ölçüm aracının yanlış alarmı

İlk karşılaştırma aracı `--checkdump` için stderr boşluğunu da aradı.
`test/check_korpus/c6_001_alan_indeks.kem` dosyasında taban ve aday
çıkış 0, stdout 11 bayt (`T022`, satır 7, sütun 102) ve stderr 164
bayt üretti. İki akış da ayrı ayrı `cmp` ile eşleşti. Aracın ek
boşluk varsayımını kaldırdım. stderr karşılaştırması her girdide sürüyor.

## Sığ girdi ölçümünün tekrarı

İlk [101 çift](codex138/sig.tsv), taban ve üretim ikilileri aynı
zamanda korpus doğrulamasında da çalışırken alındı. Sıfır modülde
check 558 → 627 µs, llvm 654 → 788 µs. Tek modülde check 669 → 755 µs,
llvm 845 → 955 µs. [Ön kontrol](codex138/gurultu.tsv) aynı ikilinin
iki çalıştırmasıydı. Çıktı sakin görünse de başlatma maliyetini gerçek
çiftlerle aynı anda ölçmüyordu. İlk farkın nedeni kesinleşmedi.

İkişer ayrı kopyayı dönüşümlü ölçtüm. İlk 128 turda aynı çekirdekte
ayrı bir süre ölçümü de vardı. Sıfır modül check/llvm ve tek modül
check/llvm için tur farkı ortancaları +4,25 / +28,25 / −5,75 / −18,75
µs, aynı ikili içindeki mutlak fark ortancaları 66,5 / 73 / 75 / 97 µs.
Diğer süre ölçümü bitince [128 turu yeniden koştum](codex138/kisa2.tsv).
Bu kez farklar −0,5 / +11,25 / −2,25 / −19,75 µs, aynı ikili içindeki
oynaklık 42 / 58 / 61,5 / 84 µs. Bu ölçekte tekrarlanabilir ek
maliyet ayırt edilmiyor. Alt milisaniye sonuçları için hızlanma iddiası yok.
