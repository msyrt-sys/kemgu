# CODEX GÖREVİ 99 — Çekirdek ve sürücü kodunu baştan sona okuma

**1.0 ölçütü: H5, H6 ve H3** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex99_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 60 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/main`. Teslimden önce `git merge origin/main`; rebase YOK.

**MAKİNE ÇOK YÜKLÜ.** Bu dalga okuma ve küçük konak sınamaları üzerine kuruludur: `make` en çok -j2, aynı anda en çok 1 QEMU, QEMU yalnız onarımın kapısını koşmak için.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `tools/`,
`belgeler/dil/`, `belgeler/kitap/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`; dalga 93'ün alanı (`yardim` metninin süzülmesi, masaüstü kaydırması). Derleyici kusuru: **C99-xxx** kaydı.

**KAPSAM:** `drivers/**`, `runtime/mimari/**`, `runtime/kem_*.kem` (yukarıdaki ikisi dışında), `boot/**`, `test/ornekler/**`, `test/kullanici/**`, `tests/drivers/**`, `tests/qemu/**`, `docs/drivers/codex99_*`,
`test/kapi_haritasi.d/99-*.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Envanter
1. `drivers/`, `runtime/` ve kabuk kaynaklarının dosya/işlev/satır envanteri; her dosyanın son ne zaman hangi dalgada incelendiği (`docs/drivers/*_bulgular.md`). Okuma sırası: dışarıdan veri çözen kod (dosya sistemi, ağ, USB
   tanımlayıcıları, ACPI, görüntü/ses biçimleri), sonra bellek ve DMA, sonra çizim ve arayüz. Her dosya için "okundu" satırı.
## B. Okuma: her dosyada şu sorular
2. Uzunluk ve sıra: dış veriden gelen her sayı kullanılmadan önce sınanıyor mu; toplama/çarpma sarabilir mi; `tam32`e daraltma büyük değeri küçültüyor mu; ilk/son öğe, sıfır uzunluk, tam blok sınırı.
3. Hata yolu: her erken dönüşte alınan sayfa, tampon, kuyruk yuvası, açık dosya ve kilit geri veriliyor mu; hata üst katmana kod olarak ulaşıyor mu, yoksa başarı gibi mi görünüyor; yarım yazılmış üst veri kalıyor mu.
4. Donanım sırası: tanımlayıcı doldurma → bariyer → zil; kesme temizleme sırası; zaman aşımı sınırı var mı; aygıt yanıt vermezse sonsuz bekleme var mı; DMA tamponu adresi 32 bit sınırı; önbellek temizliği (ARM).
5. Eşzamanlılık: kesme işleyicisi ile ana yolun paylaştığı sayaç ve halkalar; uyandırma kaybı; aynı kaynağı iki sürecin aynı anda açması.
6. Türkçe metin: bayt/harf karışıklığı, çok baytlı harfin ortadan kesilmesi, ekranda sütun hesabı.
## C. Kanıt ve onarım
7. Her bulgu için önce en küçük konak sınaması (işlevi doğrudan çağıran `.kem` programı; QEMU'suz) ile yanlış davranışı göster, sonra onar, sonra aynı sınamayı kalıcı kapıya ekle. Gösterilemeyen şüphe onarılmaz; bulgular dosyasına
   "gösterilemedi" diye gerekçesiyle yazılır. Bulgu başına bir commit.
8. Aynı kalıp başka yerde de varsa hepsini birlikte onar ve kalıbı `git grep` komutuyla kaydet.
## D. Teslim
9. Kalıcı konak kapısı (`tests/drivers/mk/99-*.mk`, 2 dakikanın altında, `test_tumu`ya bağlı); her onarımın sabotajı (onarımı geri al → kırmızı) tek betikte.
10. Dokunulan sürücülerin var olan QEMU kapıları tek tek (sırayla) koşulur. `docs/drivers/codex99_ilerleme.md`, `docs/drivers/codex99_bulgular.md` (dosya başına okundu/bulgu tablosu, önem sırası); draft PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. `test/kullanici/**` programları için aynı okuma. 2. `tests/qemu/*.py` kâhinlerinde süre yarışı ve sessiz geçiş okuması (yalnız bulgu listesi).
