# Dalga 263 · Yerel çalışma kaydı

30 Aralık 2026, TSİ. Başlangıç 22.30. Dal `codex/dalga263`,
taban `h0/k120` (520de9d51), değişmeyen görev kaydı f56c353cd.
Koşumlar seri make veya en çok iki iş, aynı anda tek QEMU.
Elle yürütülen programlar `/home/msyrt/sinirli.sh` altında.
Günlükler bu ağacın `build/263-*` dosyalarında.

## 1 · Linux x86_64

- [x] 22.34 · `python3 -IB tests/paket263/linux.py` geçti. ELF64,
  main ve çalışma zamanı kaynakları. Kısa başlık, AArch64 makine kodu
  ve değiştirilmiş Linux hedefi reddedildi. `calistir_kurulum244`
  70 üye, 50 modül ve 17 adım geçti.
- Konakta x86_64 libc geliştirme dosyaları ve qemu-user yok.
  Son bağ hedefte. Aynı IR'yi ayrıca ARM64'e derleyip geçici arşivde
  bağlama, kurma, ilk örneği denetleme ve kaldırma adımlarını sınadım.
  Üretilen örneğin hedefi x86_64-pc-linux-gnu. Bu deney x86 çalıştırma
  kanıtı sağlamaz. Clang -O1 denemesi 99,8 sn, -O0 7,9 sn.
rc=0 sn=1194 atlama=0

## 2 · Tek komut ve yinelenebilirlik

- [x] Seri üretim 51,0 sn. Aynı girdilerle bağımsız ARM ve x86
  işlerini birlikte çalıştırınca 25,4 sn. Yedi dosya bayt bayt eşleşti.
  143 yolunun mevcut sırası değişmedi. Hız sonuçları yük altındaki tek
  gözlemler. İki yeni üretim 73,6 sn, iki dış liste geçti. Tek baytlık
  ARM veri diski bozması karşılaştırmayı düşürdü.

## 3 · İlk açılış ve USB

- [x] Tek tek QEMU TCG, ağ kapalı ve geçici disk katmanı.
  ARM64 0,15 sn, x86_64 4,39 sn. İki mimaride tek açılış,
  seri kabuk yanıtı ve kapanış geçti. Her ikisinde de
  `echo yanlis` ile beklenen yanıt gelmeyince denetim reddetti.
  Sonrasında altı özet aynı. Fiziksel aygıt kullanılmadı.

## 4 · Sürüm taslağı

- [x] Mevcut sürüm ve kurulum belgeleri güncellendi. Kaynaklar,
  QEMU donanım tarifi, araç gereksinimleri, kapsam ve sınırlar eklendi.
  Belge envanterinde 85 ve 92 kayıtları yinelenmedi.

## 5 · Arşiv denetimi

- [x] 22.56 · Dış liste ve arşiv içindeki liste ayrı sınandı.
  Eksik arşiv, bozuk dış özet, kesik gzip, eksik üye, simgesel bağ
  ve bozuk iç özet reddedildi. Altı ek örneğin ilk ölçümü 0/6.
  İki turda yeniden sınanacak.

## 6 · Paket kapısı

- [x] 23.00 · Geçici üretim, SHA256SUMS, olumsuz örnekler, ELF ve
  sıralı QEMU açılışları. Üreticiden bagla.py çıkarılınca kapı eksik
  üye hatasıyla rc=2 verdi. Satır geri kondu ve tek eşleşme sayıldı.
  İlk birleşik koşum ARM açıldıktan sonra 60 sn sınırına çarptı.
  İç denetimi doğrudan sınayınca aynı diskleri her örnekte yeniden
  okumak gerekmedi. Altı ret 0,74 sn. Kapı
  `taskset -c 5-9,15-19` ile 36,1 sn. Farklı yük ve işlemci
  seçimi nedeniyle bu farkın tamamını kod değişikliğine bağlamıyorum.

## Ek havuz

- [x] İkinci tur 23.00 · Üye izni, güncel sürüm, USTAR sonu.
  Çalıştırma izni kaldırılmış kemgu, özeti yenilenmiş başka sürüm ve
  tar sonuna ek veri ilk turda 0/3, düzeltmeden sonra 3/3 ret.
  Önceki altı örnek de geçti.
- [x] Üçüncü tur 23.01 · Aynı üç alanda kur.sh zaman damgası,
  yenilenmiş özetle bozuk ELF bölüm tablosu ve değiştirilmiş ilk
  örnek. İkinci turda 0/3, üçüncüde 3/3. Toplam arşiv retleri 12.
- [x] 23.01 · Çapraz arşivin ilk hali bağlama için ayrı komut
  istiyordu. Artık aynı kur.sh bağlama adımını başlatıyor. ARM64'te
  x86_64 arşivinin kurulması hedefe yazmadan reddedildi.
  Geçici yerli nesneyle bağlama, ilk örnek ve kaldırma yeniden geçti.
