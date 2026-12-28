# Dalga 132 · H1, H5, H6

Taban `9b461ee5`. Son paralel koşum eki geçerli. Seçici tam takım önerirse
yalnız bölüm ve teslim kapıları çalıştırılır. Ayrı bir ek havuz belirtilmemiş.

- A1 · C uygulaması, dil başvurusu ve LLVM bildirimleri denetlendi.
  `make -j2 _kem_os_x86_derle build/kdl_runtime.o` geçti. Taban ELF 423048,
  llvm-size text 361911 bayt. Konak aarch64, mevcut tohumdan kurulu build/kemgu.
  `make -j1 test_secili TABAN=9b461ee5` ilk denemede rc=2, tabanda KAPI_YUZEY_HARITASI bayat. Yenileme son committe.
- B2 · Tam oran, 30 bit uzuv ve tek yuvarlama. Ortak modül iki çekirdeğin
  mevcut birleştirme birimlerinden alınıyor. Makefile değişmedi.
  Konuk derleyicisi dört adı C ile tanımladığı için Dalga 131 gibi bunlar
  çekirdeğin iki ABI dosyasında. Deney ELF'leri aynı girişleri ekliyor.
  `make -j2 _kem_os_x86_derle build/bm_a64_start.o` ve 10000+10000 kısa
  karşılaştırma geçti. Yeni ELF 430408, text 367783 bayt.
- B3 · `python3 -B tests/qemu/kesirli132.py` gerçek PVH çekirdeğinde
  iki görev, 9212 PIT tiki, XMM0/XMM15 ve metinde 0 fark. Üretim
  `llvm-objdump -d build/kem_os_x86.elf` içinde %xmm sayısı 0.
  Deneyde addsd ile iki ayrı desen üretiliyor. 16 yazmacın tümü ve
  tüm çizelgeleme sıraları için genel garanti değildir.
- B4 · `python3 -B test/kesirli132/eslik.py --uzun` ve `--asan` ayrı
  geçti. 2000000+2000000 desen, 500000 üretilmiş metin, iki işaretle
  2048+256 üs çevresi ve 6138 ondalık eşik girdisi. ASan/UBSan alt kümesi
  10000+10000 desen, 2500 metin ve aynı sınırlar. Fark yok.
  `python3 -B test/kesirli132/bozma.py` 9/9 rc=3, her değişim 1 kez.
- B5 · Uzun koşumda 100000 çağrı başına süreç CPU saatiyle yazma
  C/KEM 2974,5/953,4 ns, okuma 229,8/193,7 ns. Aynı konak ikilisinde
  llvm-nm -S toplamı C 1516 bayt (dinamik libc hariç), KEM 5904 bayt.
  Çekirdek farkı dosyada +7360 ve text +5872. Beş kat yavaşlama yok.
  B sonrası seçici `test_tumu` istedi, son ek uyarınca başlatılmadı.
- C6 · QEMU TCG gerçek çekirdeğinde aynı görüntüyle x86 donanımsız,
  yalnız RDRAND, yalnız RDSEED ve ARM cortex-a72, max geçti.
  Her olumlu kipte dokuz okuma aynı kalmadı. Bu bir entropi ölçümü değildir.
  İki olumsuz kipte birebir Türkçe panik. Seçici yine tam takım istedi.
- D7 · Konak ve Python json çıktısı 62 bayt. Taze disklerde ARM64 KVM
  ve x86_64 UEFI TCG kullanıcı ELF'leri rc=0. QEMU sonrasında bağımsız FAT
  okuması 62/62 eşit. ARM çekirdek kapısı ve UEFI derlemesi geçti.
  Normal giriş için _r yerine ortak _b kullanıldı. Böylece izin listesinde
  olmayan _r ELF'e taşınmadı. Kullanıcı ELF'i için ayrı tarif ve donanım
  FP etkin, üretim surec_elf.py değişmedi.
- D8 · Hesap makinesi öncelik, parantez, eksi sayılar ve dört işlem.
  Konak Python kâhini ve her iki ELF 200/200 satır, 2740/2740 bayt aynı.
  Üç bozuk JSON ve beş bozuk ifade konakta rc=4, çıktı yok. Ortak kapı
  üretim çekirdeği hazırlığından sonra 33,36 saniye (iki ELF çifti ve QEMU).
- D9 · `python3 -B tools/kapi/hedef131.py --matris` ile ölçülen
  157 simgede 277 hücreden 258'e inildi. JSON ve rastgelelik üç çekirdekte
  de Var. calistir_hedef131, yedi çekirdek girişini çağıran olmasa bile
  imzalarıyla arıyor. ELF'te _r tanımı ayrı denetleniyor. Seçici tam takımı
  önerdiği için D sonrasında yalnız kendi kapıları çalıştırıldı.
