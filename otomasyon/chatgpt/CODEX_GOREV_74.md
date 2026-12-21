# CODEX GÖREVİ 74 — Yük altında kararlılık: aralıklı kapıları kökünden açıkla ve sağlamlaştır

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı).
`CLAUDE.md` kalıcı dersler: "rc=0 bir İDDİADIR", "Beklenmedik sonuç önce ARACI şüpheli kılar" ve D-849/D-850 (G26):
yalnız yük altında görülen bir kırmızı **gerçek bir çekirdek kusuruydu** (süreç yalıtımı). Bu dalganın ruhu budur:
aralıklı kırmızı ne "sadece yük" diye geçiştirilir ne eşik gevşetilerek susturulur.

**Bağlam (ÖLÇÜLDÜ, 19–20.12 paralel dalga denemesi):** Spark'ta iki Codex oturumu + tam takımlar eş zamanlı koşarken
(yük ortalaması 15–25) şu kapılar ARALIKLI kırmızı verdi; hepsi tek başına yeşil:
- `calistir_arm_zaman_orani` — konuk zamanlayıcısı 71 Hz < 75 eşiği (konak duvar saatiyle mi ölçülüyor?).
- `calistir_bm_x86_paket` — kapanış çıktısı eksik/sırası farklı.
- `calistir_bm_x86_tcp_kayip` (LOOP G50) — konuk yeniden iletim sayacı 132, pcap 131 (bir eksik).
- `calistir_x86_usb_cikar_tak` (LOOP G56) — USB klavye çıkarılıp takılınca yük altında aralıklı.
- `calistir_arm_smp_paralel` — G26 (D-850) ile kapandı; yük altında YENİDEN koşturulup kapalı olduğu teyit edilecek.
Tam takım süresi yük altında 20 → 50 dk uzuyor (`test/olcum/zaman.tsv`, `kapi_butce.tsv`).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 74 dakikada ilerlemezse `codex74_bulgular.md`'ye kısa not yazıp geç.

**⚠ YÜK DENEYLERİ KURALI (Spark paylaşımlı):** Yapay yük üreten her deney `flock /home/msyrt/.kemgu_takim.kilit` altında
koşar (tam takımlarla aynı kilit; bekleme normaldir) ve TEK deney ≤ 20 dk sürer. Yük üretici süreçleri PID ile izlenir ve
deney sonunda (hata/zaman aşımı dâhil — `trap`) HEPSİ öldürülür; artık süreç = hata. Yük, bellek baskısında en çok
sistem belleğinin %25'ini kullanır. Gerçek diske yalnız `build/` altına yazılır.

**DALGA TABANI:** Bu dal dalga 72 dalının (`de2709a2ea1bb1f5b4a3d53f966320223bd46efc`) üstünde başlar; o dalganın PR'ı main'e henüz girmemiş
olabilir — beklenen durum. **Dalga 73 AYNI ANDA ayrı bir Codex oturumunda çalışıyor** (paralel). Paralel/bekleyen dalgaların
alanları: dalga 71 (PR #502, main'e girmek üzere) = paralel geliştirme altyapısı (`tests/drivers/Makefile.drivers` ve
`test/kapi_haritasi.tsv`'yi `tests/drivers/mk/` ve `test/kapi_haritasi.d/`'ye TAŞIYOR, `tools/kapi/**`, `.gitattributes`, HDA
bağlama); dalga 73 (ŞU AN KOŞUYOR) = ağdan RAM diski + Gizli Hat RAM kökü (`boot/efi/**`, `tools/g6/**`, `kd_ramdisk_*`,
`gizli_*` işlevleri, `tests/drivers/uart/dalga58_pxe.py` ve yeni PXE kâhinleri). O ALANLARA DOKUNMA. Kapını ve kapı haritası satırlarını, dalga 71 dalı tabanda YOKSA kök `Makefile`'ın SONUNA ve
`test/kapi_haritasi.tsv`'nin SONUNA tek blok olarak; dalga 71'in `mk/` + `kapi_haritasi.d/` düzeni tabanda VARSA o düzende
ekle. Tam takımlar Spark'ta kilitle sıraya girer; bekleme normaldir. Teslimden (son tam takımdan) önce `git merge
origin/main`; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex74_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex74_bulgular.md`'ye **C74-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex74_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga74` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
  `test/kapi_haritasi.tsv`'ye doğru kapılarla ekle (`python3 tools/kapi/kapi_haritasi.py --yaz`), seçiciyi yeniden koş.
  Notta seçilen kapı sayısını ve rc'yi yaz.
