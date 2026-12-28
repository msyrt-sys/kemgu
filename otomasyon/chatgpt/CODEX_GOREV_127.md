# CODEX GÖREVİ 127 — Otuz günlük iş: KEMGU-OS masaüstünü ilk kez kullanan biri ne yaşar?

**1.0 ölçütü: H6 (masaüstü), H8 (kullanıcı kılavuzu)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex127_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**DOKUNMA:** `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
**DALGA TABANI:** `codex/dalga127` dalının ilk commit'i (`entegre/113`). Birleştirme ve rebase YOK, **push ve PR YOK**: yalnız yerel commit (Claude alacak). G6'ya, AMT'ye, PXE sunucusuna, 10.57.0.0/24'e BAĞLANMA; gerçek aygıta yazma.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ:** `make` en çok -j2, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. **QEMU yalnız `systemctl --user is-active kemgu-te113w` çıktısı `active` DEĞİLKEN**, aynı anda bir tane. O zamana kadar A, B'nin konak kısmı ve D ile ilerle.

## A. Envanter (QEMU'suz)
1. Altı uygulama (terminal, dosya yöneticisi, metin düzenleyici, resim görüntüleyici, ayarlar, sistem izleyici) ve pencere yöneticisi için: her komut, kısayol, fare eylemi, ileti; kaynağı (dosya:satır), sınayan kapı, kılavuzda geçtiği yer. Sınanmayan ve belgelenmeyen satırlar ayrı işaretli.
2. Otuz günlük iş yaz (tek cümle, beklenen son ekran ve dosya içeriği): dosya oluştur/yeniden adlandır/taşı/sil/geri dön, uzun Türkçe adla dosya, düzenleyicide yaz/bul/değiştir/geri al/farklı kaydet, kaydedilmemiş değişiklikle kapat, terminalden üretilen dosyayı düzenleyicide aç, resim aç/yakınlaştır, ayarı değiştir ve yeniden açınca koru, izleyicide yük gör, yedi pencereyi döşe, yalnız klavyeyle bütün masaüstü, yalnız fareyle bütün masaüstü. En az sekizi hata yolu olsun (dolu disk, olmayan dosya, bozuk resim, çok uzun satır, salt okunur kök).
## B. Koş ve onar
3. Uygulama çekirdeklerinin (metin tamponu, geri alma, seçim, yol birleştirme, ölçekleme) konakta koşan birim testleri; beklenen değer Python'dan.
4. Otuz işi QEMU'da x86_64 ve ARM64'te betikli girdiyle koş; her adım ekran karması, seri işaret VE dosya içeriğiyle denetlenir. Bulunan her kusuru onar (kendi alanında) ya da **C127-xxx** olarak yaz. Kullanıcı verisini kaybettiren kusur önce gelir.
5. İlk kullanıcı gözüyle sürtünme listesi: beklenenden fazla adım, sessiz başarısızlık, anlaşılmayan ileti, gizli kısayol. En önemli onunu onar.
## C. Uzun oturum
6. Otuz işin karışık sırasıyla (tohumlu, yinelenebilir) bir saatlik sanal oturum: çökme yok, bellek sınırlı (tur başına büyüme tablosu), çizim süresi medyanı sabit.
## D. Belge ve teslim
7. `belgeler/KEMGU_OS_Kullanici_Kilavuzu.md` ve yerleşik kılavuz: otuz işin her biri kısa adımlarla; kapı kılavuzdaki adımları koşar.
8. `calistir_gunluk_masa127` (QEMU'lu, 10 dakikadan kısa) ve konak kapısı (30 saniyeden kısa). Her onarıma sabotaj. `calistir_masa_eslik117 calistir_masa_kabul120 calistir_kilavuz calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil. `docs/drivers/codex127_ilerleme.md`, `docs/drivers/codex127_bulgular.md` (en üstte üç cümle).
