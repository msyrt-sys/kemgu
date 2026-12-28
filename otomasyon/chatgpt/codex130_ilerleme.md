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
