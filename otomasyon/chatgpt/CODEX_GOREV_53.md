# CODEX GÖREVİ 53 — Masaüstü hedefi 16. adım: SMP yük kökleri, konukta IR üretimi, ilk açılış sihirbazı

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de (Lenovo ThinkCentre M900 Tiny) günlük kullanılabilir masaüstü. Dalga 52 KEMGU'nun kendi araçlarını
(`--token`, `--parse`, `--check`) KEMGU-OS içinde kullanıcı programı olarak çalıştırdı, yedeklemeyi ve kabuk betiklerini
kurdu. Claude'un 171 kapılık yük taraması bitti (kayıt `/home/msyrt/ky49_tarama.log`, salt okunur). Bu dalga: (1) taramanın
ve son tam takımların gösterdiği SMP kökleri, (2) öz-barındırmanın bir sonraki adımı — konukta LLVM IR üretimi, (3) fiziksel
makinede ilk açılışı kolaylaştıran kurulum sihirbazı. **Önce var olanı ölç;** yeniden yazma.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-52 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex53_bulgular.md`'ye **C53-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex53_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-52 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex53_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga53_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga53`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. SMP yük kökleri — ÖNCE BU
Kural: süre sınırını yükseltmek, yeniden deneme eklemek ya da kapıyı takımdan çıkarmak ÇÖZÜM DEĞİLDİR.
1. **`calistir_arm_smp_asiri` tam takımda aralıklı (C47-001 / C49-001 / C52-004).** Yalnız ağır taramada değil, normal
   tam takımda da düşüyor: Dalga 52 entegrasyon takımında (17.12 03:53) tek kırmızı buydu; tek başına 3/3 yeşil.
   Normal takım koşulunda (eşzamanlı başka iş, `-j10`) en az 30 tekrarla başarısızlık oranını ölç; bilet devrinin konak
   zamanlamasına bağımlılığını gidermeye çalış (ör. bekleyen vCPU'nun dönerken `wfe`/`yield` ile işlemciyi bırakması,
   bilet sahibinin sürekli dönmemesi). Kabul: normal takım koşulunda 0/30; doğruluk (sayaç eşitliği, FIFO) korunur.
2. **x86 SMP kapıları yük altında 3/3 düştü:** `calistir_bm_x86_smp_bellek` ve `calistir_bm_x86_smp_kilit` (tur
   dizinleri `/home/msyrt/Desktop/ky49/build/dalga49/yuk/tara-ho8kcuu4/` altında). Düşüşün doğruluk mu (bellek/kilit
   tutarlılığı) yoksa ilerleme/süre mi olduğunu ölç. İlerlemeyse Dalga 50'nin ARM sınıf ayrımını x86 SMP kapılarına da
   uygula (doğruluk zorunlu, ilerleme aşırı abonelikte ayrı sütun; normal takım sınırları DEĞİŞMEZ). Doğruluksa kök —
   x86 SMP Dalga 51'den beri masaüstünde gerçekten kullanılıyor.
3. **C52-002 ARM64 EFI 128 MiB bellek çakışması:** kökü bul ve düzelt.

## B. Öz-barındırma: konukta IR üretimi
4. `--llvm` yolunu kullanıcı ELF'i olarak derle (Dalga 52'nin `--token/--parse/--check` yöntemiyle; derleyici kaynağı
   DEĞİŞMEZ). Konukta küçük bir `.kem` dosyası için üretilen LLVM IR metni, konakta `build/codegen --llvm` çıktısıyla
   BAYT BAYT aynı olmalı (iki derleyiciyle kurulmuş iki ELF). Ulaşılamazsa ulaşılan en ileri nokta, bellek tepe değeri
   ve eksik yerleşikler `docs/drivers/dalga53_oz_barindirma.md`'ye.
5. **C52-001 ondalık biçimleme:** konuk çalışma zamanındaki 15 hane / ±99 üs sınırını kaldır — konaktaki `strtod` +
   en kısa gidiş-dönüş biçimlemesiyle (15–17 hane) aynı sonucu veren doğru yuvarlamalı dönüşüm (kullanıcı alanında,
   `runtime/*.kem` ya da `test/kullanici/**`). Kâhin: konakta Python `float.__repr__`/`float()` ile en az 10.000
   rastgele + uç değer (alt normal, en büyük, ±0, yuvarlama sınırları) bayt bayt.
6. Düzenleyicide F7'ye ek: `.kem` dosyasını konukta IR'a çevirip yeni pencerede gösterme (ulaşılan aşamaya göre).
7. Performans: konukta `--llvm` süresi ve bellek tepe değeri; konaktaki değerlerle tablo.

## C. İlk açılış sihirbazı ve ekran
8. İlk açılış sihirbazı (kullanıcı yoksa ya da `AYAR.TXT` boşsa): dil (Türkçe), klavye düzeni, saat dilimi, ilk
   kullanıcı + parola, ağ (DHCP/statik), güncelleme kaynağı (isteğe bağlı). Geri/İleri, iptalde güvenli varsayılan;
   sonuç `AYAR.TXT`'ye ve kullanıcı veritabanına. Piksel kâhiniyle her adım; iki derleyici.
9. Ekran çözünürlüğü: UEFI GOP kiplerini listele, Ayarlar'da seç, onay sayacıyla (15 sn içinde onaylanmazsa eski
   kipe dön), seçim kalıcı. QEMU'da `-device` ekran seçenekleriyle birden çok kip doğrulanır.
10. M900 kılavuzuna sihirbaz ve çözünürlük adımları; ekran görüntüleri.

## D. Teslim
11. ARM64 paritesi: konukta `--llvm` ve sihirbaz ARM64 QEMU'da da (uygulanabilen kısımlar).
12. Kılavuz: konukta derleme, sihirbaz, çözünürlük.
13. Performans: açılışa sihirbaz denetiminin etkisi (kullanıcı varken ≤ %1).
14. Dalga 52'den kalan açık bulgular (`codex52_bulgular.md`).
15. Yük taramasını (`yuk-taramasi`) bu dalganın SMP değişiklikleriyle SMP kapılarında yeniden koş; sonuçları yaz.
16. M900 ilk açılış kontrol listesini güncelle.
17. İki ardışık yeşil tam takım; `codex53_ilerleme.md`, `codex53_bulgular.md`; draft PR.

## Ek havuz
1. Sihirbazda erişilebilirlik: büyük yazı / yüksek karşıtlık seçeneği.
2. Konukta derlenen `.kem` için IR'ın satır sayısı ve işlev listesi özeti.
3. Çözünürlük değişiminde masaüstü simgelerinin yeniden yerleşimi.
