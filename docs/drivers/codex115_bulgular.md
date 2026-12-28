# Hayır, ölçülen turlarda yaşa bağlı yavaşlama saptanmadı

x86_64'te yaşlı konuk tur başına ortalama **309 ms** daha uzun sürdü.
%95 güven aralığı **−27 ile +645 ms**. Konuk komut farkı **+%0,101**
(%95 GA **−%0,149 ile +%0,350**). İki aralık da sıfırı içeriyor.
Eski sekiz saatlik kayıttaki artışın tamamını açıklayacak büyüklükte bir
iş artışı görülmedi. Daha küçük bir gecikme artışı hâlâ olası.

İlk tur daha ucuz. İlk turdan 480'e eklenen 160,48 milyon komutun
104,37 milyonu glif çizen `ekran_kod`, 22,05 milyonu `glif_indeksi`,
17,68 milyonu `konsol_kaydir_bolge` içinde. Konsol dolunca kaydırma ve
kirli satırları çizme maliyeti artıyor. 100'den 480'e `ekran_kod`
farkı yalnız 294.217 komut. Bu iki örnekte en büyük artış, boş
çerçeve sayan `uefi_bos_say` içinde 1.677.019 komut. Sürekli büyüyen bir
işlev saptanmadı. Bu nedenle masaüstü veya ayırıcı kodu değiştirilmedi.

## Eşli deney

İki QEMU aynı anda açık. Bir konuk kesintisiz 480 tur tamamladıktan
sonra diğer konuk aynı imajdan başlatıldı ve iki tur ısındı. Her çift
içinde iki kol sırayla çalıştı. Her kol 30 kez önce geldi. Sıra
`Random(115)` ile karıştırıldı. Fark, yaşlı eksi taze. Yüzde, çift
başına komut farkının taze kolun komut sayısına oranlarının ortalaması.
%95 aralıklar eş farklarının ortalaması etrafında 1,96 Newey–West
standart hatasıyla hesaplandı (Bartlett ağırlığı, üç gecikme).

| 60 çift | Yaşlı ortalama | Taze ortalama | Fark | %95 GA |
|---|---:|---:|---:|---:|
| x86_64, ms | 8.551,44 | 8.242,45 | +308,99 | −27,15 … +645,12 |
| x86_64, komut | 1.948.847.237 | 1.947.149.875 | +1.697.362 | −3.161.507 … +6.556.232 |
| ARM64, ms | 55,21 | 53,82 | +1,39 | −6,65 … +9,43 |
| ARM64, komut | 13.414.588 | 13.414.774 | −186 | −6.267 … +5.895 |

x86_64 turu 1024×768 GOP üzerinde altı uygulama, dosya işlemleri, fare,
klavye ve 39 ekran denetimi içeriyor. İmzalı PXE içeriği aynı, yazılabilir
diskler ve OVMF değişkenleri ayrı. Her iki disk için yazma sayısı 0.
ARM64'te 1280×800 RAMFB üzerinde gerçek EL0 masaüstünde virtio tuşlarıyla
ikinci terminal açılıp kapatıldı. Her iki odak değişimi ve olay bekleyişi
denetlendi. ARM64 sonucu bu daha dar etkileşim için geçerli.

## Komut sayısı ve kaynaklar

| Oturum | 1 | 100 | 480 | 1.000 |
|---|---:|---:|---:|---:|
| x86_64 eşli | 1.820.783.821 | 1.978.896.760 | 1.981.268.142 | — |
| ARM64 eşli | 13.526.928 | 13.411.669 | 13.408.253 | — |
| ARM64 önceki tek konuk | 13.514.797 | 13.405.724 | 13.407.745 | 13.404.908 |

QEMU 8.2.2 TCG eklentisi tek vCPU'da yürütülen her çeviri bloğunun komut
sayısını bloğun giriş adresindeki ELF simgesine yazıyor. Tur sınırları
arasında çekirdek ve kesme işi de sayılıyor. Bu yöntem blok ortasında
kesilen yürütmeyi tam ayıramaz. x86_64 oturumu 540. turda sonlandırıldı.
Önceki 45 tur yeni oturuma eklenmedi.

- x86_64'te 443. turda geçici alan düşüldükten sonra canlı heap
  9.621.440 bayttan 9.687.024 bayta çıktı ve 540'a kadar orada kaldı.
  65.584 baytlık basamağın sahibi belirlenmedi. İlk 480 turdaki eğim
  +59,76 bayt/tur, dört standart hata sınırı 82,40. Bu kayıt tek başına
  daha uzun vadede sızıntıyı dışlamıyor.
- İlk turda 103, 2., 3., 10., 100. ve 480. turlarda 104 serbest blok
  vardı. En büyüğü 1.302.464 bayt kaldı. Boş çerçeve 93.930, açık fd,
  soket, kopma, etkin süreç, dolu süreç yuvası ve iki günlük konumu 0.
  Kabuk düzenleyicisinin varsayılan geçmiş sınırı 16 komut, ekran
  halkasının sınırı 64 satır. Bu iki sınır kaynak kodundan okundu.
- ARM64'te 83 serbest blok ve en büyük blok 1.181.408 bayt kaldı.
  İlk turda 2.698, 100. ve 480. turda 2.696 boş çerçeve vardı.
  Oturum kapanınca 3.584 çerçeve geri geldi ve süreç tablosu boşaldı.

## Sekiz saatlik kapı

Dalga 109'un 480 dakikalık ham kaydında doğrusal gecikme eğimi
+3,919 ms/dakika. Kayıt komut sayısı içermiyor. O günkü süre
artışının kesin nedeni bu veriden çıkarılamıyor.

`calistir_masa109_8s` iki ısınma turundan sonra dakikada bir kez 480
tam tur alıyor. Konak yükünden bağımsız olarak konuk komut eğimi
dört Newey–West standart hatasını aşarsa kapı kırmızı. Süre eğimi ve
yük de raporlanıyor. Heap, çerçeve, fd, soket, saat sürekliliği,
iki seri kopmasından dönüş, ekran doğrulaması ve disk yazma
denetimleri korunuyor. Eksik sayaç veya eksik adım hata veriyor.

## G56 ve G241

G56'da hub olayının öncesi ve sonrası, aygıt değişimi, PS/2 yolu ve
kesme bekleyişi çevresinde sekiz durak kullanıldı. Her durakta ilk
`d` için 0x20 ve 0xa0 sırasıyla tüketildi. Halka kayıp sayacı
değişmedi. Kalan `onanim` ile donanım raporu geldi. USB geri takılınca
`pwd` bir kez yanıtlandı. İlk baytı yutan deney kopyası bilinmeyen
komutla kırmızıya döndü. Bu sekiz noktada ilk tuş kaybı görülmedi.

G241'de iki vCPU'lu ARM64 KVM konuğunda PID 2 AP'de 100 dilim
çalışırken BSP iş parçacığının çalışma süresi duvar süresinin
**%52,176**'sından **%0,999**'una düştü. Kaynak Linux `schedstat`.
BSP kesmeleri maskeleyip beklediğini bildiriyor, kutuyu tekrar okuyup
gerekirse WFI yürütüyor. AP kutuyu boşalttıktan sonra SGI 0 gönderiyor.
İşin bittiğini kutu belirliyor. Deney imajında 106 erken SGI alındı,
105 tamamlanma bildirimi düşürüldü. Zamanlayıcı ilerlemeyi sağladı.
Erken dönüş 0, BSP payı %1,158. Dört vCPU'lu yankı denetimi de geçti.
