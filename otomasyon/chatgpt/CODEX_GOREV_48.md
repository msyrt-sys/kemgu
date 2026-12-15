# CODEX GÖREVİ 48 — Masaüstü hedefi 11. adım: aralıklı kapıların kökleri, açılış dayanıklılığı, web görüntüleyici ve düzenleyici

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de (Lenovo ThinkCentre M900 Tiny) günlük kullanılabilir masaüstü. Dalga 47 tanı araçlarını, NVMe yolunu,
saat/güç düğmesini ve 6 saatlik dayanıklılık ölçümünü kurdu. Bu dalga: (1) tam takımı aralıklı kıran kapıların KÖKLERİ
(Claude'un derleyici tam takımları son dört koşunun üçünde yalnız `calistir_bm_x86_http` yüzünden kırmızı bitti),
(2) Dalga 47'den açık kalan açılış dayanıklılığı işleri, (3) iki günlük kullanım uygulaması.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-47 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex48_bulgular.md`'ye **C48-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex48_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-47 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex48_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga48_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga48`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Aralıklı kapıların kökleri — ÖNCE BU
Kural: süre sınırını yükseltmek, yeniden deneme eklemek ya da kapıyı takımdan çıkarmak ÇÖZÜM DEĞİLDİR. Kök bulunmadan
bölüm kapanmaz; bulunamazsa ölçümler ve elenen hipotezler `codex48_bulgular.md`'ye yazılır.
1. **C47-003 HTTP kapanışı (`calistir_bm_x86_http`).** Dalga 47 paket kaydı: son bağlantıda ilk HTTP yanıtından sonra
   konuktan ACK/FIN çıkmıyor, sunucu 1,2/4,2/10,2 sn'de yeniden iletiyor → konuk TCP yığını yük altında bir segmenti
   kaçırıyor ya da durum makinesi takılıyor. (a) Yükü yeniden üreten bir harness yaz: aynı hedefi, host CPU'ları paralel
   QEMU/derleme yüküyle doldurulmuşken (taskset ile 2 CPU'ya sabitle) 30+ kez koş, başarısızlık oranını ölç. (b) Hata
   anında konuk tarafında alma halkası (RX descriptor) durumu, TCP yuvası durumu, son alınan/gönderilen sıra numaraları ve
   kesme sayaçlarını yazan tanıyı Dalga 47'nin ölçüm kancasına ekle. (c) Kökü düzelt (olası adaylar: RX halkasının
   taşmasında kesme kaybı, yeniden iletilen segmentin yinelenen sayılıp düşürülmesi, FIN/ACK'in zamanlayıcı yolunda
   unutulması). Kabul: yük harness'ında 0/50 hata, iki derleyici.
2. **C47-004 AC97 alarm kaydı** (3.785 < 3.800 PCM çerçeve, yük altında): kayıt penceresinin neyle sınırlandığını ölç
   (konuk tiki mi, host zamanlayıcısı mı, DMA tamponu mu). Kâhin eşiği yanlışsa nedenini yazarak düzelt; konuk eksik
   çalıyorsa konuğu düzelt. Kabul: yük harness'ında 0/30.
3. **C47-001 ARM64 SMP** (`calistir_arm_smp_asiri`): aynı yük harness'ıyla ARM tarafında 50 koşu; hata görülürse kökü.
4. **Kabuk bellek eğimi** (Dalga 47 bölüm 13: kabuk ≈ 10,2 KB/saat, kabuk bloğu 2 → 3): eğimin hangi işlemden geldiğini
   bul (Dalga 46'nın blok sayımı yöntemiyle), düzelt; 2 saatlik karışık yükte kabuk bloğu sabit kalmalı.

## B. Açılış dayanıklılığı (C47-002 açık kalanları)
5. **Erken kalıcı kayıt:** ESP bağlanmadan önceki çekirdek iletileri bellekteki halka tamponda tutulur; ESP bağlanınca
   `GUNLUK.TXT`'ye boşaltılır. ESP bağlanmadan önce takılan açılışta (yapay mutasyonla) GOP'ta son aşama görünür; ESP
   sonradan bağlanabiliyorsa (güvenli kipte yeniden açılış) önceki açılışın erken kayıtları kaybolmaz mı — ölç ve yaz.
6. **Genel sürücü init bekçisi:** sözleşme yaz (`belgeler/`): her sürücü init'i süre sınırıyla koşar; aşılırsa sürücünün
   `durdur` kancası çağrılır (DMA'yı durdurur, kesmeyi kapatır), sürücü o açılış için kara listeye alınır, açılış sürer.
   HDA bekçisi bu sözleşmeye taşınır; en az iki başka sürücüye (ağ ve depolama birer tane) uygulanır. Yanıtsız aygıt
   benzetimiyle her biri doğrulanır.
7. **Sonraki açılışta otomatik güvenli kip:** art arda 2 açılış aynı aşamada takılırsa (günlükten okunur) üçüncü açılış
   o sürücüyü kara listeye alarak başlar ve masaüstünde bildirim gösterir. Temiz açılış sayaçları sıfırlar.

## C. Web görüntüleyici
8. **HTTP istemci katmanı:** mevcut HTTP istemcisinin üzerine yönlendirme (301/302, en çok 5), `Content-Length` ve
   parçalı aktarım, gzip, zaman aşımı; hatalar kullanıcıya okunur ileti olarak.
9. **HTML alt kümesi oluşturucu:** `h1-h3`, `p`, `br`, `a`, `ul/ol/li`, `pre/code`, `b/i`, `title`; bilinmeyen etiket
   yok sayılır, bozuk HTML'de çökme yok. Satır kaydırma ve kaydırma çubuğu. Piksel kâhiniyle doğrulanır.
10. **Görüntüleyici penceresi:** adres çubuğu, geri/ileri, bağlantıya tıklama, sayfa içi arama (Ctrl+F), sayfayı `/ev/`
    altına kaydetme. Yalnız 127.0.0.1 yerel test sunucusuna karşı test edilir; dış adres testte kullanılmaz.

## D. Metin düzenleyici
11. Bul/değiştir (tümünü değiştir, büyük/küçük harf duyarlılığı), geri al/yinele (en az 100 adım), satır numaraları,
    satıra git (Ctrl+G). Türkçe karakterlerle (ç, ğ, ı, İ, ö, ş, ü) arama ve büyük/küçük harf kuralları doğru.
12. Büyük dosya: 1 MB metin dosyasını açma, kaydırma ve kaydetme süresi ölçülür; kare süresi gerilemesi ölçülüp yazılır.
13. Kaydedilmemiş değişiklikle pencereyi kapatmada onay; güç düğmesi kapanışında (Dalga 47 bölüm 10) da onay sorulur.

## E. Teslim
14. ARM64 paritesi: erken kalıcı kayıt ve init bekçisi ARM64 QEMU'da da (uygulanabilen kısımlar).
15. Kılavuz: web görüntüleyici, düzenleyici kısayolları, otomatik güvenli kip; `belgeler/M900_Tiny_Ilk_Acilis.md`
    güncellemesi.
16. Performans: açılış süresine bekçi + erken kayıt etkisi ≤ %3.
17. İki ardışık yeşil tam takım; `codex48_ilerleme.md`, `codex48_bulgular.md`; draft PR.

## Ek havuz
1. Web görüntüleyicide yer imleri ve geçmiş (`/ev/.web/`).
2. Düzenleyicide sözdizimi renklendirme (`.kem` anahtar kelimeleri).
3. Masaüstünde bildirim geçmişi paneli.
