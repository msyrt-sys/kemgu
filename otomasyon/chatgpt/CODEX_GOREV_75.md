# CODEX GÖREVİ 75 — H5: G6 günlük kullanım yolu (yığın koruma sayfası, dayanıklılık, G6 denetim seti, Türkçe USB klavye)

**1.0 ölçütü: H5** (A bölümü ayrıca H3). Ölçütler: `belgeler/KEMGU_1.0_Hedefi.md` (sahibi 22.12.2026'da onayladı, D-984).
Bu dalgadan itibaren her iş bir 1.0 ölçütüne bağlanır; bağlanamayan fikir `codex75_bulgular.md`'de "1.0 sonrası" başlığına
yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). `CLAUDE.md` kalıcı dersler:
"rc=0 bir İDDİADIR", "Beklenmedik sonuç önce ARACI şüpheli kılar", "Yeni kural = ayırt edici örnek + sabotaj + POZİTİF şekil".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex75_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal `origin/main` (`c7003b9067cb7a894629a3c7f250895cb22fc6f8`) üstünde başlar. Bu dalga TEK başına koşar (paralel dalga yok).
Kapını ve kapı haritası satırlarını `tests/drivers/mk/` + `test/kapi_haritasi.d/` düzeninde ekle. Tam takımlar Spark'ta
`~/.kemgu_takim.kilit` ile sıraya girer (bekleme normaldir; `~/kemgu-bin/make` sarmalayıcısı kilidi KENDİSİ alır, dışına ikinci
`flock` SARMA). Teslimden (son tam takımdan) önce `git merge origin/main`; rebase YOK.

