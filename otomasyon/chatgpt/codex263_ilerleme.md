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

### Sonuçlar

Teslim ölçümlerinde büyük çekirdekler için `taskset -c 5-9,15-19`
kullandım. GNU make seri, 143 girdilerinin alt yapımı en çok iki iş.
Aşağıdaki hedefler `make -j1` ile çalıştı. Paket, kurulum ve lint
için `-f tests/drivers/Makefile.drivers`, Sürüm143 için
`-f Makefile -f tests/drivers/mk/143-surum.mk -f tests/drivers/mk/153-editor.mk`,
154, 158 ve 178 için kök ve ilgili sürücü mk dosyası kullanıldı.

| Kapı | rc | Kanıt |
|---|---:|---|
| calistir_paket263 | 0 | 34,7 sn, 12 arşiv ve 3 ELF reddi, yanlış konak reddi, iki tek açılış ve kapanış |
| yinele263 | 0 | 56 sn, iki üretim aynı, tek bayt farkı reddedildi |
| calistir_kurulum244 | 0 | 70 üye, 50 modül, temiz evde 17 adım |
| calistir_surum143 | 0 | 111 sn, 89 ve 8 üye, iki QEMU. İki 'skipped 0' satırı, atlanan test yok |
| calistir_belge154 | 0 | 421 örnek ve 26 olumsuz deney |
| calistir_sabotaj158 | 0 | İlk rc=2 bayat envanter. Araçla yenilenince 1181 kayıt, 452 çözülemeyen, 0 hata. Dokuz yeni dolaylı çağrı çalışma anında doğrulandı. |
| calistir_kapi_kayit | 0 | 1357 canlı satır, 1070 farklı kapı |
| calistir_kapi178 | 0 | 10 test, 4 karşı örnek |
| calistir_kapi_kapsam | 0 | 631/631 çağrı |
| calistir_uretilenler | 0 | 65 dosya güncel |
| calistir_belge_baglari | 0 | 163 belge. İki güncel belge zaten envanterde, 263 tablosu yalnız başlık. |
| calistir_tarif_tasinabilir | 0 | 233 dosya |
| calistir_chatgpt_kopru | 0 | Son seçili koşumun içinde kart ve 323 test geçti. |
| lint | 0 | 7 sn, uyarı yok |

Harita yenilendikten sonra aynı seçici komutu 13 hedefle 1518 sn
çalıştı. 12 hedef geçti. Son hedef `calistir_x86_surucu_seri`
içinde [HIZ176](../../docs/drivers/codex263_yamalar/C263-002.md)
durdu. Sonuç rc=2. Paket kapısı bu koşumda da 36,8 sn ile geçti.
`build/263-secili-son.log` içinde 11 atlama satırı var. Biri iki
yönetici komutunu ve fiziksel USB işlemini, beşi düşük konuk belleğini,
beşi de konukta başarılı bir alt deneyin atladığı girdileri bildiriyor.
Seri grubunda hatadan sonra kalan alt deneyler çalışmadı.

Çalışma sırasında `h0/k120` 520de9d51'den ee251a137'ye ilerledi.
Dal ilk tabanda kaldı. Hareketli ada göre dört ek fark karşı dalın
değişiklikleri. Kapsam için görev kaydı f56c353cd esas alındı.
Tam, geniş ve dayanıklılık takımı koşulmadı. Ağdan indirme,
gerçek donanım denemesi, birleştirme, push ve PR yapılmadı.

Son paketle işlemci seçimi olmadan tekrar 60 saniye sınırına
ulaşıldı. Test işlemine kapasite seçimi eklendi. Açıkça verilen
küme dışına çıkmama, az sayıda hızlı işlemci, eşit kapasite ve
kapasite bilgisinin bulunmaması denemeleri 4/4. Dışarıdan taskset
vermeden `make -j1 -f tests/drivers/Makefile.drivers calistir_paket263`
39,0 sn, rc=0. İki QEMU ve 12 arşiv ret satırı var.

Kapanış 23.37 TSİ, yaklaşık 67 dakika. İkinci doğrudan paket kapısı
36,0 sn, rc=0. Kalıcı paket yeniden doğrulandı. Sabotaj, kapı kaydı,
üretilenler, belge bağları ve lint de tekrar geçti. Görev kaydından
sonra 25 yol izinli. İki üretilmiş tablo ayrı son commit'te.
