# CODEX GÖREVİ 92 — 1.0 belgeleri: kurulum, kullanıcı kılavuzu, sürüm notları; hepsi yazıldığı gibi denenmiş

**1.0 ölçütü: H8** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex92_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex92_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `origin/entegre/86-90`. Teslimden önce `git merge origin/main`; rebase YOK.

**DOKUNMA:** `selfhost/`, `tohum/`, `runtime/`, `stdlib/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`, `tools/altin/`,
`tools/derleme/`, `tools/tohum/`, `belgeler/dil/KEMGU_Dil_Tanimi_1.0.md`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Yazılım kusurunu DÜZELTME: **C92-xxx** kaydı.

**KAPSAM:** `README.md`, `belgeler/kurulum/**`, `belgeler/kullanici/**`, `belgeler/kitap/**`, `belgeler/surum/**`, `boot/{kilavuz,masa_yardim,kabuk_yardim}.dat`,
`tests/belge/**`, `tools/belge/**`, `tests/drivers/mk/92-*.mk`, `docs/drivers/codex92_*`, `test/kapi_haritasi.d/**`, `tools/kapi/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

## Üslup
Okur Türkçe bilen, bu depoyu hiç görmemiş bir programcı ya da meraklı kullanıcı. Kısa cümle; önce ne yapacağı, sonra ne göreceği, en son neden. Dalga/karar
numarası, iç ad ve övgü yok. Ölçülmemiş hiçbir iddia yok; bilinen eksik açıkça yazılır.

## A. Depoya giriş
1. `README.md`: KEMGU nedir (dil + işletim sistemi), beş satırlık örnek, on dakikada ilk program, nereye gidilir. Bugünkü metindeki bayat her iddia ölçülüp düzeltilir.
## B. Kurulum
2. `belgeler/kurulum/`: Linux x86_64, Linux ARM64, Windows (MSYS2). Paketler, `make`, ilk derleme, dil sunucusu ve düzenleyici ayarı, sık hatalar.
3. Belgedeki komutlar bir kapıda **belgeden okunarak** temiz bir kopyada koşar (var olan `kurulum.py` düzenini kullan); belgede değişen komut kapıya kendiliğinden yansır.
   Paket kurulumu koşulmaz, paket adları CI tanımıyla karşılaştırılır.
4. İşletim sistemini deneme: imajı kur, QEMU'da aç (x86_64 ve ARM64), masaüstüne geç, kapat. Beklenen ilk ekran görüntüsü metinle anlatılır; komutlar yine belgeden koşar.
   Gerçek bilgisayara kurulum bölümü: USB hazırlama ve ağdan açılış. Kullanıcının disklerine yazabilecek her komut kutu içinde uyarı taşır, kapıda ASLA koşmaz.
## C. Kullanıcı kılavuzu
5. `belgeler/kullanici/`: kabuk (her komut: ne yapar, örnek, çıktısı), dosyalar ve diskler, ağ, masaüstü ve uygulamalar, klavye kısayolları, ayarlar, sorun giderme.
   Komut ve kısayol listesi kaynaktan ÜRETİLİR; kabukta olup kılavuzda olmayan komut kapıda kırmızıdır.
6. Her kabuk örneği QEMU'da tek oturumda koşar ve belgedeki çıktıyla karşılaştırılır (değişken bölümler açıkça işaretli).
7. İşletim sistemi içindeki yardım metinleri aynı kaynaktan türetilir; ikisi ayrışırsa kapı kırmızı.
## D. Sürüm notları ve bağlar
8. `belgeler/surum/1.0.md` taslağı: neler var, neler yok, bilinen sınırlar, uyumluluk sözü (dil tanımı neyi donduruyor), desteklenen ortamlar. Kaynak: dil tanımı,
   1.0 hedefi, ölçülen kapılar.
9. `belgeler/` içindeki bütün iç bağlantılar ve anılan dosya/hedef/komut adları denetlenir; ölü olan düzeltilir. Tarihî tasarım belgeleri "tarihî" diye işaretlenir, silinmez.
10. Üç bölümü ilk kez okuyan biri gibi baştan uygula (yalnız belgedekileri yaparak) ve takıldığın her yeri düzelt; günlüğünü ilerleme notuna koy.
## E. Teslim
11. `git merge origin/main` → `docs/drivers/codex92_ilerleme.md`, `docs/drivers/codex92_bulgular.md`; draft PR.

## Ek havuz (yalnız 1–11 bittiyse)
1. Kılavuzun kısa bir İngilizce özeti (`belgeler/en/`): README, kurulum, dil turu. 2. Dil kitabının ilk üç bölümünü yeni okur gözüyle yeniden düzenle.
