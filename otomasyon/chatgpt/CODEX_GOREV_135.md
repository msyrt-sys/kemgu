# CODEX GÖREVİ 135 — Masaüstü ilk bakışta kullanılabilir görünsün ve hızlı çizsin

**1.0 ölçütü: H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex135_bulgular.md`de "1.0 sonrası" başlığına yazılır.

**Neden:** Bugünkü ekran görüntülerinde (1280×800) uygulama pencereleri yaklaşık 270×150 piksel açılıyor: ekranın %4'ü. Dosyalar'da alt satır "F7 Çö" diye kesiliyor, Terminal'de "calisti/r" satır ortasından bölünüyor, masaüstü simge adları kırpılıyor ("Merhab", "Termin"), görev çubuğundaki göstergeler üst üste biniyor. İlk kez gören biri sistemi kullanamaz. Ayrıca çizim, saatler süren oturumda pahalılaşıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga135` dalının ilk commit'i. Birleştirme ve rebase YOK, **push ve PR YOK**. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `docs/drivers/codex135*`, `test/kullanici/**`, `drivers/ekran/**`, `tests/drivers/masa135/**`, `tests/qemu/*135*`, eski masaüstü kapılarının koordinat ve piksel beklentileri, `tools/kapi/*135*`, `tests/drivers/mk/135-masa.mk`, `test/kapi_haritasi.d/135-masa.tsv`, `otomasyon/chatgpt/**`, `belgeler/KEMGU_OS_Kullanici_Kilavuzu.md`, üretilen haritalar.

## A. Önce görüntü
1. `tests/qemu/ekran135.py`: altı uygulamayı ve boş masaüstünü 1024×768, 1280×800, 1366×768 ve 1920×1080'de, gerçekçi içerikle (12 dosyalık dizin, 40 satırlık Türkçe belge, 30 satırlık terminal çıktısı, bir fotoğraf, açık menü, bir hata iletisi) açıp PNG'ye yazar: `docs/drivers/codex135_ekran/once_*.png`. İş bitince aynıları `sonra_*.png`.
2. Her ekran için denetim listesi çıkar: kesilen yazı, üst üste binen öğe, 8 pikselden az iç boşluk, 4,5'ten düşük kontrast. Hepsi görüntüden ya da çizim listesinden ölçülsün, gözle değil.
## B. Yerleşim
3. İlk açılış boyu ekranla orantılı: uygulama penceresi genişliğin en az %55'i, yüksekliğin en az %60'ı; terminal en az 80×24 karakter. İkinci pencere birincinin başlığını örtmeyecek kadar kaysın. Son boy ve konum uygulama başına hatırlansın.
4. Yazı boyu ekran çözünürlüğüne göre varsayılan seçilsin (1920×1080'de en az 2 kat). Hiçbir uygulamada satır sonu kelime ortasından bölünmesin; sığmayan ad "…" ile bitsin ve tam adı bir yerde görünsün.
5. Alt satırdaki kısayollar sığmıyorsa en önemlileri kalsın ve sonda "F1 Yardım" olsun. Görev çubuğunda hiçbir gösterge ötekine binmesin.
6. Altı uygulamada aynı iskelet: başlık, araç satırı, içerik, durum satırı; aynı iç boşluk, aynı seçim rengi, aynı hata satırı. Ortak kod tek yerde.
## C. Çizim
7. Olay başına çizilen piksel ve harf sayısını say (süre değil). Tuş, imleç gezdirme, pencere sürükleme, kaydırma, menü, saat ve bildirim için en pahalı beş yolu bul; en az beş iyileştirme yap (yalnız değişen satır, örtülü pencereyi çizmeme, kopyayla kaydırma, harf önbelleği). Her birinde iki sürümün ekranı bayt bayt aynı olmalı. Kazancı ölçülemeyeni geri al.
8. Aynı oturumda 100 tur (aç, yaz, kaydet, kapat) koş: 100. turda çizilen iş 1. turdakinden en çok %5 fazla olmalı; değilse büyüyen kaydı bul ve onar.
## D. Teslim
9. `codex135_ilerleme.md`, `codex135_bulgular.md` (en üstte üç cümle: ne değişti, ne kazanıldı, ne kaldı). Kabul kapısı `calistir_masa135` (2. maddedeki denetim, dört çözünürlük) ve en az on sabotaj. `calistir_masa_eslik117 calistir_masa_kabul120` ve 127'nin günlük kapısı, `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil (`git fetch` yapma). Kılavuzun ekranla uyuşmayan yerlerini güncelle.
