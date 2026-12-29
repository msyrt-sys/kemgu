# H6 · KEMGU-OS nerede zaman harcıyor?

**Açılışta en büyük pay %79,25 ile OVMF ve EFI'de.** Konukta en büyük
kazancı FAT zinciri verdi. Aynı 512 baytlık sektördeki 128 bağlantıyı
gezerken her adımda listeyi baştan aramak, açılışta 46,43 milyon ek
komut çalıştırıyordu. Masaüstünde başlıca açık hâlâ kaydırma. Değişen
1.782 piksel için 428.800 piksel sunuluyor.

29 Aralık 2026 · `make -j1 calistir_hizos173` · x86_64, 1 vCPU, 256 MiB,
1280×800, QEMU 8.2.2. Aşağıdaki tek koşuda 35 ölçüm alındı.
**TCG süresi donanım hızı değildir.** Aynı ayarda hazır Linux konuğu
olmadığından karşılaştırma aynı işi yapmak için zorunlu veri miktarına dayanır.

| İş · TCG süresi donanım hızı değildir | Konuk komutu | İş miktarı ve yorumu |
|---|---:|---|
| OVMF + EFI / çekirdek / tarama / masaüstü | 901,43 / 7,34 / 28,65 / 200,03 milyon | %79,25 / %0,65 / %2,52 / %17,59. Sabit bekleme istekleri 146 ms, erken dönebilenlerin tavanı 216,75 ms |
| Fare | 195.806 | 98 piksel, 392 B. Değişen 26 pikselin 3,77 katı |
| Sürükleme | 8.797.100 | 435.232 piksel, 1.740.928 B, 23,69 kat |
| Tuş | 717.799 | 12.544 piksel, 50.176 B, 57,81 kat. IRQ'dan ilk GOP çağrısına 657.981 komut, QMP'den görünür harfe 84,83 ms |
| Kaydırma | 16.297.159 | 428.800 piksel, 1.715.200 B, 240,63 kat |
| NVMe / AHCI / USB | 1,07–2,72 milyon | Her yönde ve düzende 8 × 4 KiB. Dağınıkta asgari 8, sıralıda bir isteğe sığan işi deney 8'e bölüyor |
| TCP al / gönder | 1.907.954 / 225.717 | Seçili işlevler. Yön başına 64 KiB, 47 veri çerçevesi, alt sınır 45. Eş her parçayı beklediği için pencerenin en çok %6,39 / %4,27'si dolu |
| Başlat / 16 uyku ve dönüş | 22.059.448 / 136.349 | 17 dilim girişi. Başlatma komutunun tamamında yalnız sıfırlama 20,30 milyon |
| PID / boru / ayır ve geri ver | 187 / 3.690 / 37 | İşlem başına yaklaşık değer. Boru aynı süreçte 64 B yazıp okur, bellek deneyi 64 B kullanır |
| Hatalı sayfa erişimi | 460.087 | Koruma sayfası hatasından kabuğa dönüş |
| Seçici, 1 / 8 / 32 yuva | 34 / 132 / 468 | En uzak hazır yuvayı bulmak için seçim başına. Gerçek 32 süreç dört sekizli grup |

## Hangi değişiklik işe yaradı?

- FAT arama ve zincir okuma **64.948.240 → 18.516.918** komut, %71,5 azalma.
- Boşlukların arka plan ve seçim çizimini koruyup ön plan çağrısını atlamak,
  kaydırmada gövde ve glifi **5.926.857 → 4.081.929** komuta indirdi, %31,1 azalma.
  Dört görüntünün görev çubuğu dışındaki RGB özetleri aynı kaldı.
- Her değişiklik ayrı geri alındığında hız kapısı ilgili sayaçta kırıldı.
  Sonraki en büyük fırsatlar USB'de parça birleştirme, süreç belleğini sıfırlama
  ve kaydırmada sunulan alanı küçültme. [Ölçüm sınırları ve bulgular](codex173_bulgular.md).
