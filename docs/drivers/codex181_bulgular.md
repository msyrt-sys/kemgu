# Dalga 181 · H5 çekirdek açılışı ve ağ

Taban `93193aeb0`. İncelemeler 33 (ağ) ve 34 (disk ve çok çekirdek). Sonuç, tabandaki iddia için verilmiştir. Her satırda modelin adı `tests/drivers/onarim181/` altındaki sınamayı gösterir. Hata numaraları modelin dönüşü veya yazdırdığı alt deney kodudur. Onarımlı durumda tümü sıfır döner. Bölüm kayıtları ve geri alma deneyleri [ilerleme notunda](../../otomasyon/chatgpt/codex181_ilerleme.md).

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_onarim181
```

Kapı üretim işlevlerini geçici dizinde saat, aygıt, kullanıcı belleği ve paket modellerine bağlar. Sanal saat sürelerini konak duvar süresinden ayrı değerlendirir. QEMU ve QMP çalışmaları bu kısa kapının dışında koşuldu.

## 34 · Açılış ve disk

| Madde | Karar | Kanıt ve sonuç |
|---|---|---|
| K-1 · SIPI bütçesi | Doğru | `sipi` modelinde 600 ve 500 ms tek tek bütçeye sığıyor. INIT tabanı ikinci AP'de 12 verdi. Her ilk SIPI öncesi alınan damgayla toplam 1 110 200 µs. Süreyi aşan AP'de sayfa yeniden kullanılmıyor, kayıt iptal edilip INIT gönderiliyor. İkinci INIT teslim edilemese bile geç AP kesme açamıyor. Her iki korumayı ayrı ayrı kaldırınca 19. |
| K-2 · ARM süreleri | Doğru | `arm` ile 40 ve 25 ms gecikmede ikinci ölçüm 10 ms idi (42). AP hazırlık anını yayımdan önce kaydedince 25 ms. Zaman aşımı hesabı ayrı. |
| E-1 · HPET | Doğru | `hpet` modelinde PIT 1,8 ve HPET 2 GHz. LAPIC 90 000'de kalıyordu (91). Son kalibrasyon ile BSP ve AP 100 000, HPET yokken 90 000. QEMU'da 10 APIC açılışında bağımsız sayaç ve IRQ denetimi geçti. |
| E-2 · HBA adresi | Doğru | `ahci` modelinde S64A kapalıyken 4 GiB hedefine tablo yazıldı (53). Artık tüm aralık önce sınanıyor. 4 GiB'dan 512 bayt önce tek sektör geçiyor, iki sektör reddediliyor. 64 bit aygıt üst adresi kabul ediyor. İki yönde denendi. |
| E-3 · CPU_ON hatası | Doğru | `orta` modelinde ikinci çağrı reddedildiğinde ilk AP kesme açtı (45). AP'ler BSP'nin sonuç yayımını bekliyor. Hata halinde yalnız BSP etkin, geç gelen AP duruyor. TCG'de ayrıca önbellek temizliği asm'sinin koşul bayraklarını bozduğu görüldü. `cc` bildirimiyle dört çekirdekte sıfır kalan iki yığın düzeldi. |
| Belirsiz 1 · ATAPI | Gösterilemedi | 31 ve 32 blokta DMA biti 1, READ(12) sayısı ve PRDT uzunluğu doğru. 33 reddediliyor. 32 × 2048 için iki baytlık sınır gerçekten sıfır. Fiziksel bir köprünün komutu reddettiği gösterilemedi. Kod korunuyor. |
| Belirsiz 2 · 16 bayt DMA | Gösterilemedi | Mevcut NVMe yolunda hizalı 16 bayt tamamlama kaydı okunuyor. Faz sözcüğü, `dsb sy`, alt sözcük ve ikinci doğrulama sırası korundu. Veri okuması en az 512 bayt. Bu yolu kullanan başka bir 16 bayt veri tüketicisi bulunamadı. |
| Belirsiz 3 · negatif sayfa | Doğru, doğrudan çağrıda | `sayfa` yazma yapmadan `rep stosq` sayısını yakaladı (131). Sıfır ve negatif değerler artık erken dönüyor. Üretim çağıranlarından negatif değer gösterilemedi. Pozitif yolda kirli sayfa QEMU deneyi geçti. |

## 33 · Ağ

| Madde | Karar | Kanıt ve sonuç |
|---|---|---|
| Y1 · dolu TX | Doğru | `soket` modelinde beşinci soket 32 tanımlayıcılı e1000e halkasında hata verdi (21). VirtIO tek tamponu 65535 → 0 sarmasında dolu kaldı (korumayı kaldırınca 23). Artık yer açılmadan sıra, uçuş ve alarm ilerlemiyor. Geçici dolulukta POLLERR yok. İade sonrası sekiz kesit çıktı. Dolu kuyrukta kabuk taşıyıcısı da ilerliyordu (25). Dört kabuk yolu ortak denetimi kullanıyor. İade sonrası ilk kesit 536 bayt. |
| Y2 · okuma | Doğru | `soket` içindeki ABI kolunda 32, 34 ve 35. Tamponlanan bayt önce okunuyor, ardından RST için −104 ve zaman aşımında −110 geliyor. Beş kapanış durumunda EOF ve okuma hazır biti birlikte. Yalnız −11 beklemeye dönüyor. |
| Y3 · erken kapatma | Doğru | `soket` içinde 200 ms sonunda kayıt kayboldu (61). FD ayrıldıktan sonra 300 ms aralıklı ACK'lerle 65 536 bayt sırasıyla, ardından FIN ve TIME_WAIT tamamlanıyor. Yeniden kullanılan FD'ye yazılmıyor. Kalıcı dolulukta kayıt sızdığı için (67) sahipsiz akışa sekiz azami RTO kadar ilerlemesizlik sınırı kondu. Gönderim kuyruğu küçüldükçe 480 s yeniden başlıyor. |
| E1 · tam halka FIN | Doğru | `tcp` içinde 64 088 + 1448 baytla FIN kayboldu (71). FIN yalnız doğru sıra konumunda tüketiliyor. Tam okuma sonrası EOF, sığmayan son baytta açık durum doğrulandı. |
| E2 · ölçekli pencere | Doğru | `tcp` içinde ölçek 2, MSS 2, iki bayt tüketilince ilan gerekmiyor. Kalan okumada ilan kaçıyordu (74). Artık ilk gösterilebilir açıklıkta pencere 16 384. |
| E3 · erken kesme | Doğru | `uyari` modelinde 100 µs sonraki olay 1 ms sınırına takıldı (101). Yalnız ilerleyen iş geciktiriliyor. 3 ms soket vadesi beklemeye de bildiriliyor (103). |
| E4 · ağ çağrısız tur | Doğru | `soket` içinde ortak kabuk ve ön plan adımı bekleyen sekiz baytı göndermedi (60). Artık etkin soket varken pompa çalışıyor. Y3 deneyi aynı adımla tamamlandı. |
| E5 · ortak aygıt | Doğru | `ortak` ikinci açılışı (112) ve kabuğun ELF paketini tüketmesini (113) gösterdi. Tek açılış ve ortak halkalar kullanılıyor. `soket` gerçek Ethernet, IPv4 ve TCP başlıklarıyla ayrıca DHCP sırasında kaybı gösterdi (116). Hedef IP uyuşmazsa etkin akışa teslim yok. Canlı eşzamanlı kabuk ve ELF aktarım hızı ölçülmedi. |
| E6 · son alan ve HTAB | Doğru | `http` içinde 82, 85 ve 86. Başlık ve son alanlar birlikte en çok 64 alan ve 8192 bayt. Sekme kabul ediliyor. Son alanla gövde uzunluğu değiştirilemiyor. |
| E6 · 1025–2048 bayt | Ret doğru, ARM sözleşmesinin ihlal edildiği iddiası yanlış | Genel ayrıştırıcı 2048'e izin veriyor. ARM akışı 1024 ile sınırlı. Dalga 176 `http.kem.in` sınaması 1025. bayt kabul edilirse 44 döndürüyor. Bu sınır korundu. |
| Belirsiz 1 · bellek | Tüm hedeflerde yeterlilik gösterilemedi | 32 × 2 × 65 536 = 4 194 304 bayt veri, ek dizi ve soket kayıtları hariç. ARM IR'da hücre bir bayt. Denenen konuklarda açılış geçti. Her RAMFB, RAM disk ve RPi yerleşimi sınanmadı. |
| Belirsiz 2 · sıkışık kopya | Doğru | `dar` ile 2048 × 1460 bayt yerleşik döngüye düştü (123). İki dizi de tek baytlık ve aralıklar geçerliyse doğrudan kopyalanıyor. Kenar baytları ve aynı dizide ileri kopya doğrulandı. AArch64 konakta dokuz ölçümün medyanı 5,39 → 2,24 ms. Süre eşik olarak kullanılmıyor. |
| Belirsiz 3 · örtüşen tekrar | Doğru | `tcp` içinde 2³² − 2'den başlayıp saran kesitin yeni sonu kayboldu (76). Artık eski ön ek atlanıyor. İlk kopya ve yeni son birlikte okunuyor, FIN sonrası sıra 3. Ek 512 SACK örneğinde sıra dışı iki bayt ilk kopyadan kaldı. |

## İncelemelerde sağlam bulunan yollar

Aşağıdaki kararlar belirtilen örnekler ve kaynak incelemesiyle sınırlı. Donanımın tüm zamanlamaları ve güç kaybı durumları için bir kanıt oluşturmuyorlar.

| İnceleme ve sıra | Karar | Dayanak |
|---|---|---|
| 33 · 1 | Doğru | 176'da 256 halka sarma ve boy örneği, 1460 baytta dört modül işlemi, 16 KiB tek okuma. Açık boy sayacı boş ve dolu halkayı ayırıyor. |
| 33 · 2 | Doğru | `tcp_al` girişte ofset, başlık ve veri sınırlarını denetliyor. `ortusme181` sıra sarmasından sonra ilk kopyayı doğruluyor. |
| 33 · 3 | Doğru | `tcp_cikar` SYN veya ölçek yokken 65 535'e kırpıyor. Ölçekli açılış E2'de ayrıca sınandı. |
| 33 · 4 | Doğru | Kısmi ACK yalnız onaylanan baytları siliyor. Kayıp deneyinde iki yönde 4 MiB aktarıldı, konuk ve PCAP ilk koşuda 140, son koşuda 135 tekrar saydı. İki koşuda da veri özeti eşleşti. |
| 33 · 5 | Doğru | SACK kapalı ve açık 64 MiB özeti eşleşti. Tekrar uzunlukları 1448 ve 300 bayt. SACK birikimli ACK olmadan halkayı boşaltmıyor. |
| 33 · 6 | Doğru | İlk ACK 0 ms, bir turda sekiz kesit. Gecikmeli onay kapalı. |
| 33 · 7 | Doğru | `sk_yeni` ve `tcp_yeni` sayaçları sıfırlıyor. `soket` dolu alım kaydını bırakıp aynı yuvayı yeniden kullanıyor. |
| 33 · 8 | Doğru, incelenen yollarda | RX gözlemi sonrası engel korunuyor. 176'da boş RX, 16 bit sarma, tablet bildirimi ve bölünmüş SYN geçti. Arka plan görev vadesi E3'te ayrı sınandı. |
| 33 · 9 | Doğru | 64 HTTP yanıtı, 1024 bayt tam sınır, taşmada ret. Tampon yeniden kullanılırken satır metni bağımsız. |
| 34 · 1 | Doğru | NVMe'de ilk sayfa kalanı ve sonraki sayfalar ayrı hesaplanıyor. 64 KiB parçada en çok 16 ek adres. Altı NVMe testi geçti. |
| 34 · 2 | Doğru | AHCI'de 64 KiB parça için 128 + 16 = 144 bayt tablo 4096 baytlık alana sığıyor. Altı AHCI testi geçti. |
| 34 · 3 | Doğru | Parçalı okuma kalan kapasiteyle sınırlı. Önden getirme bölüm sonunda kırpılıyor. 174'te VirtIO ve önden okuma denendi. |
| 34 · 4 | Doğru | FAT imleci ve önden alınmış veri sürümle geçersizleşiyor. 174'te FAT, FD ve önden okuma modelleri geçti. |
| 34 · 5 | Doğru, kaynak sıralaması | Kirli plan LRU sırasını izliyor. Veri, FAT, dizin ve FSInfo aşamaları arasında boşaltma var. Yeni güç kesintisi deneyi yapılmadı. |
| 34 · 6 | Doğru | 174'te önbellek ve LRU deneyleri geçti. Yer değiştirmede eski kova bağları önce sökülüyor. |
| 34 · 7 | Doğru | ARM ipucu modüler geziyor. 174 çerçeve modeli 256 yoklama. FAT son kümeden 2'ye sarıyor. |
| 34 · 8 | Doğru | VirtIO-Blk durum alanı istekten önce, 16 KiB veri sonu 16 655. Kullanılabilir ve kullanılan halka engelleri yerinde. |
| 34 · 9 | Doğru, yayın sırası | 174 DMA modeli ve 1/2/4/8 CPU ile 12 ARM açılışı geçti. AP kaydı, yığın ve IRQ açma sırası E-3 ile birlikte sınandı. |
| 34 · 10 | Doğru | 174'te HPET örtüşme modeli 48 020 µs, 2 000 000 çevrim/ms. Uygun olmayan sayaçta yedek kalibrasyon korunuyor. |
| 34 · 11 | Doğru, pozitif sayıda | `hiz174_sifir_qemu` kirli sayfa deneyi 1 840 128 yazım doğruladı. Negatif giriş ayrı incelendi. |

## Tekrar ve sınırlar

`calistir_hiz174` modelinde üç yoklama 56'şar adım, yedi AP 11 400 µs ve ARM başlatma 313 adım. `calistir_hiz176` için yukarıdaki ağ sayaçlarına ek olarak terminal 1 MiB + EOF için 257 okuma, 128 bayt için bir yazma yaptı. Ölçümlerin özgün eşikleri korundu. Yeni derleyici kusuru saptanmadı. Değişen asm bildirimi sürücü kaynağında düzeltildi.
