# CODEX GÖREVİ 62 — Masaüstü hedefi 25. adım: okuyucu tarayıcı T4 (tablolar, listeler, seçim/pano, sayfa kaydetme, yakınlaştırma)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Okuyucu tarayıcı
(JavaScript YOK) serisi: T0 güvenli çerçeve tamponu (Dalga 58), T1 HTML/DOM/CSS (Dalga 59, `belgeler/Tarayici_T1.md`),
T2 yerleşim/çizim/HTTP + "Okuyucu" uygulaması (Dalga 60, `belgeler/Tarayici_T2.md`), T3 stil kaynakları, formlar, resimler,
çerezler, bul, yer imleri (Dalga 61, `belgeler/Tarayici_T3.md`).
Bu dalga T4: gerçek sayfalarda en sık görülen ama okuyucunun düz akışa çevirdiği yapılar ve günlük kullanım işlevleri.
Ağdan gelen her bayt düşman kabul edilir: yeni dosyalarda `güvensiz` = 0 (envanter kapısına sıfır tavanla kayıt), her
boy/derinlik/sayı sınırlı. Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 62 dakikada ilerlemezse
`codex62_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal, dalga 61 dalının (`681a5f59ff4d73ca99842c67709c1f7b043a3737`) üstünde başlar; dalga 61 PR'ı henüz main'e birleşmemiş olabilir —
bu BEKLENEN durumdur (dalgalar üst üste bindiriliyor). Teslimden (son tam takımdan) önce `git merge origin/main` yap;
rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex62_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-61 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex62_bulgular.md`'ye **C62-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex62_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga62` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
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
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga62`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Tablolar ve listeler (ÖNCE BU)
1. `<table>/<tr>/<td>/<th>/<caption>`: iki geçişli sütun genişliği (en küçük/tercih edilen içerik genişliği, sınırlı sütun ve
   satır sayısı), `colspan`/`rowspan` (sınırlı, çakışan hücre → tanılı düz akış), kenarlık ve başlık hücresi kalın çizimi.
   Sınır aşımında tablo düz akışa düşer ve görünür tanı satırı basılır. Ekran görüntüsü kâhini + 5000 girdilik fuzz.
2. İç içe tablolar (derinlik sınırı), görünür bölge dışı satırları planda atlama (T3 geniş sayfa yolu ile aynı ilke).
3. Listeler: `<ol>` numaralandırma (`start`, `reversed`, `type=1/a/A/i/I` — Roma rakamı sınırlı), `<ul>` iç içe imler,
   `<dl>/<dt>/<dd>` girinti. Türkçe metinli liste örneği.
4. `<pre>`/`<code>`: boşluk korunur, sekme 8'e açılır, satır kaydırma yok + yatay kaydırma (T3 yolu); `white-space` alt kümesi.
5. `display: none | block | inline | inline-block | list-item | table*` alt kümesi; bilinmeyen değer → varsayılan + tanı.

## B. Seçim, pano ve sayfa kaydetme
6. Fare ve klavye (Shift+ok) ile metin seçimi; seçili bölge vurgusu; Ctrl+C ile KEMGU masaüstü panosuna (varsa mevcut pano
   API'si; yoksa sınırlı tek-girdili pano modülü) UTF-8 metin. Türkçe karakter sınırında bölünmeme testi.
7. "Sayfayı kaydet": görünen belgeyi düz metin (`.txt`) ve kaynak HTML (`.html`) olarak kullanıcı dizinine yazma; ad
   temizleme (yol ayırıcı, `..`, denetim karakteri reddi), boy sınırı, var olan dosyanın üstüne yazmadan önce onay satırı.
8. Bağlantı hedefini panoya kopyalama ve bağlantıyı "yeni sekmede aç" (sekme yoksa: geçmişe ekleyerek aç) — belgelenir.

## C. Yakınlaştırma ve okunabilirlik
9. Ctrl+= / Ctrl+- / Ctrl+0: tamsayı ölçekli (1×, 2×, 3×) PSF çizimi; yerleşim yeniden hesaplanır, kaydırma konumu
   belgedeki aynı düğüme bağlanır. Ekran görüntüsü kâhini her ölçek için.
10. "Okuma kipi": gezinme/kenar çubuğu öğelerini (`<nav>`, `<aside>`, `<footer>`) gizleyen, sabit genişlikli sütuna
    yerleştiren basit kip; açık/kapalı durumu sayfa başına geçmişte korunur.

**→ 10. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## D. Sağlamlık ve başarım
11. Büyük belge başarımı: 1 MiB HTML / 20.000 düğüm sentetik sayfada ayrıştırma + yerleşim + ilk çizim süresi ve tepe
    bellek ölçümü; bütçe kapısı (`butce.kem`/`sinir.kem` tek yer). Kötü durum (derin iç içe tablo, çok uzun kelime).
12. Bozuk HTML kurtarma: kapanmamış tablo/liste etiketleri, yanlış iç içe `<td>` — T1 ağaç kurucusuyla tutarlı, tanılı.
13. Karakter kümesi: `<meta charset>` ve HTTP `Content-Type` charset: UTF-8 ve ISO-8859-9 (Türkçe) → iç UTF-8; bilinmeyen
    kodlama → görünür tanı + bayt-güvenli gösterim. Geçersiz UTF-8 dizisi U+FFFD.
14. HTTP yönlendirme zinciri sınırı, `Location` göreli çözüm, https→http düşürme reddi (T2/T3 ile tutarlı); yerel sunucu.
15. Erişilebilirlik: klavye ile bağlantılar arasında Tab gezinmesi, odak çerçevesi, Enter ile izleme; `alt` metni okuma.

## E. Teslim
16. Yeni dosyalarda `güvensiz` = 0; sınır sabitleri tek yerde. `belgeler/Tarayici_T4.md`: mimari, sınırlar, güvenlik
    kararları (kaydetme adı temizleme, pano, kodlama), bilinen eksikler. Kullanıcı kılavuzu ve yardım güncel.
17. Yük taraması: değişen kapı aileleri. `git merge origin/main` → `## Son tam takım` (yeşil);
    `codex62_ilerleme.md`, `codex62_bulgular.md`; draft PR.

## Ek havuz
1. Basit CSS `float: left|right` (resim yanında metin akışı) — sınırlı, tanılı.
2. Okuyucu geçmişinde "son ziyaret edilenler" listesi ve sayfa içi bul ile seçim arasında geçiş.
3. `<details>/<summary>` aç/kapa (yalnız klavye/fare; betik yok).
