# Dalga 238 · yerel ilerleme

Başlangıç 30.12.2026 14.30 TSİ. Görev 0df95e220, sürücü tabanı 10cf87887.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok. Yeni yollar
için seçicinin ilk önerisi test_tumu olduğundan otomatik yürütme yerine bölüm
kapılarını kullandım. Tek QEMU, make -j1 veya -j2, sinirli.sh. Ağdan kurulum yok.

- [x] 14.38 · 1. Ölçüm. Taban qtest 6/6 ve dogrula.sh 14/14. KEMGU ve yerel
  Linux 6.8.0-139-generic için 4 × 6 × 3 pencere, her açılışta yeni 4 MiB imaj.
  İlk sayaç denemesinde sıfırlama eksikliği 12 yerine 24 işaretle reddedildi.
  AHCI örneğinin NVMe sonuç yazısı yalnız ölçüm kopyasında ayrıldı.
  Microvm için mevcut kanal 0 kalibrasyonu kullanıldı.
- [x] 14.41 · 2. Hazırlama. 14 mevcut test ve yeni sınır testi yeşil.
  Üç TCG tekrarı. 4 KiB AHCI okuma 11.565 → 10.326, 64 KiB NVMe yazma
  84.577 → 79.023 bekleme dışı komut. DBC ofseti ve NLB bozmaları rc 2 ve 1.
  Eski modelin 8 KiB sınırı PRP bozmasını görmedi. 64 KiB sınamasında kısa
  tahsis panik verdi, son girdiyi yazmama rc 4 verdi.
- [x] 14.42 · 3. Tamamlanma. NVMe 1 MiB okuma 56 → 32 durum okuması.
  AHCI meşgulken kısa tur 3 → 2 okuma. İlk deneme kurtarma testinde rc 2
  verdi. Adım 40 yine PxIS alıyor, CI önce okunuyor. USB veri ve durum
  evreleri için beş boş tur kalktı. 4 KiB okumada sur238+bm_yurut
  2.148 → 1.713 komut. 14+1 test ve üçer QEMU tekrarı geçti. CFS adresi,
  1 ms ve meşgul CI bozmaları sırasıyla rc 19, 12, 29.
- [x] 14.43 · 4. USB. Normal ve Link TRB aynı 32 bayta kuruldu. Üç QEMU
  tekrarında 4 KiB okuma 23.497 → 18.061 komut. qtest 6/6, 14 mevcut test
  ve sınır testi yeşil. Link çevrimi, artık, kısa paket, boş geçiş ve
  halka hizası bozmaları rc 47, 41, 41, 52, 45. Doluyken flush reddedildi.
- [x] 14.46 · 5. esle.py 100.000/100.000, 5,83 sn. Eski ve yeni sürümde
  bütün DMA yazıları, okuma sonuçları, son imaj ve boşaltma sayısı aynı.
  Python ayrıca komutları çözdü. İlk ölçümde USB flush sonrasında önceki
  okuma sonucunu yeniden saydım. 39. işlemdeki uyuşmazlığı açıp yalnız
  okumada dönen veriyi kaydettim. Her dilime ayrı tohum verdim.
- [x] 14.46 · 6. calistir_aygit238 ilk koşusu 9,17 sn. Alt make ile
  calistir_usb_yuk önkoşulu. 100 bin istek, 24 TCG penceresi, 132 bozma.
  Harita en son denetlenecek.
- [x] 14.47 · Ek tur 2. İlk üç yüksek maliyetli okumada kapasiteyi başta
  ayırdım. Üç tekrarda 1 MiB NVMe 1.347.892, AHCI 1.321.308, USB
  1.456.478 komuta indi. 14+1 test yeşil. Ek Dalga 174 yoklama sınaması
  AHCI adımı değiştiğinden rc 6 verdi, düzeltme ayrı kayıtta.
- [x] 14.48 · Dalga 174. CI dolu adım 42, 1 ms dahil tüm sürelerde yine
  Bekle üretiyor. Yoklama testi 56/56/56, kurtarma ve sınır yeşil.
  CI boşken TFD'yi atlama bozması rc 30. calistir_hiz174 ayrıca kapsam dışı
  fd fikstüründeki iki eksik tanımda durdu (C238-001).
