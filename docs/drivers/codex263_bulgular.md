# Dalga 263 · Yerel sürüm adayı

- x86_64 Linux arşivi hazır. Son bağlama hedefteki C kitaplığıyla yapılır.
- ARM64 ile x86_64 imajları iki temiz üretimde bayt bayt eşleşti.
- İki QEMU konuğu seri komuta karşılık verdi ve kapandı. Disk özetleri korundu.
- Arşiv denetimi iki ek tur sonunda on iki bozuk örneği reddetti.
- x86_64 Linux çalıştırması ve fiziksel USB doğrulaması açık. Yayın yapılmadı.

## Yeniden üret

Linux'ta [kurulum gereksinimlerini](../../belgeler/surum/1.0.md#yerel-sürüm-paketini-dene)
hazırladıktan sonra depo kökünde çalıştır. Üretici Python 3.11 veya
yenisini, Git, GNU make, Clang, LLVM ve LLD araçlarını kullanır.
Konuklar için iki QEMU sistem ikilisi ve OVMF gerekir. Derleyiciyi
kök yapım hazırlar. [Çekirdek üreticisi](../../tools/surum/derle.py)
her alt komuttan önce en az 10 GiB kullanılabilir bellek arar.

```sh
make -j1 -f tests/drivers/Makefile.drivers paket263
make -j1 -f tests/drivers/Makefile.drivers denetle263
make -j1 -f tests/drivers/Makefile.drivers yinele263
make -j1 -f tests/drivers/Makefile.drivers calistir_paket263
```

İlk komutun çıktıları `build/paket263/` altında. İkinci komut
arşivi çıkarmadan denetler. Karşılaştırmada güncel depoyu kullandığı
için aynı kaynak sürümünde çalıştır. Üçüncü komut iki geçici dizinde
sıfırdan üretir. Son komut kendi geçici paketini sınar.

## Önce ve sonra

| Alan | Başlangıç | Sonuç |
|---|---|---|
| Dil | 244 arşivi çalışan makinenin derleyicisini içeriyordu. | Konak şablonu geçici ağaçta x86_64 Linux için açıldı. Clang, güncel IR'den ELF64 ET_REL üretti. Kurucu yerel çalışma zamanını derleyip bağlar. |
| Sistem | 143 arşivindeki imajları elde etmek için dil ve sistem paketlerini birlikte kurmak gerekiyordu. | Aynı üreticinin imaj yolu iki çekirdeği eşzamanlı derliyor. İlk seri üretimle aynı baytlar. Açılmış dosyalar doğrudan QEMU'da kullanılabilir. |
| Açılış | 143 arşiv içinden seri kabukları sınardı. | 263 çıktısı aynı başlatıcı ve bağımsız seri denetiminden geçti. Yanlış yankı her iki konukta reddedildi. |
| Sürüm | Mevcut taslak genel olanakları anlatıyordu. | [Sürüm taslağı](../../belgeler/surum/1.0.md) üretim, denetim, donanım ve sınırları, [USB kılavuzu](../../tools/surum/USB.md) önce sanal provayı anlatıyor. |
| Sağlama | İç liste aktarım hatalarını gösteriyordu. | Dış liste, üye kümesi, iç özetler, izinler, kaynaklar ve ELF bölümleri sınanıyor. |

## Ek havuz

İlk ölçümde dış özeti geçerli kalan altı bozmadan hiçbiri yakalanmadı.
Üç zayıf alan için ikinci ve üçüncü turda birer yeni örnek eklendi.
Her turda o turdaki üç bozmadan üçü de reddedildi.
[Olumsuz örnekler](../../tests/paket263/boz.py) her ret nedenini ayrıca arar.

| Alan | İkinci tur | Üçüncü tur |
|---|---|---|
| Üye bilgileri | Çalıştırma izni silinmiş başlatıcı | Sıfırdan farklı kurucu zamanı |
| İçerik | İç özeti güncellenmiş yanlış sürüm | İç özeti güncellenmiş farklı öğretici örneği |
| Dosya yapısı | USTAR sonuna ek veri | Sıfır bölüm tablosu konumlu ELF |

## Kalanlar

Bu konakta x86_64 için qemu-user veya Linux C geliştirme dosyaları
bulunmadı. [C263-001](codex263_yamalar/C263-001.md) son bağın ve çalıştırmanın
sınırını kaydeder. Veri bütünlüğü denetimi, bağımsız bir imzanın
sağlayacağı kaynak doğrulamasını sunmaz. Aynılık aynı araç sürümlerinde
ölçüldü. ARM çekirdeği ve veri diski QEMU virt içindir. USB kalıbı
yalnız sanal x86_64 UEFI ile sınandı. Gerçek aygıta yazılmadı.

Ölçümler ve SHA-256 değerleri [ilerleme notunda](../../otomasyon/chatgpt/codex263_ilerleme.md).

## Kapanış

Paket kapısı iki doğrudan koşumda 39,0 ve 36,0 saniyede geçti. Kapasite seçimi öncesinde
paylaşımlı konakta iki koşum 60 saniyeyi aştı. Test süreci Linux'un
izin verdiği işlemciler arasında en yüksek kapasitenin en az yüzde
doksanına ulaşan en az üç işlemci bulursa o kümede çalışır.
Diğer durumlarda mevcut seçim korunur. Süre sınırı ve doğrulamalar
değişmedi.

Görevdeki tüm teslim kapıları geçti. Son seçili koşumun son hedefi
[C263-002](codex263_yamalar/C263-002.md) nedeniyle kırmızı.
İlk taban ve sonradan ilerleyen taban aynı masaüstü karesinde
aynı sayaçları verdi. Bu dosyalar kapsam dışında bırakıldı.
