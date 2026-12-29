# CODEX GÖREVİ 154 — Belgeler bugünü anlatsın

**1.0 ölçütü: H8** (belgeler; `belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** `belgeler/` 70'ten fazla dosya taşıyor. Bir kısmı kaldırılmış C derleyicisini, eski anahtar sözcük listesini, uygulanmamış tasarımı ya da eski komutları anlatıyor. Yeni gelen hangisinin geçerli olduğunu bilemiyor. Dil tanımı (`belgeler/dil/`), kitap ve kılavuz günceldir; ötekiler hiç toplu denetlenmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `belgeler/dil/**` (yanlış bulursan C154-xxx yaz), `belgeler/Kurulum_Paket.md`, `belgeler/Duzenleyici.md` (dalga 153'ün). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga154` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek aygıt, `~/.ssh` ve sistem ayarı yok.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU yalnız gerektiğinde tek tek, tam takım yok.
**KAPSAM:** `belgeler/**` (yukarıdakiler dışında), kök `README.md`, `docs/drivers/codex154*`, yeni `tests/belge154/**`, `tests/drivers/mk/154-belge.mk`, `tools/belge/**`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Envanter
1. Her belgenin konusu, okuru, son anlamlı değişikliği ve sınıfı: **geçerli**, **düzeltilmeli**, **tarihî**, **tekrar**. Tablo `docs/drivers/codex154_envanter.tsv`.
2. Belgedeki sınanabilir her iddiayı çıkar: komut, dosya yolu, `make` hedefi, bayrak, anahtar sözcük, tanı kodu, sayı. Makineyle denetle: yol var mı, hedef var mı, bayrak derleyicide var mı, örnek kod `--check`ten geçiyor mu (bilerek ret örnekleri işaretli).
## B. Onarım
3. Geçerli belgelerdeki yanlışları düzelt. Dil tanımıyla çelişen her cümlede dil tanımı kazanır; belge kısaltılıp tanıma bağlanır, aynı kural iki yerde anlatılmaz.
4. Tarihî belgeler silinmez: `belgeler/arsiv/` altına taşınır, ilk satıra "Tarihî belge; geçerlisi: …" yazılır, bütün bağlar güncellenir. Kaynak kodda ya da testte yolu geçen belge taşınmadan önce o kullanım bulunur; dokunma listesindeki bir dosyada geçiyorsa belge yerinde kalır, yalnız ilk satırı işaretlenir.
5. İspat ve bellek modeli belgelerinde matematiksel içeriği değiştirme. Yalnız "uygulandı mı" bilgisini, bağları ve komutları düzelt; emin olmadığın iddiayı C154-xxx yap.
6. `belgeler/README.md`: okura göre dizin (ilk kez deneyen, programcı, işletim sistemi kullanan, katkıcı, araştırmacı). Her geçerli belge tam bir yerde. Kök README bu dizine bağlanır; abartılı ya da ölçülmemiş iddia kalmaz.
## C. Kalıcı denetim
7. Kapı `calistir_belge154` (1 dakikadan az): dizinde olmayan geçerli belge, ölü yol/hedef/bayrak, geçersiz örnek, işaretsiz tarihî belge kırmızı olur. Var olan `calistir_belge_baglari` ile aynı işi ikinci kez yapma.
8. En az 10 sabotaj.
9. `codex154_ilerleme.md`, `docs/drivers/codex154_bulgular.md`. `calistir_belge154 calistir_belge_baglari calistir_kitap calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
