# CODEX GÖREVİ 59 — Masaüstü hedefi 22. adım: okuyucu tarayıcı T1 (HTML ayrıştırma, DOM, CSS çekirdeği), G6 araçlarında AMT digest gerçeği

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef: KEMGU-OS
üzerinde metin ağırlıklı sayfaları gösterebilen bir OKUYUCU tarayıcı (JavaScript YOK). Plan `build/tarayici_serisi_plani.md`
(T0 güvenli çerçeve tamponu Dalga 58'de bitti). Bu dalga T1: güvenilmeyen girdiden DOM ağacı ve stil. Ağdan gelen her bayt
düşman kabul edilir: ayrıştırıcılar `güvensiz` İÇERMEZ (Dalga 58 envanter kapısı yeni dosyaları SIFIR tavanla kaydeder),
her derinlik/boy/sayı sınırlıdır, taşma = kırpma + tanı, panik değil.

**G6 ÖLÇÜLMÜŞ GERÇEKLER (Claude, 2026-12-18, gerçek donanım):** G6 AMT 14 yönlendirme oturumu YALNIZ digest doğrulama
(tür 4, qop) kabul eder; `amtterm` 1.4 "session authentication failed" verir. HP BIOS SOL'a ancak AMT_BootSettingData
UseSOL=true + SetBootConfigRole ile yazar; düz sıfırlamada SOL boş kalır. SOL oturumu istemci nabzı (0x2B, ~2 sn) olmadan
RxTimeout'ta kapanır. Dalga 58'in `tools/g6/` amtterm varsayımı bu yüzden gerçek G6'da ÇALIŞMAZ.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `runtime/mimari/x86_64/kem_acpi_uefi.kem`,
`test/ornekler/kem_os_x86_blok_ortak.kem`. Bulgu varsa yalnız `codex59_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu (html5lib-tests vb.) ve font İNDİRİLMEZ; korpus tanımdan elle yazılır, kaynağı (WHATWG
bölüm adı) her örnekte belirtilir.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-55 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex59_bulgular.md`'ye **C59-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex59_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-55 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex59_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga56`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. G6 araçları — digest gerçeği (ÖNCE BU, kısa)
1. `tools/g6/` SOL ve güç araçlarını amtterm'e bağımlılıktan çıkar: yerleşik Python AMT yönlendirme istemcisi (StartRedirection
   → AuthenticateSession sorgu → digest tür 4 qop → StartSOL → 0x27 kontrol → 0x2B nabız; 0x2A veri, 0x29/0x21/0x24 iletileri),
   WS-Man güç (CIM_PowerManagementService) ve UseSOL/BIOSSetup açılış ayarı. Parola YALNIZ `~/.config/kemgu/amt_g6` (600 değilse
   red) ya da getpass; komut satırı/ortam/günlükte ASLA. Sahte AMT sunucusu (127.0.0.1) yalnız tür 4 kabul eder → kâhin: düz
   parola isteyen istemci reddedilir, digest istemci veri alır, nabızsız oturum zaman aşımında kapanır.
2. Belgeleri (`G6_Ag_Acilis.md`, `G6_Mini_Ilk_Acilis.md`) ölçülmüş gerçeklerle düzelt (MEBx'e HP Startup Menu → ME Setup (F6);
   MEBx ABD klavye düzeni; amtterm uyarısı).

## B. HTML ayrıştırma (T1)
3. WHATWG tokenizer'ın okuyucu için gerekli alt kümesi: veri/etiket/öznitelik/yorum/DOCTYPE/RCDATA/RAWTEXT (script/style
   içeriği METİN olarak atlanır, ÇALIŞTIRILMAZ), adlandırılmış karakter başvurularının yaygın alt kümesi + sayısal başvurular
   (geçersiz kod noktaları U+FFFD), UTF-8 doğrulama (bozuk dizi → U+FFFD).
4. Ağaç kurucu: html/head/body örtük oluşturma, p/li/dt/dd/h1-h6 örtük kapanma, tablo için sadeleştirilmiş kip, biçimlendirme
   öğeleri için "etkin biçim" listesinin sınırlı sürümü (adoption agency TAM değilse belgele ve kâhinde işaretle). Derinlik,
   düğüm sayısı, öznitelik sayısı/boyu sınırlı.
5. DOM dökümü (html5lib ağaç biçimine benzer metin) → kâhin: elle yazılmış en az 150 örnek (her örnekte WHATWG bölüm adı),
   iki derleyici aynı döküm. Bulanık kapı: rastgele/bozuk bayt üreteci (tohumlu, kayıtlı), 10.000 girdi — çökme/sonsuz döngü/
   sınır aşımı yok, her girdi sınırlı adımda biter.

## C. CSS çekirdeği (T1)
6. CSS sözdizimi tokenizer + ayrıştırıcı (kurallar, seçiciler: tür/sınıf/kimlik/torun/çocuk/öznitelik varlığı; özellikler:
   display, color, background-color, font-size, font-weight, font-style, text-align, margin/padding/border(-width), width,
   white-space, list-style-type). Bilinmeyen → yok sayılır + sayaç. Basamaklama: özgüllük + kaynak sırası + kalıtım + varsayılan
   kullanıcı-ajanı stil sayfası (okuyucu için sade).
7. Hesaplanmış stil dökümü kâhini (≥100 örnek) + CSS bulanık kapısı.

## D. Teslim
8. Yeni ayrıştırıcı dosyalarında `güvensiz` = 0 (envanter kapısına SIFIR tavanla kayıt); sınır sabitleri tek yerde.
9. Yük taraması: değişen kapı aileleri. `belgeler/Tarayici_T1.md`: mimari, sınırlar, bilinen eksikler (adoption agency vb.).
10. İki ardışık yeşil tam takım; `codex59_ilerleme.md`, `codex59_bulgular.md`; draft PR.

## Ek havuz
1. Basit blok/satır içi yerleşimin İLK adımı: hesaplanmış stilden kutu ağacı dökümü (çizim yok).
2. `<a href>` bağlantı listesi ve göreli URL çözümü (WHATWG URL alt kümesi) + kâhin.
3. HTML/CSS ayrıştırma süresi ve bellek tepe ölçümü (büyük sentetik sayfa).
