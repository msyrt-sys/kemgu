# CODEX GÖREVİ 163 — Yer × tip × işlem matrisi: aynı iş, her yazımda aynı sonuç

**1.0 ölçütü: H3** (H3.1 geçerli programlar beklenen sonucu verir).

**Neden:** Olağan programlar doğru çalışıyor (dalga 162: 40 programda kusur yok). Kalan kusurlar seyrek birleşimlerde: aynı işlem yerelde doğru, küresel değişkende, `eşleş` ile bağlanan adda ya da başvurunun başvurusunda yanlış sonuç veriyor. Bunları tek tek aramak yerine birleşimleri makineyle üretip hepsini ölçeceğiz.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `belgeler/dil/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga163` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, en çok 3 işçi, QEMU yok, tam ve geniş takım yok. Derleyici ve üretilen her program bellek (2 GB) ve süre (10 sn) sınırıyla koşar.
**KAPSAM:** `tools/matris163/**`, `tests/matris163/**`, `tests/drivers/mk/163-matris.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `belgeler/README.md` (tek satır), `tools/kosucu/bellek.tsv`, `docs/drivers/codex163*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/163-*.tsv`, üretilen haritalar.

1. Üç eksen, tek veri dosyası:
   - **Yer:** yerel, parametre, `küresel` (güvensiz blokta), yapı alanı, iç içe alan, dizi öğesi, dizi öğesinin alanı, `&T`, `&değişken T`, `&&T` (açıkça `*` ile), `eşleş` ile bağlanan yük, iç içe desende bağlanan yük, `için` öğesi, kapanışın yakaladığı değer, kapanış parametresi, generic işlev parametresi, yöntem alıcısı, işlev dönüşü (geçici), modülden gelen işlevin dönüşü.
   - **Tip:** tam8, tam32, tam64, dtam8, dtam64, kesirli32, kesirli64, mantıksal, karakter, metin, üç alanlı yapı, `Dizi<tam64>`, `seçimlik<tam64>`, `sonuç<tam32, metin>`, yüklü çeşit, generic yapı.
   - **İşlem:** okuma, atama, alan yazma, `==` / `!=`, sıralama, aritmetik, `olarak`, işleve geçme, değerle ve başvuruyla geçme, yöntem çağırma, `eşleş` ile ayırma, diziye ekleme, kopyalayıp özgünü değiştirme, `ve`/`veya` içinde kullanma.
2. Geçerlilik ve beklenen değer yalnız `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md` kurallarından gelir (DT-… kimliğiyle), derleyicinin davranışından değil. Tanımın susup susmadığı belirsiz birleşimler "belirsiz" diye ayrı listelenir, tahmin edilmez.
3. Üretici her geçerli birleşimi yerel değişkenle yazılmış ikizinin yanına koyar; beklenen değer Python'da hesaplanır. Ayırt edici değerler kullan: tam64 için 2^33'ten büyük, metin için ayrı bellekte aynı içerik, negatif sayı, NaN olmayan kesir. Birçok birleşimi tek programda topla ama her birinin sonucu ayrı satırda basılsın; bir birleşim derlemeyi bozarsa program bölünerek suçlu bulunur.
4. Sonuç sınıfları: doğru / yanlış değer / haksız ret / kabul edilip IR'de düşen / süre ya da bellek sınırı. Her biri -O0 ve -O2.
5. Bulguları köke göre kümele (yüzlerce satır değil, birkaç kök): en küçük örnek, kural, beklenen, gelen, aynı kökten etkilenen birleşim sayısı. C163-xxx. Derleyiciyi düzeltme, kaynağında neden arama.
6. Geçersiz birleşimler (tanıma göre reddedilmesi gerekenler) ayrı tablo: reddedildi mi, beklenen tanı ailesiyle mi. Kabul edilenler bulgudur.
7. Bilinen sapmalar `tests/matris163/acik.tsv` içinde bulgu numarasıyla durur; kapı yeni sapmada DA, kapanmış ama listede kalmış sapmada DA kırmızı olur.
8. Kapı `calistir_matris163` (90 saniyeden az, sabit alt küme, `test_tumu`na bağlı) ve elle koşulan tam matris. Bozma: yanlış beklenen değer, eksik eksen, sıfır birleşim, bayat açık satırı beklenen iletiyle kırmızı.
9. `codex163_ilerleme.md`, `docs/drivers/codex163_bulgular.md` (kapsam tablosu: kaç birleşim geçerli, geçersiz, belirsiz, koşuldu). `calistir_matris163 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari lint` yeşil (`git fetch` yapma).
