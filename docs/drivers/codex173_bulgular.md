# H6 ölçüm notları ve açık işler

[Sonuç sayfası](codex173_hiz.md) · 29 Aralık 2026 · taban `272a7394f`.
Tekrar için depo kökünde `make -j1 calistir_hizos173`. Komut, her iş için
bir JSON satırı, alt sınır oranları ve karar basar. **TCG süresi donanım
hızı değildir.** Kapı duvar saatine göre karar vermez. Bekleme döngüleri,
kesmeler ve sanal aygıtların hazır olma anları komut sayısını da etkiler.

## Ölçü birimi ve sınırlar

- QEMU 8.2.2 TCG, tek vCPU, 256 MiB. Dalga 115 eklentisi yürütülen çeviri
  bloklarının komut sayılarını blok başlangıç adresine göre toplar. İkinci
  eklenti seçilmiş konuk adreslerinde toplamı örnekler. Gösterge blok
  düzeyindedir, işlemci çevrimi veya kesin emekli komut sayısı vermez.
  Yalnız `build/` altındaki geçici birleşik konuğa eklenen sayaçlar da
  maliyete dahildir. İki ayrı açılışta yeni imaj kullanılır.
- OVMF ve EFI, çekirdek ELF girişine kadardır. Sonra sırasıyla
  `ps2_kesme_kur`, `kabuk` ve görünür terminal istemiyle boşta masaüstü
  sınır alınır. Tarama aralığı kabuğa kadar diğer hazırlıkları da içerir.
  Son dilim, USB'den kullanıcı ELF yüklemeyi içerir. `sabit_us` ve
  `olay_tavani_us` yalnız `bm_gc_olay_bekle` isteklerinin toplamıdır.
  İkincisinde olay erken dönebilir. Bu değerler geçen zamana eklenmez.
- Masaüstü sayacı GOP'a sunulan dikdörtgenlerdeki piksel toplamıdır.
  Bir piksel dört bayt. Ara katmanların bütün yazmaları sayılmaz.
  İlk ve son QMP görüntüsünde saat çubuğu dışındaki değişen RGB üçlüleri
  alt sınırdır. Oran geçici çizimleri de kapsar. PS/2 tuşu için ilk GOP
  girişi ve gerçek glifin görüntüde doğrulanması ayrı ölçülür. QMP
  gecikmesine gözlemcinin bekleme ve denetim süresi dahildir.
- Aynı ayarlar için hazır bir x86_64 Linux çekirdeği ve kullanıcı ortamı
  bulunmadı. Konak aarch64. Karşılaştırma, işi değiştirmeden taşınması
  gereken bayt ve istekler üzerinden yapıldı. İşlemci komutlarının bir
  Linux hız oranına çevrilmesi mümkün değil.

## Disk ve ağ

**TCG süresi donanım hızı değildir.** Her hücre 32 KiB için konuk komutudur.
`blok173` girişinden kabuk hazır işaretine kadar desen üretimi, okumada
bayt doğrulaması ve sürücü beklemesi dahildir.

| Aygıt · TCG süresi donanım hızı değildir | Sıralı oku | Sıralı yaz | Dağınık oku | Dağınık yaz |
|---|---:|---:|---:|---:|
| NVMe | 2.718.879 | 1.528.272 | 2.317.205 | 1.071.124 |
| AHCI | 2.440.486 | 1.423.116 | 2.446.224 | 1.420.221 |
| USB | 2.484.441 | 1.886.488 | 2.478.767 | 2.033.584 |

Her hücrede 8 doğrudan çağrı, QMP'de 8 işlem, 32.768 bayt ve konukta
32.768 bayt DMA kopyası. Sıralı 32 KiB, 64 KiB tavanla bir isteğe sığar.
Dağınıkta aradaki sektörleri taşımadan en az sekiz istek gerekir. Yazma
sonrasında imajın son ayrılmış deney alanı boşluklarıyla karşılaştırılır.
Her yük baytı için DMA sınırında bir aktarım sayıldı. Buna sürücünün
parça ile dizi arasındaki bir aktarımı eklenince iki mantıksal kopya çıkar.
İkincisi kaynak incelemesinden gelir. NVMe'de `kes` ve sonuç döngüsü,
AHCI'de `s.bayt` döngüleri, USB'de `parca_baslat` ve `birlestir`.
Ayırıcı içindeki büyütme kopyaları buna dahil değildir.

