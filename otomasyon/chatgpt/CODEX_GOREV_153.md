# CODEX GÖREVİ 153 — Düzenleyicide KEMGU yazmak

**1.0 ölçütü: H8** (belgeler ve kurulum; `belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Sürüm paketi (dalga 143, `tools/surum/`) derleyiciyi, kütüphaneyi ve kitabı taşıyor ama düzenleyici desteğini taşımıyor. `editor/vscode-kemgu` yalnız renklendirme yapıyor; derleyicide çalışan dil sunucusuna (`--lsp`, tanı, ad değiştirme, artımlı düzenleme; `docs/drivers/codex79_lsp.md`, `test/lsp_korpus`) bağlanan bir istemci yok. Kullanıcı hatayı ancak komut satırında görüyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Sunucu kusuru bulursan C153-xxx yaz. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga153` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**İNDİRME YOK:** npm, VS Code, eklenti ya da paket indirme; ağdan hiçbir şey alma. İstemci bağımlılıksız yazılmalı (yalnız düzenleyicinin verdiği `vscode` arayüzü ve `node` çekirdek modülleri). Makinede `node` yoksa testleri sahte `vscode` arayüzüyle yazıp koşulabilir parçayı Python ile sına ve bunu açıkça yaz; var olan bir düzenleyiciyi kullanıcının ayarlarıyla AÇMA, ayar klasörlerine dokunma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `editor/**`, `tools/surum/**`, `tests/editor/**`, `tests/surum143/**`, yeni `tests/lsp153/**` ve `tests/drivers/mk/153-editor.mk`, `belgeler/Kurulum_Paket.md`, yeni `belgeler/Duzenleyici.md`, `docs/drivers/codex153*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Sunucu gerçekten neyi yapıyor
1. `build/kemgu --lsp` ile ham oturum kur (Content-Length çerçevesi). Hangi istekler var: tanı, tamamlama, üzerine gelme, tanıma git, ad değiştirme, belge simgeleri, biçimlendirme? Tablo çıkar; ilan edilen yetenek ile gerçek yanıt aynı mı?
2. Gerçek düzenleme oturumu: 500 tuşluk artımlı değişiklik, Türkçe harf ve emoji konumları (UTF-16), geri alma, dosya yeniden açma, komşu modül değişikliği, bozuk ara durumlar. Her adımda tanılar `--check` ile aynı mı? Gecikme ve bellek eğimi.
3. Bozuk istek, yarım çerçeve, bilinmeyen yöntem, kapanış sırası: sunucu ne düşer ne asılı kalır.
## B. İstemci
4. `editor/vscode-kemgu` içine küçük, bağımlılıksız istemci: sunucuyu başlat, durdur, düşerse sınırlı yeniden başlat; tanı, tanıma git, ad değiştirme (sunucuda varsa). Derleyici yolu ayarı ve bulunmadığında tek satırlık anlaşılır ileti.
5. Komutlar: bu dosyayı denetle, bu dosyayı çalıştır (sürüm paketindeki `kemgu calistir`).
6. Renklendirme, ayraç, yorum ve girinti kuralları `belgeler/dil/anahtar.md` ve `gramer.md` ile aynı olsun; anahtar sözcük listesi elle değil üretilerek gelsin.
## C. Paket
7. `.vsix` dosyasını (zip) araç indirmeden, bayt bayt tekrarlanabilir üret; sürüm paketine ekle. Kurulumunu ve öteki düzenleyicilerde (Vim, Emacs, Helix) `--lsp` ayarını `belgeler/Duzenleyici.md` ile anlat; denenmeyen düzenleyiciyi "denenmedi" diye yaz.
8. Kılavuzdaki her komut bir denemeyle koşsun.
## D. Kanıt ve teslim
9. En az 12 sabotaj: yanlış konum, düşen tanı, asılı kapanış, bayat tanı, eksik anahtar sözcük, bozuk paket.
10. Kapı `calistir_editor153` (2 dakikadan az). `codex153_ilerleme.md`, `docs/drivers/codex153_bulgular.md`. `calistir_editor153 calistir_editor_gramer calistir_surum143 calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
