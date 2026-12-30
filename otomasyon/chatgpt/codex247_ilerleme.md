# Dalga 247 · yerel çalışma

Taban 3bddef794 (h0/k119-onar 3043b446a üzerinde görev kaydı).
Tüm koşumlar sinirli.sh altında, make -j1, aynı anda tek QEMU. Paralel
koşum ekine göre seçicinin tam veya ortak geniş kapsamlı önerilerini
çalıştırmadan yalnız kendi kapılarımı ve kapanış listesini çalıştırıyorum.
Seçim önizlemesi `python3 -B tools/kapi/kapi_secici.py --taban 3bddef794`.

- [x] 1 · 17.41–17.49. Taban calistir_aygit238 13,10 sn, 100.000 istek,
  24 pencere ve 168 bozma. Dört aygıtta beşer QEMU açılışı, 40 satır.
  Her satırda dört evre, toplam, yazmaç, zil ve süre bozmaları kırmızı
  (320). İlk denemede USB metin çapasının iki eşleşmesini daralttım.
  Virtio saat ayracını çağıranla aynı sınıfa aldım (E013). Yeni dizin
  henüz haritasız olduğu için seçici test_tumu önerdi, çalıştırılmadı.
- [x] 2 · 17.49–17.51. QEMU'da beşer açılış. NVMe kısa beklemede
  faz sonrası tek CFS, AHCI bir turda 8 → 7, dört turda 14 → 10
  yazmaç okuması. 0–7 tur ve hata yolları, 12 mevcut test geçti.
  Dört derlenen bozma ilk CFS'yi geri getirme, fazda CFS atlama,
  CI yerine IS, TFES atlama ile sırasıyla 4, 5, 15, 16 döndü. İlk
  denemede kopya sürücü dizini T046 verdi, doğrulamayı kopya öncesine
  aldım. aygit238 8,94 sn ve qtest 6/6 geçti. Seçici tam takım önerdi.
- [x] 3 · 17.51–17.54. Microvm açılışında QEMU aygıt izi 12 → 6
  bildirim, iki grupta da 12 okuma, bir yazma ve bir FLUSH gösterdi.
  4 KiB yazma 4.588 → 3.200 işlem komutu. Dört iz bozması reddedildi.
  Geçici QEMU biriminde NO_NOTIFY, boy, durum, kimlik, yayımlanan adet,
  16 bit sarım, toplam sınır, ikinci LBA ve kilitli FLUSH bozmalarının
  dokuzu da VIRTIO HATA verdi. Eksik adet vadeyi de tetikledi.
  Doğrudan küresel erişim E010 verdiği için durumu çağıran taşıyor.
  Kapsam dışındaki çalışma zamanı değişmedi. Seçici tam takım önerdi.
- [x] 4 · 17.54–17.56. Yedi FAT32 testi geçti. Boş önbellekten
  /belgeler/not.txt içeriği ve kökün üç girdisi QEMU'da doğrulandı.
  İlk ASCII imajında üst bayt bozması yavaş yola düştü. Kâhine U+0131
  ekledim. İki bayt bozması da BM_NVME HATA FAT verisi verdi. Unicode
  çözme maliyeti için yeni listenin sınırını yeniden ölçtüm. Beşer
  açılışta 24 tur okuma 105.655 → 101.550, 16 tur liste 47.928 → 45.309.
  Sektör adedi ve maliyet bozması kırmızı. Seçici tam takım önerdi.
- [x] 5 · 17.56–17.58. iz.py --taban 7 sn. 40.000 NVMe, 30.000 AHCI
  ve 30.000 USB isteğinde veri, sıra, son imaj ve 9.085 FLUSH eşit.
  Üç aygıtta beşer bozma reddedildi. Aynı adlı Python modüllerinin
  yükleme sırasını düzelttim. Ayrıca rastgele.py --uzun gerçek microvm
  üzerinde 10 × 10.000 isteği eski ve toplu kipte bağımsız çalıştırdı.
  20 açılış 48 sn, her iki kipte 9.040 FLUSH. Silinen ve yeri değişen
  FLUSH, kesik disk iki kipte de kırmızı. Seçici tam takım önerdi.
- [x] 6 · 17.58–17.59. calistir_aygit247 27,41 sn geçti. 60 sn
  tavan, sekiz QEMU, kayıtlı özetle 100.000 model isteği, iki kipte
  1.000 virtio isteği. NVMe ilk durum okumasını geri koydum, aynı make
  kapısı yoklama testinde exit=4 ile kırmızı. Kaynak geri alındı.
- [x] Ek tur 2 · 17.59–18.01. Seçici 226 hedef önerdi, ortak takım
  çalıştırılmadı. Bekleme dışındaki en pahalı üç satır USB O/Y ve AHCI O.
  Tek parçalı okuma için doğrulanmış DMA görüntüsünü devrettim. USB'de
  kullanılmayan CDB alanı yerine boş dizi kullandım. CBW bayt döngüsünün
  değişimi %3 altıydı ve geri alındı. 16 test, 100.000 karşılaştırma
  geçti. Sabit maliyet tavanlarını eski ölçümlerin 20/20'si aştı.
- [x] Ek tur 3 · 18.01–18.05. SCSI komutunu CBW içine doğrudan
  yazınca USB okuma 11.232 → 10.726, yazma 10.527 → 10.023 oldu.
  AHCI okuma için sıkıştırılmış FIS 7.611 → 7.595 (%0,21) geri alındı.
  Dört USB testi, üç açılış ve 100.000 istek geçti. İki CBW konumu
  bozması kırmızı. Tek parça sonuçlarını boşaltınca NVMe çok parçalı
  testinin göremediği hata dahil üç aygıtın QEMU ölçümü de kırmızı.
  Seçici 226 hedef önerdi.
