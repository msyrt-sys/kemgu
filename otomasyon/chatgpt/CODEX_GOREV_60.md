# CODEX GÖREVİ 60 — Masaüstü hedefi 23. adım: okuyucu tarayıcı T2 (yerleşim, çizim, sayfa getirme)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Okuyucu tarayıcı
(JavaScript YOK) serisi: T0 güvenli çerçeve tamponu (Dalga 58), T1 HTML/DOM/CSS ayrıştırma ve hesaplanmış stil (Dalga 59,
`belgeler/Tarayici_T1.md`). Bu dalga T2: hesaplanmış stilden ekrana — kutu ağacı, blok/satır içi yerleşim, metin kırma,
Dalga 58 sınırlı yüzeyleri ÜZERİNDEN çizim — ve sayfayı ağdan (HTTP/HTTPS) getirme. Ağdan gelen her bayt düşman kabul edilir:
yeni yerleşim/çizim/getirme dosyalarında `güvensiz` = 0 (envanter kapısına sıfır tavanla kayıt), her boy/derinlik/sayı sınırlı.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `runtime/mimari/x86_64/kem_acpi_uefi.kem`,
`test/ornekler/kem_os_x86_blok_ortak.kem`. Bulgu varsa yalnız `codex60_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-55 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex60_bulgular.md`'ye **C60-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex60_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-55 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex60_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga56`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Kutu ağacı ve yerleşim (ÖNCE BU)
1. Hesaplanmış stilden kutu ağacı: block, inline, inline-block (sınırlı), list-item (işaretçi), display:none; anonim blok
   kutular. Kutu ağacı dökümü kâhini (≥80 örnek, iki derleyici).
2. Blok yerleşimi: genişlik/margin/padding/border hesabı, auto margin ortalama, dikey margin birleşmesi (basit durumlar).
   Satır içi yerleşim: kelime kırma (boşluk, white-space: normal/pre/nowrap), satır kutuları, text-align, font-size/kalınlık
   ile satır yüksekliği. Geometri dökümü kâhini (x/y/w/h) — beklenen değerler Python'da AYNI kurallardan üretilir.
3. Taşma ve düşman girdiler: çok uzun kelime, aşırı derin iç içe, dev font-size, negatif margin — kırpma/sınır + tanı;
   bulanık kapı (tohumlu, 5.000 sayfa) sonlu adımda biter.

## B. Çizim
4. Kutu ağacını Dalga 58 sınırlı yüzeylerine çiz: arka plan, kenarlık, metin (mevcut font), liste işaretçisi, bağlantı rengi
   ve alt çizgi. Reftest: aynı görünümü üreten iki farklı HTML/CSS → piksel eşit; ayrıca Python'dan üretilen beklenen görüntü.
5. Kaydırma (dikey), sayfa yüksekliği sınırı; yeniden çizim yalnız görünür bölge.

## C. Sayfa getirme
6. URL çözümleme (WHATWG alt kümesi), HTTP/1.1 GET (Content-Length ve chunked, yönlendirme en çok 5, boy sınırı), mevcut TLS
   ile HTTPS (sertifika zinciri doğrulaması ZORUNLU; doğrulanamayan sayfa açılmaz, açık hata sayfası). Content-Type/charset:
   yalnız UTF-8 ve ASCII; diğerleri açık uyarı. Kâhin: 127.0.0.1 yerel HTTP/HTTPS test sunucusu (test CA), bozuk/kötü niyetli
   yanıtlar (sonsuz chunk, dev başlık, yönlendirme döngüsü, geçersiz sertifika).
7. Masaüstünde "Okuyucu" uygulaması: adres çubuğu, geri/ileri, bağlantıya tıklama, kaydırma. Ekran görüntüsü kâhini.

## D. Teslim
8. Yeni dosyalarda `güvensiz` = 0; sınır sabitleri tek yerde. `belgeler/Tarayici_T2.md`: mimari, sınırlar, bilinen eksikler.
9. Yük taraması: değişen kapı aileleri. İki ardışık yeşil tam takım; `codex60_ilerleme.md`, `codex60_bulgular.md`; draft PR.

## Ek havuz
1. Basit tablo yerleşimi (sabit sütun genişliği dağıtımı).
2. `<img>` yerine alt metin kutusu; `<pre>`/`<code>` eş aralıklı yazı.
3. Yerleşim + çizim süresi ve bellek tepe ölçümü (büyük sentetik sayfa).
