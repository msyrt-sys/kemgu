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
  2048+256 üs çevresi ve ilk koşuda 6138 ondalık eşik girdisi. ASan/UBSan alt kümesi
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

## Ek deneyler

- İlk ek ASan koşumunda iki işaretle 12276 ondalık girdi geçti. Kalıcı
  kâhin her normal üs aralığının ilk ve son yarımını, sıfırdan ilk alt
  normale ve son alt normalden ilk normale geçişi tarıyor. 4094 yarım,
  iki işaret ve üç komşuluk konumu ile 24564 girdi. Genişletilmiş
  `calistir_kesirli132 kesirli132-kanit` rc=0. Uzun koşum ve ASan
  alt kümesi B4 ile aynı desen ve metin sayılarını da yeniden geçti.
- Sabotaj sayacı her geçici kaynak için önce ve sonra eşleşme sayısını
  doğruluyor. Son turda eksi sıfır 1, sonlu taşma 1, yarım çift 1,
  kuyruk 1, üs işareti 1, alt çizgi 1, bilimsel eşik 1, geri okuma 1,
  seri hassasiyet 1. Dokuzu da derlendi ve ilk farkta rc=3 döndü.
- Rastgelelik dahil son PVH çekirdeği 433568 bayt, text 370327 bayt.
  Tabana göre +10520 ve +8416. Son nesne kodunda XMM kullanan satır yok.
- İki üretim IR dosyasında kem_kesirli içindeki 23 gövdenin dış çağrıları
  kdl_panik ve llvm.stacksave.p0 ile sınırlı. Kayan nokta aritmetiği
  ve i128 yok. Aynı clang reçetelerine `-fstack-usage` eklenerek üretilen
  nesneler özgün .o dosyalarıyla bayt bayt eşit. Aşağıdaki statik değerler
  tek çağrı çerçevesi içindir, kesme anındaki toplam yığın gereksinimi
  çağıranın ve iç içe çağrıların çerçevelerini de içerir.

  | İşlev | x86_64 bayt | ARM64 bayt |
  | --- | ---: | ---: |
  | ks_coz | 1096 | 1056 |
  | ks_bicim | 1128 | 1152 |
  | ks_ikili | 56 | 64 |
  | ks_bol | 72 | 0 |
  | kdl_yazdir_kesirli | 56 | 64 |

- Ek `hedef131-kanit` içindeki bozma deneyi geçti. C çağrılarının
  sonuç yuvası düzeltildikten sonra aynı davranış karşılaştırması
  yetki devrinde durdu (make rc=2). Üst izin 3 ve istek 5 ile ARM64
  ve BIOS gövdeleri ayrı sınandı. Konakta izin 1, çekirdekte iptal.
  [C132-004](codex132_bulgular.md) açık. Eşitlik koşulu korunuyor.

## E10 · Teslim

Kök ve sürücü tariflerini birlikte gerektiren kapılarda
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers` kullanıldı.
Yeni deneyler on dakika sınırını aşmadı. Seçici E sonunda da tam takım
istedi. Paralel koşum eki gereği üç toplu hedef çağrılmadı.

- `calistir_kesirli132_qemu` için önce `calistir_kem_os_arm` geçti.
  İkinci turda hazır ARM imajı `D84_ARM_HAZIR=1` ile kullanıldı.
  SSE, beş donanım kipi ve iki mimaride iki uygulama geçti. Üretim
  çekirdeklerinin hazırlanması dışında son uygulama ölçümü 32,03 saniye.
- `calistir_chatgpt_kopru` rc=0, kart ve 322 test, atlama yok.
- `uretilenler_yenile` ile 65 türevden ikisi güncellendi. Tabanın
  bayat yüzey haritası ve x86 sürücü bağımlılığına ait kapı tablosu.
  Dalga 131 matrisi saklandı, yeni matris ayrıca üretildi.
- `calistir_kapi_kayit calistir_kapi_kapsam calistir_hedef131 calistir_uretilenler calistir_belge_baglari lint`
  tek çağrıda rc=0. Kayıt 939 kapı, 94 gerekçeli istisna, kapsam 631/631
  çağrı kalıbı. Hedef denetimi 237 birim, 95810 işlev/simge/imza.
  Bilinen C131-002 istisnası sürdü. Türevler 65/65 güncel. Belge envanteri
  136 belge. lint100 yerel origin/main (`5619619e`) ile geçti, fetch yok.
- Eski ve yeni matris aynı 157 simge üzerinde satır satır karşılaştırıldı.
  Kapanan 19 hücrenin 17'si çekirdek, ikisi olağan ELF içindeki bölge
  yordamı. BIOS'taki bir ek yardımcı daha önce ölçülmediği için sayılmadı.
  Geçmiş Dalga 131 raporuna dokunulmadı.
- A seçimindeki iki hedefi yenilemeden sonra doğrudan çalıştırdım.
  `make -j1 calistir_belge_kapisi calistir_bm_x86_belge15` rc=0.
  JSON kaçışları 9/9, 52 kullanıcı ELF'i, 8 örnek kaynak, 178 komut,
  30 kılavuz konusu, pencere ve düzenleyici renkleri geçti.
- `git diff --check 9b461ee5` temiz. Üç üretilen harita dahil 29 yol
  görev kapsamı içinde. Dal codex/dalga132, yalnız yerel commitler.
