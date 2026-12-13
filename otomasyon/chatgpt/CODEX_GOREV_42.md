# CODEX GÖREVİ 42 — Masaüstü hedefi 5. adım: masaüstü ortamı

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Windows/WSL2 koşucusu zamanlamaya duyarlı kapılarda aralıklı kırmızı verdiği için (C41-003) onaylayıcı tam takım YALNIZ Spark'ta: `make test_tumu_olcum`, D7c2 (D-926: yapı alanları varsayılan gizli).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef, seri konsollu
bir x86_64 UEFI mini PC'de günlük kullanılabilir masaüstü. Bugün 1280x800 GOP çerçeve tamponu, PSF Türkçe yazı tipi, fare
imleci, temel pencere yöneticisi (`drivers/ekran/pencere.kem`: aç, öne getir, kapat, sürükle, köşeden boyutlandır), tam ekran
kabuk, `duzenle`, `dosyalar`, metin/HTML görüntüleyici, PNG/JPEG çözücü var; Dalga 41 diske kurulum, kalıcı ayarlar ve durum
çubuğu getirdi. Eksik olan, bunları bir araya getiren **masaüstü ortamı**: kullanıcı açılışta tam ekran kabuk yerine
görev çubuğu, menü ve pencereler görmeli; birden çok uygulama aynı anda pencerelerde çalışmalı.

**Kâhin kuralı:** Her görsel özellik QEMU QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı yazı tipi
ve düzen kurallarından ÜRETİLEREK doğrulanır (Dalga 39 `psf_kahin.py` deseni); ekran görüntüsünü kâhinin kendisinden
kopyalayıp "beklenen" yapmak YASAK. Girdi QMP `input-send-event` (fare + klavye) ile verilir. İki derleyici aynı görüntü.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex42_bulgular.md`'ye **C42-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını
YÜKSELTME. Performans: çizim tam ekran yeniden boyama yerine kirli dikdörtgenlerle; sürükleme sırasında kare süresi ölçülür.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex42_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-41 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex42_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum` (yalnız Spark; koşucu kullanma);
  sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Her bölümün sonunda bir **örnek ekran görüntüsü** `docs/drivers/dalga42_ekranlar/NN_ad.png` olarak kaydedilir (kâhin
  koşumundan; belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga42`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Pencere yöneticisi
1. Çoklu pencere ve odak: üst üste binen N pencere (en az 16), z sırası, tıklamayla öne getirme, klavye odağı yalnız
   odaktaki pencereye; Alt+Tab ile sırayla geçiş (ekranda küçük geçiş listesi).
2. Pencere işlemleri: başlık çubuğundan sürükleme, kenar ve köşelerden boyutlandırma (en az boyut sınırı), küçültme,
   büyütme/geri alma (çift tıklama başlıkta), kapatma; ekran dışına taşan pencere geri çekilir.
3. Çizim motoru: kirli dikdörtgen birleştirme, çift tamponlama (yırtılma yok), pencere içeriği istemci tamponunda;
   1280x800'de 8 pencere sürüklenirken kare süresi ölçülür ve rapora yazılır.

## B. Masaüstü kabuğu
4. Açılış: kabuk yerine masaüstü (duvar kâğıdı + görev çubuğu); `masaustu kapat` ile eski tam ekran kabuğa dönüş;
   seri konsol kabuğu her durumda çalışmaya devam eder.
5. Görev çubuğu: açık pencerelerin düğmeleri (tıkla: öne getir / küçült), sağda Dalga 41 durum çubuğu öğeleri (saat, ağ,
   disk, bellek).
6. Uygulama menüsü: "KEMGU" düğmesi → uygulama listesi (Terminal, Dosyalar, Düzenle, Görüntüleyici, Ayarlar, Kapat);
   klavyeyle gezinme; uygulama listesi bir yapılandırma dosyasından.
7. Duvar kâğıdı ve masaüstü simgeleri: PNG/JPEG duvar kâğıdı (`/ayarlar/duvar`), ölçekleme; masaüstünde çift tıklanabilir
   simgeler (dosya ve uygulama kısayolları).

## C. Uygulamalar pencerede
8. Terminal penceresi: Dalga 36 VT öykünücüsü bir pencerede; kabuk + `ssh` (Dalga 37) + `indir` pencerede çalışır;
   birden çok terminal aynı anda; pencere boyutu değişince satır/sütun güncellenir (SSH'de pencere boyu iletisi).
9. Grafik dosya yöneticisi: simge/liste görünümü, çift tıkla aç (dosya türüne göre uygulama), kopyala/taşı/sil (onaylı),
   USB ve iç disk bölümleri kenar çubuğunda.
10. `duzenle` ve görüntüleyici pencerede; dosya yöneticisinden açılır; aynı anda iki düzenleyici.

## D. Etkileşim ayrıntıları
11. Pano: metin kopyala/yapıştır (Ctrl+C/Ctrl+V) terminal ve düzenleyici arasında.
12. Sürükle-bırak: dosya yöneticisinden düzenleyiciye dosya bırakma ile açma.
13. Bildirimler: sağ alt köşede kısa bildirim (indirme bitti, USB takıldı, güncelleme hazır), zaman aşımıyla kaybolur.
14. Erişilebilirlik ve ölçek: yazı tipi büyüklüğü 1x/2x (yüksek çözünürlük için), yüksek karşıtlık teması.

## E. Sağlamlık ve teslim
15. Bir uygulama çökerse (süreç hatası) yalnız penceresi kapanır, masaüstü ayakta kalır; tohumlu rastgele fare/klavye
    girdisiyle 30 dakikalık masaüstü koşumu panik ya da bellek büyümesi üretmez (bellek ölçülür, sızıntı C42-xxx).
16. ARM64 (QEMU virt + ramfb ya da virtio-gpu) üzerinde masaüstünün açılması ve temel pencere işlemleri paritesi.
17. Kullanıcı kılavuzu "Masaüstü" bölümü ve kısayol tablosu; her örnek bir kapıda.
18. Mutasyon envanteri; iki ardışık yeşil tam takım; `codex42_ilerleme.md`, `codex42_bulgular.md`; draft PR.

## Ek havuz
1. Pencere döşeme kısayolları (Super+Sol/Sağ yarım ekran).
2. Saat/takvim açılır penceresi.
3. Basit hesap makinesi ve sistem izleyici (süreçler, bellek, CPU) uygulamaları.
4. Ekran görüntüsü alma (`PrintScreen` → `/ev/ekran_NNN.png`).