**G6 (gerçek donanım):** G6'ya, AMT'ye, PXE sunucusuna ve `10.57.0.0/24` ağına ERİŞME. `tools/g6/**` altındaki betikleri
YAZARSIN ama G6'ya karşı KOŞMAZSIN; onları Claude koşar. Betikler sahte/kayıtlı günlüklerle birim testlenir.
**İNDİRME YOK:** dış korpus, font, paket indirilmez. Ağ sınamaları yalnız 127.0.0.1 üzerindeki yerel test sunucularıyla.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Bellek/sayfa tablosu iddiaları QMP ile konuk belleğinden OKUNARAK doğrulanır (konuğun kendi beyanı
yetmez). Ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test sunucuları/istemcileriyle. İki derleyici (`build/kemgu` ve
`build/codegen`) aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`, `test/kapi_haritasi.d/**`, `test/olcum/kapi_disarida.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen
alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-74 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre
yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru
`codex75_bulgular.md`'ye **C75-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`,
`test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek
aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:**
`calistir_derleme_olcum` tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü
hedeflerine (Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi (dalga 74 ile aynı takım kuralı)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex75_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları. Seçici "eşlenmeyen dosya" yüzünden
  `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları kapı haritasına doğru kapılarla ekle
  (`python3 tools/kapi/kapi_haritasi.py --yaz`), seçiciyi yeniden koş. Notta seçilen kapı sayısını ve rc'yi yaz.
- **TAM TAKIM BU DALGADA YALNIZ İKİ KEZ:** (1) 7. bölümden hemen sonra `## Ara tam takım`; (2) teslimden önce,
  `git merge origin/main` sonrasında `## Son tam takım`. İkinci onay takımını entegrasyon betiği koşar. Kırmızı tam takımdan
  sonra: kırmızı kapıları tek başına düzelt/koş, sonra BİR tam takım daha. Aynı anda birden fazla tam takım koşma. Takımdan önce
  `build/*.??????`, `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş
  (`tools/yuk/tekrar.py` var — kullan).
- Yeni komut eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga75`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Kullanıcı yığını koruma sayfası (ZORUNLU — dalga 24'ün yarım kalan işi, kullanıcı onaylı 20.12)
Kaynak malzeme: `otomasyon/chatgpt/dalga24_yarim/` (`yigin_koruma.patch`, `arm_yigin_kahin.py`, `KAYNAK.txt`). Yama 8.12
tabanına (`73ddd426`) göre yazıldı: **UYGULAMA, güncel koda YENİDEN YAZ.** Yamadaki fikirler doğru kabul edilmez; her biri
ölçülür. ⚠ Eski stash'te `kem_os_x86_blok_ortak.kem` içinde bir `+1`→`+0` değişikliği vardı: SABOTAJ ARTIĞIDIR, yamaya
alınmadı, sen de uygulama.
1. **x86_64:** her kullanıcı yerleşiminde yığının hemen altındaki sayfa EŞLENMEMİŞ kalır (`kxs_segmentler`: heap sonu ≤ yığın
   tabanı − 4096, aksi hâlde yükleme reddi). Kâhin (QMP): süreç tablosundan CR3'ü oku, koruma sayfasının PTE'si **0**, ilk yığın
   sayfasının PTE'si U/W/P. Davranış: `surecden yigin-sinir` (tabanın tam üstüne yazar) → çıkış 0;
   `surecden yigin-asim` (tabanın 8 bayt altına yazar) → `#PF` ile süreç SONLANDIRILIR, iletide adres = taban − 8, kabuk ayakta
   (ardından bir komut çalışır), diğer süreçler etkilenmez.
2. **ARM64:** özel alanın ilk sayfasının altı eşlenmemiş kalır (`kod_son > KAP_OZEL - 4096` reddi). Kâhin: konuk deneyi
   (`arm_yigin_konuk.kem` fikri) + QMP ile ESR (veri iptali, EL0) + FAR = taban − 16 + L3 girdileri (koruma 0, ilk yığın geçerli);
   diğer süreç çıkış 0. **İki derleyici** (`arm_deney_derle(..., derleyici=)`), `ag_arm_derle` takımına bağlı.
3. **Sabotajlar (her biri KIRMIZI olmalı, `grep -c` ile uygulandığı doğrulanarak):** koruma sayfası eşlenirse (PTE≠0);
   x86 heap/yığın sınırı kaldırılırsa; ARM `-4096` sınırı kaldırılırsa; `yigin-asim` kabuğu düşürürse. Pozitif şekil:
   `yigin-sinir` yeşil kalmalı (her şeyi reddeden sabotaj geçemez).
4. Belgele: `belgeler/` altındaki süreç/bellek belgesinde kullanıcı yerleşim haritası (heap, koruma sayfası, yığın) güncellenir.

## B. Dayanıklılık (H5 "24 saat" ölçütünün QEMU eşi + G6 çözümleyicisi)
5. **Konuk sayaçları:** kabukta periyodik, makinece okunur bir satır: `DAYANIM t=<ms> cekirdek_heap=<bayt> kullanici_heap=<bayt>
   surec=<n> tcp_acik=<n> tcp_biten=<n> hata=<n>` (adlar sabit; mevcut sayaçları kullan, yoksa ekle). Komut: `dayanim <sn>`
   (satır aralığı) ve `dayanim dur`. Kılavuz + yardım güncellenir.
6. **İş yükü + kâhin (x86 QEMU):** konuk `tcp dinle` hizmeti + konak 127.0.0.1 istemcisi (hostfwd) sürekli bağlan/veri/kapat;
   eş zamanlı periyodik süreç başlat/bekle; RAM diskinde (dalga 73) dosya yaz/oku/sil. Ölçüt (belgele, gerekçeli): ısınma (ilk
   %20) sonrası `cekirdek_heap` ve `kullanici_heap` için doğrusal eğim ≤ eşik ve tepe ≤ sınır; `hata=0`; istemcinin her
   bağlantısı doğrulanmış veriyle bitti; kabuk sonunda komut yanıtlar. Kısa kapı `calistir_x86_dayanim_kisa` (≤ 5 dk, takımda);
   uzun kip (`--sure` parametresi) takım DIŞINDA, `test/olcum/kapi_disarida.tsv`'de gerekçesiyle.
7. **Sabotajlar:** her turda tek küçük tahsis sızdırılırsa → eğilim KIRMIZI; hizmet her N. bağlantıyı düşürürse → KIRMIZI;
   RAM diski dosyası silinmezse → KIRMIZI. Pozitif: sabotajsız koşu yeşil, 3× tekrar.
8. **G6 çözümleyicisi `tools/g6/dayanim.py`:** SOL/seri günlüğünden `DAYANIM` satırlarını okuyup AYNI ölçütü uygulayan (ortak
   Python modülü — kâhin ile çözümleyici ölçütü İKİ YERDE yazılmaz), rc + tek satır özet veren araç. Ağ istemcisi ayrı bir
   araç (`tools/g6/dayanim_istemci.py`): hedef adres/port ZORUNLU parametre (varsayılan YOK). Birim testleri kayıtlı/sahte
   günlüklerle (yeşil, sızıntılı, hatalı, yarım satır). G6'ya karşı KOŞMA.

## C. G6 kapısı H5 denetim seti
9. G6 kapısının beklenen/yasak satırları bugün depo DIŞINDA bir kabuk betiğinde. Depoya taşı: `tools/g6/kapi_beklenen.tsv`
   (sütunlar: desen, tür=beklenen|yasak, kapsam=her_yer|yalniz_g6, açıklama) + `tools/g6/kapi_denetle.py <günlük>` (rc, eksik
   ve yasak satırların özeti). Bugünkü set: `KABUK_HAZIR`, `klavye yok; seri konsol`, `port 0 bos`, `NVME YOL`,
   `HDA_ADIM 7 bagli`, `PCI_BAR 251 0 .*yüksek eşlendi UC`, `PCI_BAG 251 bağlı` (beklenen); `HATA|PANIK:|ISTISNA|İSTİSNA|EFI HATA`
   (yasak). H5 eklemeleri: PXE açılışında RAM diskinin bağlandığını bildiren satır (dalga 73'ün ürettiği gerçek satırı kullan),
   yığın koruma sayfasının etkin olduğunu bildiren tek satırlık açılış beyanı (A bölümüne ekle).
10. Aynı denetleyiciyi x86 QEMU PXE kâhininin seri çıktısına uygulayan kapı: `her_yer` satırları QEMU'da da sağlanmalı;
    `yalniz_g6` satırları atlanır ve SAYISI yazdırılır (sessiz atlama yok). Sabotaj: beklenen satır kaldırılırsa / yasak
    satır üretilirse KIRMIZI.

## D. Türkçe USB klavye (H5)
11. USB HID klavye (boot protokolü) Türkçe Q yerleşimiyle: `ğüşıöç ĞÜŞİÖÇ`, `i/İ` ve `ı/I` ayrımı, AltGr katmanı (`@ € { } [ ]
    \ | ~ #`). PS/2 `drivers/ps2/klavye_tr.kem` ile **TEK tablo** (iki sürücü aynı kaynağı kullanır; kopya tablo YASAK — aynı
    soruyu iki yerde yanıtlayan kod ayrışır). Kâhin: QEMU `usb-kbd` + QMP `input-send-event` ile tuşlar; kabuk ekosu seri
    çıktıdan ve ekrandan (piksel) doğrulanır. Sabotaj: tabloda tek girdi bozulursa USB VE PS/2 kapıları birlikte KIRMIZI.

**→ 7. bölümden sonra (B bölümünün ortasında): `## Ara tam takım` (bu dalganın TEK ara tam takımı).**

## E. Teslim
12. `git merge origin/main` → `## Son tam takım` (yeşil); `codex75_ilerleme.md`, `codex75_bulgular.md` (C75-xxx derleyici
    bulguları + "1.0 sonrası" fikirler + önerilen LOOP güncellemesi metni — LOOP'a sen yazma); draft PR.

## Ek havuz (yalnız 1–12 bittiyse; her madde H3/H5'e bağlı)
1. Çekirdek IST yığınları: dalga 11 kanarya seçmişti (taşmayı erişim anında engellemez). Koruma sayfasına geçiş: QMP ile PTE=0,
   kasıtlı IST taşması `#DF`/`#PF` ile yakalanır, sabotaj kırmızı. (H3)
2. Dayanım kâhinine USB klavye çıkar-tak turu ekle (G56 sınıfı; H5).
3. `tools/g6/kapi_denetle.py` çıktısına önceki G6 günlüğüyle fark (yeni/kaybolan satırlar) kipi.