- **TAM TAKIM BU DALGADA YALNIZ İKİ KEZ:** (1) 10. bölümden hemen sonra `## Ara tam takım 10`; (2) teslimden önce,
  `git merge origin/main` sonrasında `## Son tam takım`. İkinci onay takımını entegrasyon betiği koşar — "iki ardışık
  yeşil tam takım" ARTIK İSTENMEZ. Kırmızı tam takımdan sonra: kırmızı kapıları tek başına düzelt/koş, sonra BİR tam takım
  daha (bu durumda üçüncü takım serbesttir). Aynı anda birden fazla tam takım koşma. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga74`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Yük altında yeniden üretim aracı
1. `tools/yuk/uret.py`: belirlenimci, sınırlı yük üretici (CPU iş parçacığı sayısı, bellek baskısı, `build/` altında G/Ç;
   tohum + süre parametreli; ayrıntılı kendi günlüğü). `tools/yuk/tekrar.py <make-hedefi> --n N --yuk <profil>`: hedefi N kez
   yüklü/yüksüz koşar, geçme oranını, süreleri ve her kırmızının tanı dizinini (ilk 3) `build/yuk/<hedef>/` altına yazar.
   Kilit kuralına uyar. Kendi birim testleri (sahte hedefle: her zaman geçen / her zaman kalan / %50) + sabotaj (oran yanlış
   hesaplanırsa kırmızı). Kapı: `calistir_yuk_arac` (hızlı, yük ÜRETMEDEN sahte hedefle).
2. Taban ölçüm: beş kapının her biri yüksüz N=10, yüklü N=20 (profil `paralel`: Spark'ta ölçülen yüke yakın). Sonuç
   tablosu `docs/drivers/codex74_ilerleme.md`'ye.

## B. Kök neden ve onarım (her kapı ayrı commit)
Her kapı için: (i) kırmızıyı yük altında yeniden üret, (ii) kökü SINIFLA: **kâhin zamanlaması** (konak saatine/duvar süresine
bağlı ölçüm, sabit `sleep`, kısa zaman aşımı, çıktı okuma yarışı) / **konuk kusuru** (çekirdek, sürücü — kapsam içindeyse
onar, derleyiciyse C74-xxx) / **QEMU davranışı** (belgelenmiş kanıtla), (iii) onarım ölçülebilir ölçüte dayansın.
3. `calistir_arm_zaman_orani`: oranı konak duvar saati yerine konuğun kendi sanal sayacına (CNTVCT/CNTFRQ) veya QEMU
   sanal saatine karşı ölç; eşik GEVŞETİLMEZ. Sabotaj: konuk zamanlayıcısı gerçekten 50 Hz'e düşürülürse yük altında da
   yüksüz de KIRMIZI.
4. `calistir_bm_x86_paket`: kapanış çıktısı yarışını bul (seri tampon boşaltma / QEMU çıkış zamanı / kâhin okuma). Sabotaj:
   gerçek eksik paket kırmızı kalır.
5. G50 `calistir_bm_x86_tcp_kayip`: 132/131 farkının kaynağı (pcap yakalama başlangıcı mı, sayaç tanımı mı, gerçek fazla
   iletim mi?). Ölçütü tanımla ve belgele; sabotaj: bir yeniden iletim eksik/fazla sayılırsa kırmızı.
6. G56 `calistir_x86_usb_cikar_tak`: yük altında hangi adımda düştüğünü ölç (QMP device_del/device_add zamanlaması, konuk
   port tarama aralığı, kâhin zaman aşımı). Konuk sürücüsünde gerçek bir yarış varsa onar (`drivers/usb/**` DOKUNMA listesinde
   — G6 çalışması; bu durumda yalnız bulgu + en küçük tekrar).
7. `calistir_arm_smp_paralel`: yüklü N=50 (`tests/qemu/arm_paralel_tara.py` varsa onunla) → G26'nın kapalı olduğunun
   ölçümü. Kırmızı çıkarsa yeni bulgu (G26 kaydındaki "hatalı parçalar HEP BÜYÜK" imzasıyla karşılaştır).

**→ 7. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## C. Tam takım yük dayanıklılığı
8. Beş kapı için onarım sonrası yüklü N=20 yeniden ölçüm (oran tablosu önce/sonra). Hedef: yüklü 20/20; ulaşılamayanların
   gerekçesi.
9. `test/olcum/kapi_butce.tsv` ve `zaman.tsv`'den yük altında en çok uzayan 10 kapıyı raporla (yüksüz/yüklü süre). Sabit
   `sleep`/kısa zaman aşımı kullanan kâhinlerin envanterini çıkar (`tests/qemu/**`, `tests/drivers/**` — dosya:satır, süre,
   neyi beklediği); en riskli 5'ini koşul-bekleme (seri satırı / QMP olayı) ile değiştir. Kapı süreleri artmamalı.
10. `belgeler/Yuk_Altinda_Kararlilik.md`: aralıklı kırmızıya yaklaşım kuralı (yeniden üret → sınıfla → ölçütle onar →
    sabotaj), araçların kullanımı, ölçülen tablo.

## D. Teslim
11. `git merge origin/main` → `## Son tam takım` (yeşil); `codex74_ilerleme.md`, `codex74_bulgular.md` (G50/G56 kökleri +
    önerilen LOOP güncellemesi metni — LOOP'a sen yazma); draft PR.

## Ek havuz
1. `tekrar.py`'ye "ikiye bölme" kipi: kırmızının hangi commit'te başladığını yük altında arayan (git bisect sarmalayıcı).
2. Kapı başına "yük duyarlılığı" sütunu (`kapi_butce.tsv` yanına ayrı dosya), yük altında süre çarpanı.
