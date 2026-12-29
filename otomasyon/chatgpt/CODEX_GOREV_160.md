# CODEX GÖREVİ 160 — Düzenleyici tanıları kendiliğinden göstersin, belge15 kâhini bugünkü pencereyi tanısın

**1.0 ölçütü: H1, H8** (H1.4 dil sunucusu, H8.5 kılavuz). Açık bulgular: C159-003, C157-007.

**Neden:** Dalga 159'dan sonra dil sunucusu, bir modül değişince onu kullanan açık dosyaların tanılarını kendiliğinden yayımlıyor. VS Code uzantısı ise bekleyen isteği olmayan dosyaya gelen yayını atıyor, bunun yerine kaydetmede öteki açık dosyaları kapatıp yeniden açıyor. Ayrıca `calistir_bm_x86_belge15` eski pencere çizimini beklediği için kırmızı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `tools/g6/`, `tests/dilkural*`, `test/dilkural129/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga160` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU tek tek, tam takım ve geniş takım yok.
**KAPSAM:** `editor/**`, `tests/lsp153/**`, `tests/lsp160/**`, `belgeler/Duzenleyici.md`, `tests/qemu/belge15_kahin.py`, `tests/qemu/dalga33_pencere_kahin.py`, `tests/drivers/mk/160-duzenleyici.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `tools/kosucu/bellek.tsv`, `docs/drivers/codex160*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/160-*.tsv`, üretilen haritalar.

1. `editor/vscode-kemgu/istemci.js`: `publishDiagnostics` her zaman işlenir. Bekleyen istek varsa ona da yanıt olur. Kapalı ya da silinmiş belgeye, eski sürüme ve bilinmeyen URI'ye gelen yayın için davranışı yaz ve sına.
2. Kaydetmede kapat/aç dolanmasını kaldır; sunucunun `save` yeteneğini kullan. Eski sunucuyla (yalnız `textDocumentSync: 2`) uzantı bozulmasın.
3. Sınama: önce eski istemcide kırmızı olduğunu göster. Doğrudan ve dolaylı tüketici, iki dosya art arda hızlı değişiklik, kaydedilmemiş komşu, sunucu çökmesi ve yeniden başlatma, 30 açık belge. Gönderilen kapatma/açma sayısı sıfır.
4. Uzantı paketi (`editor/kemgu.vsix`) depodaki yöntemle yeniden üretilir, üretim tekrarlanabilir. Kurulu paket sınaması geçer. `belgeler/Duzenleyici.md` gerçek davranışı anlatır.
5. `belge15` ve paylaştığı pencere kâhini: başlık yüksekliği, kapatma düğmesi ve renkler `drivers/ekran/pencere.kem` ile eşleşsin. Beklenen görüntü ürün çıktısından kopyalanmaz, kurallardan bağımsız çizilir. Aynı kâhini kullanan bütün kapıları listele ve koştur.
6. Bozmalar, beklenen iletiyle kırmızı: yayını atan istemci, geç gelen eski sürümü kabul eden istemci, bir piksel kaymış düğme, yanlış düğme rengi.
7. Kapı `calistir_duzenleyici160` (30 saniyeden az, QEMU yok, `test_tumu`na bağlı).
8. `codex160_ilerleme.md`, `docs/drivers/codex160_bulgular.md`. `calistir_duzenleyici160 calistir_bm_x86_belge15 calistir_lsp_test calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler lint` yeşil (`git fetch` yapma).
