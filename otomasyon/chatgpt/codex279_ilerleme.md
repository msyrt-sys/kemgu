# Dalga 279 ilerleme

31 Aralık 2026, TSİ. Başlangıç 02.38, h0/k121 e27680137, görev b35c7efb5.
Tek QEMU, make -j1, /home/msyrt/sinirli.sh. Seçimi her bölümde önce
python3 -B tools/kapi/kapi_secici.py --taban h0/k121 ile incele.
Yalnız dar seçimde make test_secili TABAN=h0/k121 çalıştır.
Paralel koşum eki gereği üç takım da çalıştırılmadı.

- 1 · 02.41 · calistir_kem_os_arm geçti. TCG iki ilk kare ve ilk olay
  geçti. 34 pencere, 33.674.044 ve 51.825.747 etkin komut. Değişmemiş
  calistir_acilis223 ARM64 çekirdek boyunda kırmızı (2261160 > 2250000).
  İlk seçimde yeni TSV eşlenmediğinden tam takım engellendi.
  TSV tesliminden sonra harita eklendi. test_secili TABAN=h0/k121
  tekrarında 5 hedef geçti (278 sn, 0 atlama).
- 2 · 02.46 · x86_64 TCG bekleme öncesi son blok örneklemesi, gerçek
  ilk kare ve iki bağlı aygıt geçti. 570 bd_sur_sinirli, 25 bd_baglanti_bekle
  geçişi. Kesme dönüşü çağrı sayılmaz. Zorunlu gecikmeler korundu.
  Seçili 5 hedef geçti (137 sn, 0 atlama).
- 3 · 02.49 · TCG ayrıntılı iki izde plan ve sürücü girişleri, ilk kare
  ve ilk olay geçti. NVMe ve AHCI USB penceresinde. Ağ ile ses ilk
  olay sonrasında QMP ile doğrulandı.
  Seçili 5 hedef geçti (135 sn, 0 atlama).
- 4 · 02.53 · ARM64 tablet ve klavyesiz, PC NVMe, SATA diski, e1000
  ve HDA olmadan iki kez açıldı. PC'de NVMe, HDA ve e1000 ayrı ayrı
  geri takıldı. Üçü de doğru denetimde rc=1 verdi. İlk bozma denemesi
  geçici dizinde say.c eksikliği yüzünden geçersizdi, tekrarda doğrulandı.
  Seçici tests/acilis279 eşlenmediğinden test_tumu döndürdü, çalıştırılmadı.
- 5 · 02.54 · ARM64 ağ kaydının tümünü her geri çağrıda kopyalama
  kalktı. Son profil 2195624 bayt. Ortak gizli komut yolunu da değiştiren
  deneme aynı dosya boyunu verdi, o değişiklik atıldı. Yerel Dalga 39
  HTTPS ve PSK oturumu QEMU'da geçti. 323 köprü testi ve kart geçti
  (73 sn). Seçici yeni kapı eşlenene dek tam takım istiyor, engellendi.
- Ek havuz · ARM64 ELF okuyucu, aynı nesildeki FAT imlecini bir sonraki
  64 KiB parçasına taşıyor. Soğuk sayfa için ikinci tamponu atlıyor.
  Gerçek QEMU'da ikinci parçada kesik zincir reddedildi. 2. ve 4. parça
  yer değiştirince bağımsız okuyucu ELF eşitliğini, QEMU ilk kareyi doğruladı.
- Ek havuz · 02.55 · İlk karelerin 4 ve 8 sözcüklü gövdeleri iki
  mimaride de ölçüldü. Piksel deneyi 2 × 260 durumu geçti ve iki eksik
  yazmayı yakaladı. calistir_kem_os_arm geçti (35 sn). Her tekrardaki
  iki atlama izi 1 GiB üstü RAM dalı ile örnek uygulamanın iç sayacı.
- 6 · 03.00 · calistir_acilis279 iki mimari ve tek QEMU ile 11 sn,
  0 atlama. Her biri sıfır ve tavan+1 ile bozulan 12 ölçü, toplam 24 ret.
  İki piksel bozması derlendi ve beklenen hata işaretiyle döndü. Taban
  ELF'lerinin simge tabloları tekrar üretildi, eski izler de reddedildi.
  Haritadan önce bölüm 6 seçimi tam takıma düştü ve çalıştırılmadı.
  İlgili dosyaların commit'inden sonra iki yinelenen desen düzeltildi,
  seçici 25 hedefe indi. Paralel koşum ekine göre kendi kapılarıyla devam edildi.
- 03.01 · calistir_acilis223 (35 sn), calistir_x86_masa100 (76 sn),
  calistir_x86_akicilik89 (150 sn), calistir_x86ilkel253 (12 sn) geçti.
  calistir_kapi_kayit, calistir_kapi_kapsam, calistir_kapi178,
  calistir_tarif_tasinabilir ve calistir_belge_baglari geçti. Atlama yok.
  calistir_sabotaj158 mevcut envanteri bayat buldu, yenileme kapanışta.
- 03.03 · Son imajlarda olağan ve sade düzen tekrarlandı. İlk çapraz
  tekrarda PC geçici dizininde EFI eksikti, bu seri hesaba katılmadı.
  Tam tekrarda her mimaride taban, son, son, taban sırasıyla dört açılış.
  Tüm tabanlar kapıda kırmızı, tüm son örnekler yeşil. Üretim dosyalarıyla
  calistir_arm_fd (24 sn), calistir_arm_fat_kabuk (3 sn) ve ortak okuyucu
  değişikliğinden sonra calistir_acilis223 (8 sn) tekrar geçti, atlama yok.
- 03.06 · Sadece sürümü bozunca toplam tavan önce aşıldı. İki bağımsız
  derlenebilir geri alma ile her iki yerel tavanı tek başına kırdım.
  FAT beş alanı taşınmadığında 1.447.653 > 650.000, ikinci tam tampon
  geri konduğunda sıfırlama 928.735 > 680.000. İkisi de ilk kareye ulaştı.
