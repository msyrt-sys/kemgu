# CODEX GÖREVİ 45 — Masaüstü hedefi 8. adım: günlük kullanım — Türkçe klavye, yazı kalitesi, üretkenlik uygulamaları

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Windows/WSL2 koşucusu zamanlamaya duyarlı kapılarda aralıklı kırmızı verdiği için (C41-003) onaylayıcı tam takım YALNIZ Spark'ta: `make test_tumu_olcum`, D7c2 (D-926: yapı alanları varsayılan gizli).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef, bir x86_64
UEFI mini PC'de günlük kullanılabilir Türkçe masaüstü. Dalga 42-44 masaüstünü, uygulamaları ve mini PC aygıtlarını getirdi.
Bu dalga **günlük kullanım kalitesine** odaklanır: Türkçe klavye düzenleri, daha okunaklı yazı, uzun oturumda kararlı
bellek, sanal masaüstleri ve sık kullanılan küçük uygulamalar (takvim, saat/alarm, müzik çalar, ekran görüntüsü, pano
geçmişi). Mevcut parçalar: `drivers/uygulama/*`, `drivers/ses` (AC97 + Intel HDA, WAV), `drivers/usb` (HID klavye),
PS/2 klavye, PSF yazı tipleri, masaüstü ve pencere yöneticisi, ayarlar (`/ev` altında kalıcı).

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır (Dalga 39 deseni). Klavye için QMP `send-key`/`input-send-event` ile tuş dizileri gönderilip ekrana ya
da dosyaya düşen metin denetlenir. Ses için QEMU `-audiodev wav,path=build/...` ile yakalanan PCM, Python'da üretilen
beklenen örneklerle karşılaştırılır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex45_bulgular.md`'ye **C45-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA** (çekirdek yığın kökenli bir kusur bulursan C45-xxx olarak
kaydet). **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex45_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-44 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex45_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum` (yalnız Spark; koşucu kullanma);
  sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga45_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga45`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Klavye ve giriş
1. Türkçe Q ve Türkçe F düzenleri (PS/2 ve USB HID için ortak tablo), AltGr katmanı (`@ € ~ | { } [ ] \\`), ölü tuşlar
   (`^`, `¨`, `´` + sesli harf), Caps Lock'ta `i→İ`, `ı→I` doğru davranışı. Ayarlar'dan seçim, kalıcı; görev çubuğunda
   etkin düzen göstergesi ve kısayolla geçiş.
2. Tuş tekrarı (gecikme + hız ayarı) ve Num Lock/Caps Lock göstergelerinin klavye LED'leriyle eşlenmesi (QEMU'da LED durumu
   kayıt/olay üzerinden doğrulanır).
3. Giriş yöntemi düzeyinde metin seçimi: çift tıklama kelime, üçlü tıklama satır seçer; Shift+ok/Ctrl+Shift+ok seçim
   genişletme — metin düzenleyici, terminal ve adres çubuğunda ortak davranış.

## B. Yazı ve çizim kalitesi
4. Kenar yumuşatmalı (gri tonlu) yazı: mevcut PSF'ye ek olarak 2× ölçekli ve kenarı yumuşatılmış ikinci bir yazı tipi
   yolu; ayarlardan seçim; Türkçe karakterlerin tamamı (ç ğ ı İ ö ş ü ve büyükleri) piksel kâhiniyle denetlenir.
5. Ölçekleme: %100 / %150 / %200 arayüz ölçeği (pencere başlığı, menü, görev çubuğu, simgeler); çözünürlük değişince düzen
   bozulmaz.
6. Uzun oturum belleği (C43-003 devamı): masaüstü sürecinin kalıcı bölgesindeki eğimi (dalga 43'te ~0,7 MB/saat) bul ve
   düzelt; 4 saatlik yükte eğim ≤ 50 KB/saat hedefi. Çekirdek tarafındaki eğim (~1,7 MB/saat) kem_heap kökenliyse yalnız
   ölçüp C45-xxx olarak kaydet.

## C. Pencere yönetimi
7. Sanal masaüstleri (4 adet): Ctrl+Alt+ok ile geçiş, pencereyi başka masaüstüne taşıma, görev çubuğunda gösterge, oturum
   geri yüklemede korunur.
8. Pencere yapıştırma: kenara sürükleyince yarım ekran, köşeye çeyrek; Super+ok kısayolları; çoklu çözünürlükte doğru.
9. Alt+Tab geçiş penceresi küçük önizlemelerle; Alt+F4 ve "tüm pencereleri küçült" (Super+D).

## D. Küçük uygulamalar
10. Takvim: ay görünümü, Türkçe ay/gün adları, RTC'den bugünü işaretleme, basit not ekleme (`/ev/takvim`).
11. Saat ve alarm: dijital/analog saat, kronometre, geri sayım; alarm HDA/AC97 üzerinden ses çalar (PCM kâhini).
12. Müzik çalar: klasördeki WAV dosyalarını listeleme, oynat/duraklat/sonraki, ses düzeyi; çalarken masaüstü akıcı kalır.
13. Ekran görüntüsü aracı: PrtSc tam ekran, Alt+PrtSc etkin pencere, seçili alan; PNG olarak `/ev/Resimler` altına yazar
    (dosya galeride açılır — kâhin: dosyadan çözülen pikseller screendump ile eşleşir).
14. Pano geçmişi (son 20 metin), Super+V ile seçim; uygulamalar arası kopyala/yapıştır regresyon testleri.

## E. Teslim
15. Kullanıcı kılavuzu: yeni klavye düzenleri, kısayol tablosu, uygulamalar; yardım penceresi aynı içerik.
16. ARM64 paritesi: klavye düzenleri ve kenar yumuşatmalı yazı ARM64 QEMU masaüstünde de doğrulanır.
17. Performans: dalga 43 kare süresi ölçümünü yeni yazı yolu ve ölçekleme açıkken tekrarla; gerileme varsa düzelt.
18. İki ardışık yeşil tam takım; `codex45_ilerleme.md`, `codex45_bulgular.md`; draft PR.

## Ek havuz
1. Hesap makinesinde bilimsel kip ve geçmiş.
2. Notlar uygulamasında basit Markdown görüntüleme (başlık, liste, kalın).
3. Masaüstü simgelerini sürükle-bırak ile düzenleme ve hizalama.
4. Karanlık/aydınlık temanın saate göre otomatik değişmesi.