- [x] 14.49 · Ek tur 3. Tek parçalık yazma girdisini kopyalamadan ilettim.
  64 KiB NVMe 76.595 → 58.041, AHCI 74.754 → 55.512, USB 82.979 →
  67.024 komut. 14+1 test, dokuz QEMU ve esle.py (5,64 sn) yeşil.
- [x] 14.49–14.52 · calistir_kem_os_arm 30 sn (beş açılışta üst bellek
  için RAM ≤1 GiB iletileri), calistir_yazma229 21 sn, calistir_yazma209
  6 sn ve calistir_acilis223 83 sn geçti. Hazır ARM kapısını aynı sırada
  D84_ARM_HAZIR=1 ile kullandım. Açılışta yedi tavan bozması reddedildi.
- [x] 14.52–14.55 · calistir_aygit238 11,03 sn, calistir_usb_yuk 77 sn
  geçti. C238-001 yama önerisi hem dogrula.sh hem özgün fd() ile yeşil.
  İlk ölçümde üç boyutun hedef LBA'sı aynıydı. Son imajda üçünü de ayrı
  sınamak için yazmaları ayırdım. Taban artık --taban ile geçici dizinde
  kuruluyor. Sınırları ilk 72 taban penceresine uygulayınca 18 gereksiz
  kopya ve 9 komut aşımı yakalandı. Son 72 örneğin tamamı geçti.
  Veri yazma ve okuma sonucunu ayrı bozan altı ek sınama da kırmızı.
  Eski/yeni izlerini 100.000 istekte yeniden karşılaştırdım.
- [x] 14.54–14.57 · calistir_x86_surucu_depolama 97 sn (ayrı yazma
  aralıklarıyla aygıt kapısı, USB, disk doluluğu, fsck), calistir_qtest
  6/6 ve calistir_chatgpt_kopru kart + 323 test 64 sn geçti.
  İlk kayıt, kapsam, belge, taşınabilirlik ve kapi178 koşuları geçti.
  Kök kaynak grafiği alt make içindeki sinir_test.kem dosyasını görmedi.
  Sınır örneğini diğer ölçüm girdileri gibi şablona taşıdım. Konak artık
  üç kod ile üç artık uzunluğunun dokuz bileşimini üretiyor ve dogrula.sh
  ile çalıştırıyor. Sabotaj158 envanter yenilemesi kapanışta.
- [x] 14.56–14.59 · Yazma aralıklarını ayırdıktan sonra KEMGU taban ve
  son sürümlerinde 20'şer, Linux'ta 12 geçerli açılış. Linux virtio ikinci
  açılışında ayraçtan önce 90 sn zaman aşımı verdi. Bu seriyi dışarıda
  bırakıp üç virtio açılışını yeniden yaptım. Sonuç 312 pencere ve
  24 ortanca satırı. NVMe 4 KiB okuma ortancası yükseldi, eşit tur
  karşılaştırması bulgularda. calistir_aygit238 son hali 11,68 sn,
  100.000 istek, 24 pencere ve 168 reddedilen bozma. Kayıt 1.194 canlı
  satır, kapsam 631 çağrı, taşınabilirlik 206 dosya ve kapi178 geçti.
  Kök veya belgeler/ altında belge eklenmediği için belge envanteri
  yalnız şema başlığı içeriyor.
- [x] 15.00–15.01 · Kapanış. Yüzey haritasını ve sabotaj envanterini
  yalnız kendi araçlarıyla bir kez yeniledim. calistir_uretilenler
  65/65, calistir_sabotaj158 23 test ve 1.086 kayıtta 0 hata,
  calistir_belge_baglari 160 belge, calistir_kapi_kayit 1.043 kapı
  ve lint geçti. Sabotaj aracında 359 çözülemeyen kayıt bulunuyor.
  Bu dalgadaki 10 yeni aday ölçüm şablonlarındaki dolaylı değiştirmeler.
  Geniş koşum yaş kaydı yok uyarısı var. Paralel koşum eki uyarınca
  geniş, tam ve dayanıklılık takımlarını çalıştırmadım. 0df95e220
  üzerinden son seçici sorgusu 215 hedef önerdi. Yalnız görev ve ek
  kapılarını koştum. Kapanış listesinin tamamı yeşil. Liste dışında
  calistir_hiz174 için C238-001 açık. Ham 312 satırdan yeniden hesaplanan
  24 satır ve 48 Linux oranı aynı. git diff --check ve izin listesi
  31/31 geçti. Son yerel kayıt yalnız iki üretilen dosyayı içeriyor.
