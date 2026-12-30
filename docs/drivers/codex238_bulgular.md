# Dalga 238 — ardışık aygıt aktarımı
- 1 MiB okumada işlem komutları NVMe'de %80,73, AHCI'de %83,79 ve USB'de %82,72 azaldı.
- 64 KiB yazmada aynı sırayla %30,43, %27,42 ve %26,01 azalma ölçtüm.
- NVMe 4 KiB okumada bekleme turu ortancası 2'den 6'ya çıktı. İşlem komutları %10,89 arttı.
- Eski ve yeni sürümde 100.000 rastgele isteğin verisi, sırası ve 9.085 boşaltma eşleşti.
- Virtio değişmedi. Büyük isteklerde en çok komutu hâlâ DMA verisini taşırken harcıyoruz.

## İstek başına işlem komutu

| Aygıt | Boyut | Okuma önce → sonra | Yazma önce → sonra | Ham KEMGU/Linux son O / Y |
|---|---:|---:|---:|---:|
| NVMe | 4 KiB | 12.197 → 13.525 | 14.953 → 11.419 | 0,866 / 1,620 |
| NVMe | 64 KiB | 91.831 → 86.467 | 83.425 → 58.042 | 1,721 / 1,469 |
| NVMe | 1 MiB | 7.018.890 → 1.352.280 | 1.300.370 → 1.223.612 | 5,015 / 5,060 |
| AHCI | 4 KiB | 11.561 → 10.182 | 13.463 → 9.389 | 0,120 / 0,312 |
| AHCI | 64 KiB | 84.919 → 83.812 | 78.288 → 56.825 | 1,425 / 1,589 |
| AHCI | 1 MiB | 8.232.509 → 1.334.710 | 1.218.534 → 1.197.868 | 5,056 / 5,162 |
| USB | 4 KiB | 24.289 → 18.868 | 25.967 → 19.250 | 0,290 / 0,661 |
| USB | 64 KiB | 98.380 → 93.049 | 88.354 → 65.374 | 1,448 / 1,024 |
| USB | 1 MiB | 8.430.199 → 1.456.477 | 1.421.062 → 1.337.141 | 4,213 / 4,183 |
| virtio | 4 KiB | 5.105 → 5.105 | 4.614 → 4.614 | 0,265 / 0,697 |
| virtio | 64 KiB | 77.693 → 77.693 | 69.585 → 69.585 | 2,367 / 2,710 |
| virtio | 1 MiB | 1.242.493 → 1.242.493 | 1.112.765 → 1.112.765 | 4,953 / 6,237 |

## Ölçümü yorumlama

İlk iki sonuç sütunu bir isteğin işlem komutlarını gösteriyor. KEMGU için beş, Linux için üç
bağımsız açılışın sütun başına ortancasını aldım. [24 satırlık tablo](codex238_olcum.tsv)
ham komutları, işlem komutlarını, MMIO okuma ve yazmalarını, bekleme turu
ve istenen µs toplamını, ham KEMGU/Linux oranlarını içeriyor. O okuma, Y yazma.
[312 ayrı pencere](codex238_ornekler.tsv) ortancaları yeniden hesaplamak için
yeterli. Linux satırlarındaki çizgi ölçülmeyen alanı gösterir. Linux virtio
serisinde bir açılış ayraçtan önce zaman aşımına uğradı. O serinin yerine
yeniden çalıştırdığım üç açılışın tamamını kullandım.
%3 altındaki farkları kazanç saymadım. Komut sayısı aktarım süresi veya MB/s vermez.

- QEMU 8.2.2, x86_64 TCG, tek qemu64, 256 MiB RAM, ağ kapalı, Clang 18.1.3
  -O2. NVMe, AHCI ve xHCI için q35, virtio-blk için microvm kullandım.
  Her açılışta build/ altında aynı 4 MiB ham imajı sıfırdan kurdum. LBA 0'dan
  okudum. Yazma adresi bayt olarak 1 MiB + istek boyu. Her boyuttan sonra
  bir kez boşalttım. Okuma verisinin her baytını konukta, üç yazmayı ve
  dokunulmayan alanları son imajda konaktan doğruladım.
- Sayaç Dalga 207 TCG eklentisini kullanıyor. Aygıt kurulumu, desen üretimi,
  sonuç denetimi, seri çıktı ve boşaltma iki ayraç dışında. KEMGU'da istek
  kurulumu, adımlar, sayaçlar ve veri hareketi içeride. Linux 6.8.0-139-generic
  için yerel çekirdek ve initrd modülleriyle PID 1, O_DIRECT, pread64/pwrite64
  ölçüldü. Sistem çağrısı, kesmeler ve o sırada çalışan diğer çekirdek işleri
  Linux sayısına dahildir. Oran ham konuk komutlarıyla hesaplandı.
- İlk üç sürücüde işlem sütunundan yalnız bm_gc_olay_bekle çıkarıldı.
  Durum makinesi ve yinelenen yoklama işi içeride. MMIO, GcIstek üzerindeki
  32/64 bit yazmaç işlemleridir. DMA belleği ayrı. Pozitif Bekle isteklerini
  saydım. İstenen süre gerçek geçen süreyi göstermiyor.
- Virtio için üretimde kullanılan runtime/kem_virtio_blk.kem yolunu ölçtüm.
  16 KiB başına bir vblk_zincir bildirimi, bellekte used halkası yoklaması.
  Tur, ayrı derlenmiş dma_soluklan içindeki PAUSE sayısıdır. Süreli Bekle
  yoktur. İşlemden PAUSE/RET ve vblk_gonder gövdesinin tamamı, sabit işler
  dahil çıkarıldı. Bu yüzden aygıtlar arası kıyas için ham sütun kullanılmalı.
  Üretim yolu kapsam dışında. Virtio işlem sayılarının değişmemesi beklenir.

