# Açılışta bekleme

İlk olaydan önceki aralıklar [ölçümde](codex279_olcum.tsv) yer alıyor.
İkinci x86_64 koşumunda TCG eklentisinde beklemeye geçerken önceki
bloğun simgesini aldım. Bekleme sınıfından çıkarken iki monoton zamanın
farkını topladım. Kesmeden dönen parçaları özgün çağrıya mal etmedim.

| Önceki blok | Geçiş | Bekleme ms |
|---|---:|---:|
| bd_sur_sinirli | 570 | 82,137 |
| bd_baglanti_bekle | 25 | 79,267 |
| bd_ic_yurut | 10 | 5,240 |
| bm_yurut | 29 | 0,033 |
| uefi_apic_kur | 3 | 9,696 |
| LAPIC, IRQ0, xHCI dönüşleri | 86 | 67,251 |

- USB depo okuması zaten döngü bitini gözlüyor. Olay geldiğinde
  bm_gc_olay_bekle erken döner, aktarım doğrulamasını tüketici yapar.
  Yönetim yolunda xHCI evre 900 için olay halkası aynı ipucunu
  verebilir. Ölçülen bm_yurut toplamı 0,033 ms, değişiklik tutulmadı.
- USB kök portunda 5 ms örnekleme aralığı ile 100 ms kesintisiz
  bağlantı, 150 ms gözlem ve 1 s üst sınır ayrı koşullar. İlk hazır
  port diğerlerinin gözlemini bitiremez. U3 çıkışında 20 ms ve
  10 ms toparlanma ile karışık aygıt devrindeki 30 ms korunur.
  Dayanaklar [önceki ölçümde](codex223_bulgular.md) belirtilen USB
  2.0 ve xHCI süreleri ile depodaki sürücü açıklamalarıdır.
- AHCI boş port DET=0 veya 4 ise beklemez. DET=1 için 100 kez
  en çok 1 ms aralıkla durum okunur. COMRESET darbesi ve PIT
  kalibrasyonu erken olayla kesilmez. NVMe hazır biti ve tamamlama
  fazı, AHCI komut durumu yoklamaları zaten sonlu.
- ARM64 kabukta PL011 girdisi olaya bağlı. Süreye konağın yanıtı da
  girer. Konak uykusu eklenmedi. Fiziksel donanım alt sınırlarında
  değişiklik yapılmadı.

## Bağımsız kurulumlar

Taban ayrıntı koşumunda (tur0) bd_baglanti_bekle girişinden
0,479 ms sonra bd_sabit_bul, 6,166 ms daha sonra bd_nvme_sur,
13,601 ms daha sonra bd_ahci_sur başladı. Sonraki bh_hublari_kur
işaretine kadar 145,392 ms geçti. Bunun 124,860 ms kadarı bekleme.
Bu son pencere USB yoklamasına dönüşü de içerir, tek başına AHCI
süresi sayılmaz. NVMe ve AHCI bu yolda USB gözlemi içinde zaten
çalışıyor. Yavaş kurulumda 50 ms sınırını aşınca tam pencere yenilenir.
USB tanısı açıkken ve bağlı SATA bulunmadığında aynı sıra varsayılmaz.

İlk olaydan önce ağ ve ses kurulumuna girilmedi. Olaydan sonra
QMP'den ag_model ve ses_hda_pci birlikte dolu okundu. Böylece
ertelenen işin gerçekten yapıldığı da görüldü. ARM64'te ana disk
VFS için, RAMFB ilk kare için gerekli. Ağ aygıtı yoktu. Yeni iş
parçacığı veya sıralama değişikliği tutulmadı.
