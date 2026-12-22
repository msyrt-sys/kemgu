# Dalga 78 • H5

## A — Yük ve ölçüm

Taban e687edbd, görev b6149f85. Kök Makefile her zaman tam takımı
seçtiğinden takım bağlantısı ayrı 2888a87e commit'inde. Seçici tabanı
bu commit. Tam takım teslim öncesine ayrıldı.

- Envanter ve eşikler [süre notunda](codex78_sure.md). AST taraması 3740
  kapı/kaynak çifti buldu (geçişli tüketiciler dahil). Kapı kayıt
  denetimi 297 kök, 34 gerekçeli dış kapı.
- 20 yerel meşgul süreçle ilk taramada KVM hızlanması 0,746.
  TCG sekiz CPU 9,008 sn, 16384/16384. KVM 12,088 sn'de
  13288/16384 ve sıfır kayıp ile süreye takıldı. Deneyin 400 sn
  sınırı x86 derlemelerini de kapsadığı için ilk tarama tamamlanmadı.
  Yük süreçleri kapandı. Hazır kemgu çıktılarıyla yeni 20 süreçli
  ölçüm 66,34 sn sürdü. Boru 10000 satır ve fsck geçti. Açılış
  host/konuk 705,4/581,1 ms, çekişme 7, OLCULEMEDI. Bekleme ve
  tekrar sıfır. Eski kararın bu değerlerde açacağı 1200 sn'lik
  pencere kaldırıldı. Bu üst sınır fiilî kazanç olarak sayılmadı.
- Gerçek TCG konukları, her mutasyonda grep 1. Bilet 100'ün
  yazımı atlanınca 4095/4096, BSP durunca 21,020 sn'de 2048/4096
  ve [0,2048] ile kırmızı. Ayrı geçici dizinlerde derlendi.
  Beşinci takımın reddini altıncıya kaydırma ve sessiz eşik
  reddini kapatma (grep 1'er) test_bes ve test_sessiz'de kırmızı.
  Beş yeni birim testi, 25 yük testi ve calistir_acilis_karar geçti.

- İlk seçicide temiz çalışma ağacında boru kâhininin Dalga 55
  karşılaştırması için build/kdl_runtime.o eksikti. Var olan hedef
  sürücü alt Makefile'ında boru önkoşulu oldu. Yeniden koşuda
  KEMGU_ELF_ONBELLEK=1 ile takımın içerik anahtarlı önbelleği kullanıldı.
- Seçici tekrarında 13 hedef. Köprü kartı ve 316 test yeşil.
  Sekiz CPU 16384/16384, TCG 8,609 ve KVM 19,302 saniye.
  36 asal ölçümü, hızlanma 2,816, CPU meşguliyeti 1,00 ile
  OLCULEMEDI. İlk koşunun açılış medyanları kemgu 801,4/630,9,
  codegen 779,4/606,4 ms. İki derleyicide tekrar 0/1.

## B — Kabul

- `make calistir_g6_kabul_prova` ilk iki imajla 124,04 ve 124,79 sn.
  Her birinde 10 GEÇTİ, 4 ÖLÇÜLMEDİ. 32'şer DAYANIM örneği,
  144 ve 169 TCP kapanışı, iki eğim de sıfır. QEMU iki blok
  aygıtında sıfır yazma işlemi, sıfır yazılmış bayt ve değişmeyen
  imaj özetleri gösterdi. Saat denetimi konuğun monoton ağ saatidir.
- RAM yazmayı atlama, bayt eşitliği yerine sadece boy kontrolü,
  hazır işaretini yok sayma ve bir iç disk yazısına izin verme
  mutasyonları (grep 1'er) yalnız kendi satırında kırmızı.
  Üç birim testi var. Kesinti, farklı açılışın reddi ve sanal
  saatle iki saatlik planın dönüşümü de sınandı.
- Kök kayıt 298, gerekçeli dış kapı 35. Üretilen 59 dosyadan
  yalnız sürücü tablosu ile kapı yüzeyi değişti. Seçici tabanı
  c2701633, 17 hedef. Uzun kipi fiziksel makinede çalıştırmadım.
- DHCP öncesinde seri okuma katmanına EOF ekleyerek ikinci deneme
  yaptım. İki canlı QEMU oturumunda da önceki RAM kanıtı aynen
  korundu. Sürdürme dahil 80,37 ve 83,26 sn, rc=0.
