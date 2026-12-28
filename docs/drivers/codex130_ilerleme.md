# Dalga 130 · H0

Taban 9ef6234a, ARM64 Linux. Başlangıç 28 Aralık 2026 20.28 TSİ.
Deneyler kullanıcı systemd kapsamında MemoryMax=2G ile, MemAvailable
en az 10 GiB iken başlatıldı. Yığın 64 MiB. Tam takım ve QEMU çalıştırılmadı.

- [x] A1 · 20.37 · Altı grafikte 30 temiz denetim ve sayaçlı eşleri.
  Zincir ve elmasın dört sayacı karesel. Diğer dört ailede doğrusal.
  N=400 zincirde 80200 imza taşıma, yelpazede 400.
- [x] A2 · 20.38 · 369 gerçek girdi satırı. Yükleyici payı stdlib %80,9,
  günlük %28,5, sürücü %85,3. Dört konak kapısı geçti.
  Seçici 9ef6234a ile Markdown için QEMU kullanan bm_x86_belge15'i de
  seçtiğinden test_secili topluca çalıştırılmadı. Konak hedefleri
  belge_baglari, belge_kapisi, kapi_kayit ve kapi_secici ayrı çağrıldı.
- [x] B3 · 20.54 · Geçici kopyada arşiv, gövde ve yıldız açılımı.
  35 grafik ve 369 gerçek satırda ilk üç sayaç eşit. Üç dosyalı
  adaş örneğinde üç ayrıştırma. Karmaşık bağlam sınırları P130_01.md içinde.
- [x] B4 · 21.10 · 35 grafikte ve 369 gerçek girdide hazırlık sayacı
  eklendi. Önceki beş sayaçla satır satır eşleşti. 400 halkalı çağrılı
  zincir 799 aktarım ve 400 hazırlık. Karmaşık alıcılarda ayrı kopya
  gerektiği için sınırlama P130_01.md içinde. Arşiv ile imza değişikliği
  aynı deneyde. Teslim kararı B5 ölçümüne bağlı.
- [x] B5 · 21.43 · İlk hız kazanan kopya, kabuk ve beş stdlib girdisi × 41
  dönüşümlü çift × iki ayar. LTO oranları 0,7902–0,9274, kabuk 0,8462.
  -O0 kabuk 0,8594. LTO kabuk tepe RSS 89724 → 107808 KiB. 400
  dosyalı dört sığ grafikte CPU maliyeti arttı. Bu ara kopya C130-001
  nedeniyle teslimden çıkarıldı.
  Bölüm kapıları modulhiz130 (7,06 s), belge_baglari, belge_kapisi,
  kapi_kayit ve kapi_kapsam geçti. Seçici QEMU hedefini yine içeriyor.
  kapi_secici önkoşulunda KAPI_YUZEY_HARITASI bayat çıktı. Paralel
  koşum kuralı gereği haritanın yenilenmesi kapanışa bırakıldı.
- [x] B5 ek denetim · 22.05 · C130-001 için B126_02'deki açık
  iş yığınları uyarlandı. İlk uyarlamada LTO kabuk 1,0024 ve TLS
  1,0102 olduğundan teslim edilmedi. Bu ara kopyada iki ayarda da
  altı girdinin her birinde 41 çiftin ortanca oranı 1'in altında.
  LTO kabuk 0,8497 ve tepe RSS 89724 → 105996 KiB. -O0 kabuk 0,7790.
  400 dosyada yelpaze, yıldız ve ortak küçük yaprak yavaşladı.
  Yedi grafiğin hepsinde RSS arttı. 8 MiB ile yedi grafik × iki kip
  hem -O0 hem LTO geçti. Sonuçlar Dalga 126 ile aynı belge dizininde.
- [x] C6 · 22.06 · Tek yama hem tekil hem birleşik kopyadır. 4854 ×
  3 kip, -O0 ile sıfır fark. 366 arayüz, 16 özel örnek, 16 benzer ad,
  tek yaprak gövde ve imza değişimi ile geri dönüş geçti. -O0 ve LTO
  ikinci IR ilkine eşit. ASan 1942 işlev, 368 modül × 3 kip, kabuk,
  normal ve sıfır eşikli grafikler temiz. Geçici kopyaya yeniden
  uygulanan yama ile denenen kaynak aynı.
- [x] C7 · 22.06 · 8 grafik × 2 boy, adaş ve T020. 8/8 bozma doğru
  örnekte kırmızı. Süre 64 MiB'de 5,22 s, 8 MiB'de make ile 8,59 s.
  35 grafik ve 369 girdi sayımları o kopyayla birebir aynı. Kayıt,
  kapsam, belge_baglari ve belge_kapisi geçti. Seçiciye göre toplu
  test_secili yine QEMU içeriyor. Kapanışta konak kapıları çağrılacak.
- [x] B3–C7 ek doğrulama · 22.15 · LLVM kaynak paylaşımı ve tanı
  satırında arşiv kullanımı tek P130_01 içinde. Son kopyada zincir
  N=16 için LLVM okuma 33 → 17, sözcükleme 35 → 18. 9/9 bozma kırmızı.
  8 grafik × 2 boy × 2 kip 4,95 s. Altı girdi × 41 çift, LTO kabuk
  0,8386, -O0 kabuk 0,7600. 4854 × 3 kip -O0 eşit. ASan 1945 işlev,
  kabuk ve iki tahliye ayarı temiz. 8 MiB yığın iki bağlantıda 14/14.
  LLVM kabuk tek ölçüm RSS 119628 → 206588 KiB, IR aynı. Önceki C6 ve
  C7 süreleri ile ASan işlev sayısı LLVM paylaşımından önceki kopyaya ait.
- [x] C8 · 22.19 · Son kopyada LTO karşılaştırması da bitti.
  4854 kaynak × 3 kip × 2 ikili, 29124 karşılaştırmada sıfır fark.
  Kapanışta aşağıdaki komut 0 döndürdü. Var olan konak dosyası
  şablonla eşleştiğinden yeniden yazılması engellendi.

```bash
make -j2 -o selfhost/konak.kem -f Makefile -f tests/drivers/Makefile.drivers \
  calistir_modulhiz130 calistir_kapi_kayit calistir_kapi_kapsam \
  calistir_belge_baglari calistir_belge_kapisi calistir_uretilenler \
  calistir_kapi_secici calistir_chatgpt_kopru lint
```

  Modül kapısı 8,32 s sürdü. Kayıtta 934 farklı kapı ve 94 gerekçeli
  istisna var. Köprüde dil kartı ve 322 test geçti. Lint uyarısız.
  Kapanışta bir kez yenilenen 65 dosyadan yalnız kapı yüzey haritası
  değişti. Denetimde 65 dosya güncel. Harita ayrı teslim ediliyor.
  Seçici QEMU gerektiren belge hedefini de içerdiğinden toplu
  `test_secili` yerine konak kapıları çalıştırıldı. Paralel koşum
  kuralı gereği tam takım entegrasyona bırakıldı.
