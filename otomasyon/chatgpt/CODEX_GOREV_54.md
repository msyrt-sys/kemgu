# CODEX GÖREVİ 54 — Masaüstü hedefi 17. adım: HP EliteDesk 800 G6 Mini hazırlığı, uzaktan seri konsol, konukta yerel derleme

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Kullanıcı ikinci
(ya da yeni birincil) fiziksel hedef olarak **HP EliteDesk 800 G6 Desktop Mini** aldı: Intel Comet Lake i5-10500T (vPro),
Q470 yonga seti, 16 GB, 256 GB M.2 NVMe, iki M.2 2280 yuvası, Intel I219-LM (Comet Lake PCH sürümü), Intel UHD 630,
HDA (Realtek kodek), xHCI, DisplayPort. vPro olduğu için Intel AMT ve Serial-over-LAN (SOL) büyük olasılıkla var.
M900 Tiny (Skylake, I219-LM Sunrise Point) desteği de korunacak; her değişiklik iki makineyi de bozmamalı. Dalga 53
SMP köklerini, konukta LLVM IR üretimini ve ilk açılış sihirbazını kurdu. Bu dalga: (1) G6'ya özgü donanım farkları,
(2) AMT SOL ile uzaktan seri konsol, (3) öz-barındırmada bir adım daha. **Önce var olanı ölç;** yeniden yazma.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-53 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex54_bulgular.md`'ye **C54-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex54_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-53 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex54_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga54_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga54`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. HP EliteDesk 800 G6 Mini hazırlığı — ÖNCE BU
1. **Donanım farkları tablosu** (`belgeler/G6_Mini_Donanim.md`): M900 (Q170/Skylake) ile G6 (Q470/Comet Lake) arasında
   KEMGU'yu ilgilendiren farklar — PCH ve PCI kimlikleri, I219-LM sürümü (PHY ve NVM erişim farkları; `drivers/ag/i219.kem`
   Sunrise Point içindir), xHCI, HDA kodek, GOP, ACPI tabloları, NVMe, TPM/Secure Boot/HP Sure Start. Kaynak yalnız depoda
   ya da yerelde bulunan belgeler ve genel bilgi; dış ağ yok. Emin olunmayan kimlikler "DOĞRULANACAK" diye işaretlenir.
2. **I219-LM (Comet Lake) deneysel desteği:** `drivers/ag/i219.kem`'i PCH kuşağına göre parametreleştir (Sunrise Point /
   Cannon-Comet Lake farkları: ULP, K1, PHY sıfırlama süreleri, NVM/flash erişimi). Comet Lake kimliklerini "deneysel"
   olarak bağlama tablosuna ekle. QEMU'da bu kart olmadığı için Dalga 50'nin yöntemi: yazmaç dizisi üreten saf işlevler
   + Python kâhin, iki kuşak için ayrı ayrı. Kimlik bilinmiyorsa sürücü bağlanmaz, donanım raporu kimliği yazar.
3. **İlk açılışta otomatik tanı:** donanım raporu G6/M900 modelini (SMBIOS üretici/ürün) tanır ve "bu makinede beklenip
   bulunamayan aygıtlar" listesini ESP'ye yazar (`rapor_oku.py` bunu özetler). QEMU'da SMBIOS alanları `-smbios` ile
   G6 ve M900 olarak benzetilir.
4. **G6'ya en yakın QEMU yapılandırması:** q35 + NVMe (iki disk) + e1000e + intel-hda + xHCI + `-smbios` G6 alanları;
   uçtan uca açılış, masaüstü, ağ, ses; iki derleyici. Makefile hedefi (`dalga54-g6`).

## B. Uzaktan seri konsol (AMT SOL)
5. AMT SOL, konuk tarafında BIOS'un sanal seri portu olarak görünür (PCI "Intel AMT SOL Redirection", 16550 uyumlu).
   KEMGU'nun seri konsol sürücüsünün PCI 16550 aygıtlarını (MMIO ya da port G/Ç) bulup kullanabildiğini sağla; QEMU'da
   `-device pci-serial` ile benzetilir ve çekirdek iletileri oraya da akar (iki seri hedef aynı anda).
6. Kılavuz (`belgeler/G6_Mini_Ilk_Acilis.md`): BIOS'ta AMT/MEBx'i açma, SOL'u etkinleştirme, başka bir bilgisayardan SOL
   ile bağlanma (açık kaynak araçlarla; parola ve ağ ayarlarını kullanıcı yapar), KEMGU açılışını SOL'dan izleme;
   Secure Boot/Sure Start ayarları; USB'den açılış; Dalga 51 güncellemesi ve geri dönüşü. M900 kılavuzuyla tutarlı.
7. Açılış menüsüne (Dalga 46) "seri konsol: otomatik / COM1 / PCI seri / kapalı" seçeneği; seçim kalıcı.

## C. Öz-barındırma: bir adım daha
8. Dalga 53'ün konukta IR üretiminin üzerine: IR'dan konukta makine koduna giden en kısa yol için fizibilite ölçümü
   (KEMGU'da yazılmış basit bir x86_64 assembler/linker mi, IR alt kümesinden doğrudan kod üretimi mi). Karar için
   ölçüm tablosu ve öneri `docs/drivers/dalga54_oz_barindirma.md`; uygulanabilir küçük bir alt küme (ör. yalnız
   tamsayı aritmetiği + çağrı + dönüş içeren `.kem` → çalışan ELF) konukta uçtan uca gösterilebiliyorsa göster.
9. Konukta derleme sürelerini ve bellek tepe değerlerini Dalga 53 ile karşılaştır.

## D. Teslim
10. ARM64 paritesi: PCI seri konsol ARM64 QEMU'da da (uygulanabiliyorsa).
11. Kılavuz: G6 ilk açılış, SOL, iki makine arasındaki farklar.
12. Performans: açılışa SMBIOS/model tanıma etkisi ≤ %1.
13. Dalga 53'ten kalan açık bulgular (`codex53_bulgular.md`).
14. Yük taramasını (`yuk-taramasi`) yalnız x86 SMP ve ağ kapılarında yeniden koş; sonuçları yaz.
15. M900 ve G6 ilk açılış kontrol listelerini tek bir karşılaştırmalı listede birleştir.
16. `rapor_oku.py`'nin G6 benzetimiyle üretilen ESP kayıtlarını doğru özetlediğini doğrula.
17. İki ardışık yeşil tam takım; `codex54_ilerleme.md`, `codex54_bulgular.md`; draft PR.

## Ek havuz
1. Donanım raporunda "bu makineye benzer bilinen makineler" (G6/M900) karşılaştırması.
2. SOL üzerinden açılış menüsünü uzaktan kullanma (klavye girişi seri porttan).
3. G6'nın ikinci M.2 yuvası için kurulum aracında hedef seçimi.
