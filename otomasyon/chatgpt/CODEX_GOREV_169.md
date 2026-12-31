# CODEX GÖREVİ 169 — 116'nın yeni kuralları kitapta ve sürüm notunda doğru anlatılıyor mu

**1.0 ölçütü: H2, H8 (belge).** Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` "ÖLÇÜM ARACI KONTROL LİSTESİ". İleti ve anlatım dili `docs/drivers/codex136/kural.md`.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**Neden:** 116. paket `6e5d5c0c2`den bu yana derleyicide yaklaşık yüz düzeltme yaptı. Bir bölümü önceden kabul edilen programları reddediyor. Kullanıcı bunu kitaptan ya da sürüm notundan öğrenebilmeli; kitaptaki örnekler de yeni kurallarla geçerli kalmalı.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `test/kullanici/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md` (yalnız okunur), `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `belgeler/dil/` (tanım cümlesi değiştirme; eksik ya da yanlış cümleyi C169-xxx olarak öner). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga169` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yok, tam ve geniş takım yok.
**KAPSAM:** `belgeler/kitap/**`, `belgeler/Surum_Notlari_1.0.md`, `ornekler/**` (yalnız kırılan örnek), `tests/kural169/**`, `tests/drivers/mk/169-*.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `docs/drivers/codex169*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/169-*.tsv`, üretilen haritalar.

1. Liste: `git diff 6e5d5c0c2..HEAD -- LOOP.md` içindeki D-14xx ve D-15xx kayıtları. Her kayıt için: davranış değişti mi (önce kabul/şimdi ret, önce yanlış değer/şimdi doğru, yalnız ileti, yalnız hız), kod, örnek dosya. İki derleyiciyi ölç: önceki `/home/msyrt/Desktop/kc125/build/codegen` (yalnız koştur), şimdiki `build/codegen`. Kayıt metnine güvenme, programı koştur. `docs/drivers/codex169_kurallar.tsv`.
2. "Önce kabul, şimdi ret" olan her kural için: kullanıcı ne yazıyordu, neden tehlikeliydi, şimdi ne yazmalı. Önerilen yazım derlenip doğru sonucu vermeli (sınanır).
3. Kitap: her kuralın yeri var mı, cümle hâlâ doğru mu, bölümdeki ve tanı dizinindeki örnek o kodu gerçekten veriyor mu? Eksikleri okurun arayacağı bölüme yaz; her kurala ayrı sayfa açma, kural numarası (D-xxxx) kullanıcı metnine girmez.
4. Sürüm notu: yalnız davranışı değişenler, etki sırasıyla (reddedilen yazımlar, düzelen sonuçlar, bilinen sınırlar). Kısa; her ret için önce/sonra kod parçası. `sabitsüre` 64 bitten 8 bite daraltmanın artık E004 olması ve özellik sınırı üzerinden gelen ölçülü G006 retleri mutlaka yer alsın.
5. Kapı: kitaptaki ve sürüm notundaki her yeni örnek derlenir; "şimdi ret" örnekleri beklenen kodu, "şimdi yaz" örnekleri beklenen çıktıyı verir. 10 saniyenin altında.
6. Bozma: yanlış kod, derlenmeyen öneri, sürüm notunda olmayan ret kuralı beklenen iletiyle kırmızı.
7. Belge ile davranış çelişirse belgeyi davranışa uydurmadan önce hangisinin doğru olduğunu dil tanımından göster; tanım susuyorsa C169-xxx.
8. `codex169_ilerleme.md`, `docs/drivers/codex169_bulgular.md`. `calistir_kitap calistir_dilkural129 calistir_belge154 calistir_belge_baglari calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi lint` yeşil (adı farklı olan kapıyı `make -qp` ile bul; `git fetch` yapma).
