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
- [x] B5 · 21.43 · Tek P130_01, kabuk ve beş stdlib girdisi × 41
  dönüşümlü çift × iki ayar. LTO oranları 0,7902–0,9274, kabuk 0,8462.
  -O0 kabuk 0,8594. LTO kabuk tepe RSS 89724 → 107808 KiB. 400
  dosyalı dört sığ grafikte CPU maliyeti arttı. Ayrıntı P130_01.md.
  Bölüm kapıları modulhiz130 (7,06 s), belge_baglari, belge_kapisi,
  kapi_kayit ve kapi_kapsam geçti. Seçici QEMU hedefini yine içeriyor.
  kapi_secici önkoşulunda KAPI_YUZEY_HARITASI bayat çıktı. Paralel
  koşum kuralı gereği haritanın yenilenmesi kapanışa bırakıldı.
