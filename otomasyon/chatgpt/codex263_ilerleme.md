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

## Seçim ve bölüm kapıları

Her bölümden sonra `make -j1 test_secili TABAN=h0/k120` çalıştırıldı.
Günlük adları `build/263-secili-N.log`. Sayılan atlama yok.
Yeni sürücü kapısı yüzey tablosunu değiştirdi. Üretim son adıma
bırakıldığı için 2–6 arasındaki seçici duruşları aynı önkoşulda.
Bölüm kapıları ayrıca çalıştı.

| Bölüm | Seçili rc | Süre (sn) | Ayrı doğrulama |
|---|---:|---:|---|
| 1 | 0 | 1194 | Beş hedef, BELGE15 8 kaynak ve 178 komut, HIZ175 17 modül. |
| 2 | 2 | 7 | İki üretim aynı. İlk paket kapısı 45,2 sn. |
| 3 | 2 | 9 | QEMU eklenince 49,9 sn. |
| 4 | 2 | 9 | Belge154 421 örnek, 26 ret deneyi. |
| 5 | 2 | 7 | Altı iç ve dış ret, ardından yeniden kabul. |
| 6 | 2 | 9 | Üretici bozması kırmızı, geri alınca yeşil. |

## Teslim ölçümü

Üretim ve denetim için `make -j1 -f tests/drivers/Makefile.drivers paket263 denetle263`
geçti. Dizin `build/paket263`. Yerel SHA-256 listesi aşağıda.

```text
da065cad0d38cf886614a72b48a0e5504d33bbff210c5110884d48077addd499  USB.md
521e3bebf59ff99cf053585f324f4ddc7b74d90d24cf9df8811941aa316d68e1  arm/kem_os.img
9d73484e3c93fd3f79f93ebf8b2f5d5a6d311b6f4b162e980f658f85dc408e48  arm/veri.img
e267457570d7404220f9f270dcda653c5ad1d88cb2b99ac2d9a2435e7047a942  kem_os_usb.img
a3e5c6e1bcb1f6d735019f18d32da4b29b7ec33faeb1784329cff8bf4146d1b9  kemgu-ilk-1.0.0-aday1-x86_64-linux.tar.gz
7ab5b76b144d7d7c3501633830f724495c0589b416d63bd48fa929b37e70c43c  qemu.sh
```
