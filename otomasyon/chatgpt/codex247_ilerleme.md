# Dalga 247 · yerel çalışma

Taban 3bddef794 (h0/k119-onar 3043b446a üzerinde görev kaydı).
Üretilmiş programlar sinirli.sh altında, make -j1. Disk kapısındaki
işçi sınırı düzeltmesini aşağıda kaydettim. Paralel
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
- [x] Son denetim · 18.04–18.11. calistir_kem_os_arm 43 sn geçti.
  QEMU RAM seçimi nedeniyle isteğe bağlı 1 GiB üstü bellek adımı atlandı.
  İlk calistir_bm_x86_disk koşusunda güç kesme alt testi -j1 altında
  üç QEMU başlattı. Yalnız bu koşuyu ve ona ait süreçleri durdurdum
  (make exit 2). Tekrarında KEMGU_208_IS=1 hem kâhinde hem tek QEMU'da
  doğrulandı. Günlük sarmalayıcısını çalışırken güncelleyince ilk kabuk
  tahliye kaydı silindi (sarmalayıcı exit 127). Bu iki sonuç sayılmadı.
- [x] Virtio'da yazma ve FLUSH öncesi boşluk, okuma sonrası dizi boyu
  denetlendi. Kurulum, platform DMA tabanını bağlayan şablonda.
  Önceki .kem parçasını kök kaynak grafiği göremedi. CAT şablonunu
  alt make hedefi açıkça okur. Adresi halka.py yerleştirir. Seçici
  ve kapı kayıt satırlarını güncelledim. Ayraca yeni niteleyici
  eklemeden mevcut saat işlevini geçici ölçüm biriminde adlandırdım.
  Son halka kıyası 4.587 → 3.229 ve 12 → 6, iki FLUSH. Kopya geri
  gelirse veya yazma %3 düşmezse denetim kırmızıya döner.
- [x] calistir_chatgpt_kopru kart + 323 test 50 sn. calistir_kapi_kayit,
  calistir_kapi178, calistir_kapi_kapsam ve calistir_tarif_tasinabilir
  birlikte 6 sn. Kayıt denetimi 1.052 kapı, 94 gerekçeli istisna.
  İlk salt okunur türev denetiminde envanter ve yüzey haritası bayat.
- [x] 18.09–18.16. calistir_bm_x86_disk tek işçiyle 383 sn geçti.
  GPT, MBR, iki BOT, kesintiden dönüş, 21 güç kesme (208 sn), üç
  aygıtta 64 MiB yazma ve yeniden okuma, SHA-256 ve fsck doğrulandı.
  mdir kurulu olmadığı için LFN denetiminde fsck.fat kullanıldı.
- [x] 18.16. Aynı sayaçla taban ve son sürümde beşer açılış. 80 aktarım
  ve 20 FAT32 satırı. Okuma 107.119 → 102.648, liste 47.196 → 44.199
  komut ortancası. Eşit turlarda dört ayrı karşılaştırma da %3'ü geçti.
- [x] 18.16–18.18. Son virtio uzun izi 20 açılış, 47 sn. 100.000
  istek ve 9.040 FLUSH doğrulandı. calistir_aygit247 14,31 sn (60 sn
  sınır, 103 bozma), calistir_aygit238 9,13 sn (168 bozma), calistir_qtest
  6/6. calistir_belge_baglari 2 sn. Bölüm 6 seçici önizlemesi 225 hedefti.
- [x] 18.18–18.20. Tekrar calistir_bm_x86_kabuk_tahliye 128 sn geçti.
  150 tur, dört tahliye, kabuk 2.197.696 → 2.197.696 bayt, süreç +0.
- [x] 18.20. bozuk_surucu.py ilk koşuda UART'tan yalnız HATA önekini
  aldığı için beklenen nedeni doğrulayamadı. Seri satırı tamamlanana
  dek bekleyince üç tek parça, iki LFN ve 12 virtio bozması derlenip
  beklenen hatayı verdi (17/17, 25 sn). Bu ayrı deney kısa kapıda yok.
- [x] 18.21. Harita satırlarının işaret ettiği dosyalar commit'lendikten
  sonra denetledim. Son seçici önizlemesi 226 hedef. Paralel koşum
  eki uyarınca test_secili geniş seçimini ve tam, geniş, dayanıklılık
  takımlarını çalıştırmadım. Teslim takımı entegrasyonda.
- [x] Kapanış. python3 -B tools/sabotaj/denetle.py --yaz ve
  make -j1 uretilenler_yenile ile yalnız envanter ve kapı yüzey haritası
  birer kez yenilendi. İkisi son ayrı commit'te. calistir_sabotaj158,
  calistir_kapi_kayit, calistir_kapi178, calistir_kapi_kapsam,
  calistir_uretilenler, calistir_belge_baglari, calistir_tarif_tasinabilir
  ve lint 15 sn, exit 0. Üretilen 65 dosya güncel. Sabotaj envanterinde
  1.119 kayıt, 390 statik olarak çözülemeyen aday, 0 hata. Dalga 247'nin
  16 yeni adayı dolaylı çağrı. Geniş koşum ölçümü olmadığı için yerleşim
  ve yaş doğrulanamadı uyarısı var. Eksik adlı kapı yok.
- [x] 17.41–18.21, yaklaşık 40 dk. Altı bölüm ve iki ek tur tamamlandı.
  C247 derleyici kusuru yok. Taban farkı 28 izinli dosya. git diff
  --check temiz. Görev dosyası ve dal adı korundu. Yalnız yerel commit.