Ağ, dış bağlantısı olmayan yerel Ethernet eşiyle TCP yankısıdır. İki yönün
PCAP yükleri aynı 65.536 baytın SHA-256 özetiyle sınanır. MTU 1500, MSS
1460 için en az 45 veri çerçevesi gerekir. Her yönde 47 ölçüldü, 1,044 kat.
Uçuştaki tepe 1.400 bayt. Son ACK ve ilan edilen pencereden hesaplandı.
47 yankı beklemesi toplam 107,76 ms. ACK ve başlıklar dahil telden açılan
70.874, tele hazırlanan 68.228 bayt. Bir veri çerçevesinin yükü alımda
tel → paket → RX, yankıda RX → TX, gönderimde TX → paket → tel yolunu
izler. Bu 2 + 1 + 2 mantıksal aktarımın dış uçları ve yankı sayaçlıdır.
Halka içi adımlar kaynak incelemesidir. Hücre genişliği teldeki bayt
sayısından farklı olabilir. Alımda `tcp_al` ve `ag_tcp_girdi`, gönderimde
`tcp_cikar` ve `ag_donanim_gonder` simgeleri sayılır. 56.121.321 komutluk
bütün tura konsol ve bekleme de dahildir.

## Süreç ve bellek

Başlatma `kxs_hazirla` ile kullanıcı ana işlevi arasındadır. PID döngüsü
256 çağrı, boru 64 yazma ve okuma çifti, bellek 1.024 ayırma, son alana
yazma, okuma ve iade çifti içerir. Kullanıcı kitaplığındaki `mt_ayir`
ve `mt_iade` kullanılır. Koruma sayfasında beklenen #PF yalnız hatalı
süreci bitirir. Ölçüme kabuğun dönüşü dahildir. Talep üzerine sayfalama
ölçülmedi. Her denemede serbest çerçeve sayısı baştaki değere dönmelidir.

16 adet 1 ms uyku ile çağrı girişinden sonraki çağrıya kadar ölçülen tur
başına 8.522 komut, bekleme ve yeniden çizelgelemeyi içerir. Saf yazmaç
değişimi tek başına ölçülmedi. `donus` dilime son girişten bir sonraki
çağrıya kadar olan kısmı ayırır. En kötü seçim deneyi 4.096 kez hazır tek
biti en uzağa koyar. 1, 8 ve 32 yuva için döngü dahil toplam 139.716,
541.516 ve 1.917.772 komut. Gerçek sekizli işte ebeveyn yedi çocuğu
başlatıp çıkışlarını denetler. Sekiz süreç 172.567.012, dört grup
690.270.039 komut tuttu.

## Açılıştaki ilk beş maliyet ve kapsam dışı bulgular

İlk koşuda firmware ve simgesiz bloklar çıkarıldığında en pahalı beş
simge sırasıyla FAT arama, USB birleştirme, memcpy, olay bekleme ve
memset idi. FAT düzeltildi. Masaüstü kaydırması ayrıca düzeltildi.
Aşağıdakiler inceleme kayıtlarıdır. Derleyici kusuru kanıtlanmadı.

- **C173-001 · USB sonuç sahipliği.** `drivers/usb/depo.kem` içindeki
  `birlestir` 31.919.273 komut. Yanıt parçası ve birikmiş sonuç bağımsız
  değiştirilebilir diziler. Doğrudan aynı diziyi atamak bu özelliği bozar.
  Çok parçalı okuma ve yeniden denemede sahiplik kanıtı olmadan kopyayı kaldırmadım.
- **C173-002 · Çalışma zamanı kopyası.** Çekirdeğin `memcpy` simgesinde
  28.370.625 komut. Bu toplam tek çağırana atfedilemez. Önce boy ve
  çağıran dağılımı ölçülmeli. Ortak yordam kapsam dışında.
- **C173-003 · Bekleme.** `runtime/mimari/x86_64/kem_gc_yurut.kem`
  içindeki `bm_gc_olay_bekle` ilk koşuda 26.223.057 komut. Başka bir
  koşuda 12.764.771. TSC ve MMIO yoklaması aygıtın hazır olmasına bağlı.
  Sabit süreyi kısaltmak donanım koşullarını değiştirir.
- **C173-004 · Süreç belleği.** Açılışta `memset` 20.258.063 komut.
  Tek başlatmanın kabuk komutunda da 20.299.080. `kem_surec_hw.kem`
  içindeki `kxs_bellek_sifirla` her çerçeveyi temizler. Sıfırlama
  güvencesi korunmalı. Aynı dosyada `KXS_YUVA_ADEDI=8` olduğundan 32
  yuvalı maske deneyi eşzamanlı 32 sürecin kanıtı olamaz.
- **C173-005 · Ağda konsol maliyeti.** TCP turunda `ekran_kod` tek başına
  36.779.637 komut. `runtime/mimari/x86_64/kem_ekran_bga.kem` ve PSF
  yolu, verinin yanında yazdırma maliyeti oluşturuyor. Tüm turdan salt
  TCP aktarım hızı çıkarılmamalı.