## Sürücü değişiklikleri

1. 10cf87887 tabanını ve güncel altı sürücü dosyasını aynı koşucu ile ölçtüm.
   NVMe 4 KiB okumada ortanca bekleme 2 turdan 6'ya çıktı. İşlem sayısı
   %10,89 arttı. Ham ortanca 13.343 → 50.810 oldu. İki turdaki gözlemler 12.197 → 10.597, dört turdakiler
   14.503 → 12.061. Bekleme sıklığı değişince ham maliyet de değişiyor.
2. NVMe SQ girdisinde değişmeyen alanları tek sıfırlamada kurdum. 64 KiB
   aktarımın son PRP listesinde 4.096 yerine kullanılan 120 baytı yazdım.
   AHCI'de FIS ve PRDT aynı komut tablosunda hazırlanıyor. Genel amaçlı
   kurucuların alan denetimleri korunuyor.
3. NVMe ilk turda, ilk ms sonrasında her turda ve arada faz görülürse
   kabulden önce CFS okuyor. Kimlik için ikinci CQ okuması korunuyor.
   NVMe 1 MiB okumada MMIO okuma ortancası 72 → 32 oldu.
   AHCI'de PxIS her turda okunuyor. İlk ms içinde CI doluysa TFD'yi
   erteliyorum. CI boşalınca ve uzun beklemede TFD denetleniyor.
   Bir parçada NVMe SQ/CQ için iki, AHCI PxIS/CI için iki yazma sürüyor.
4. USB Normal ve Link TRB'leri tek tahsiste kuruluyor. BOT evreleri arasındaki
   beş boş geçiş kalktı. Yuva doluyken yeni istek alınmıyor. Kısa paket
   veya artık bayt başarıya dönüşmüyor. Son olayda çevrim değişimi sınandı.
   CBW, veri ve CSW için üç zil ve üç ERDP yazması korunuyor. Sonraki evre
   öncekine bağlı olduğundan aygıt komutlarını birleştirmedim.
5. Eski ve yeni sürümü aynı 100 tohumla, her birinde 1.000 istekle çalıştırdım.
   NVMe 40.000, AHCI ve USB 30.000'er istek. Modellerde 1–4 sektör yanında
   her 251. adımda 129 sektörle parça sınırı geçildi. NVMe modelinin 8 KiB
   sınırını ayrıca 64 KiB PRP testi ve QEMU tamamlıyor. Python SQ, FIS ve
   CBW'den işlemi, LBA'yı ve uzunluğu çözüyor. Her DMA yazısı, okuma yanıtı,
   son imaj ve 3.594 + 2.729 + 2.762 boşaltma eski sürümle aynı. Bu eşlik
   disk komutları içindir. MMIO yoklamaları ve boş geçişler değişti.
6. calistir_aygit238 kısa koşumda kayıtlı üç özeti, bağımsız modeli,
   sürücü sınırlarını ve 24 TCG penceresini denetliyor. Kapı Linux veya
   Git geçmişi gerektirmiyor. Son koşu 11,68 saniye sürdü ve 168 bozmayı reddetti.
   Komut tavanları 24.000, 106.000 ve 1.800.000.
   Süreli beklemenin her turuna 1.500 ek komut payı var. Sınamalar
   [ilerleme notunda](../../otomasyon/chatgpt/codex238_ilerleme.md).

## Ek turlar ve kalan maliyet

İkinci turda en pahalı üç 1 MiB okumada ilk veri alınırken tüm sonuç için
yer ayırdım. USB'de boy istek başında biliniyor. Doğrudan çerçeveye
aktarımda ek dizi yok. Üçüncü turda bu üç sürücünün tek parçalık
yazmalarında girdiyi taşıyıcıya doğrudan verdim. Girdi Bitti/Hata gelene
kadar korunuyor. Parçalı yazmalarda yalnız ilgili aralık kopyalanıyor.

1 MiB'de bm_bellek_oku yaklaşık 920 bin, bm_bellek_yaz yaklaşık 790 bin
komut harcıyor. İlk üç sürücüde bayt_ekle 304.384 komut daha alıyor.
Bu iki ortak kod alanı kapsam dışında. Gerçek donanım ve çok uçuşlu
kuyruklar ölçülmedi. Ek Dalga 174 kapısındaki eski fd modeli sorunu için
[C238-001](codex238_yamalar/C238-001.md) örneği ve yama önerisi var.

## Yeniden ölçme

Depo kökünde aşağıdaki komutlar sırayla çalışır. Linux karşılaştırması için
yerel bzImage ve açılmış initrd sırasıyla build/d238/linux ve build/d238/init
altında bulunmalı. Karşılaştırma dışındaki testler bunları kullanmaz.

```sh
~/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_aygit238
~/sinirli.sh python3 -B tests/aygit238/esle.py
~/sinirli.sh python3 -B tests/aygit238/olc.py --taban -n 5 >build/once238
~/sinirli.sh python3 -B tests/aygit238/olc.py -n 5 >build/sonra238
~/sinirli.sh python3 -B tests/aygit238/linux.py build/d238/linux build/d238/init >build/linux238
python3 -B tests/aygit238/rapor.py build/once238 build/sonra238 build/linux238
```
