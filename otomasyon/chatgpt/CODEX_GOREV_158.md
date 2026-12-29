# CODEX GÖREVİ 158 — Bozma sınamaları bayatlamasın, geniş takım unutulmasın

**1.0 ölçütü: H1** (H1.6 "Tek derleyiciyle bütün takımlar"; `tools/kabul/olcut.tsv`). Açık maddeler: G190, G191, G302 (`LOOP.md`).

**Neden:** 29.12'de geniş sürücü takımı (`test_surucu_genis`) haftalar sonra koştu ve iki bozma sınaması kırmızı çıktı: `sabotaj107` ile `sabotaj100`. Ürün doğruydu. Sınamalar, kaynakta artık bulunmayan bir satırı bozmaya çalışıyordu (`a.x<h.menu_sol+144` → `MENU_GEN`). Bunu öğrenmek için QEMU açılışı gerekti. Kalıbın kaynakta tam bir kez bulunduğu saniyeler içinde, QEMU olmadan denetlenebilir. Ters yönü daha kötüdür: uygulanmayan bozma "yakalandı" sayılırsa kapı boşuna yeşildir.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/` (üretilen haritalar dışında), `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `tools/kabul/`, `tools/g6/`, `.github/`. Derleyici bozmaları (`tests/sabotaj_*` içinde `selfhost/` kaynağını bozanlar) sayıma girer ama içeriği değişmez. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga158` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, QEMU tek tek, tam takım ve geniş takım yok.
**KAPSAM:** `tools/sabotaj/**`, `tests/sabotaj158/**`, `tests/qemu/*sabotaj*`, `tests/drivers/**/*sabotaj*`, bozma kalıbı taşıyan sınama dosyalarının yalnız o satırları, `tests/drivers/mk/158-sabotaj.mk`, `tests/drivers/mk/110-mk-takim.mk` (tek satır), `tests/kitap*/` ve `test/` altındaki `test_tani_sikligi` kaynağı (G302), `tools/kosucu/bellek.tsv`, `docs/drivers/codex158*`, `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/158-*.tsv`, üretilen haritalar.

1. Envanter: kaynağı metinle değiştiren her sınama (python `degistir`/`degis`/`replace`, kabuk betikleri, make tarifleri). Dosya, hedef kaynak, kalıp, beklenen adet, hangi kapı, tam takımda mı geniş takımda mı, uygulandığını kendisi sayıyor mu. `docs/drivers/codex158_envanter.tsv`.
2. Statik denetleyici: her kalıp hedef kaynakta beklenen adette bulunur ve yeni metin eskisinden farklıdır. Kalıp çalışma anında kuruluyorsa o sınama kalıplarını listeleyen tek ortak arabirimi kullanır; ikinci bir elle liste tutma. Denetleyicinin çözemediği yer sessiz atlanmaz, gerekçesiyle sayılır.
3. Bugün bayat olanları onar. Hedef davranış kaynaktan gerçekten kalktıysa yeni kaynakta aynı kusuru üreten kalıbı bul; yoksa C158-xxx yaz, sınamayı silme.
4. "Yakalandı" kararı: bozmanın beklenen NEDENLE yakalandığını sınamayan yerler (yalnız "çıkış kodu sıfır değil"). Her birine beklenen ileti ekle.
5. Kapı `calistir_sabotaj158` (30 saniyeden az, QEMU yok, `test_tumu`na bağlı). Kendi sınaması: silinen kalıp, iki kez bulunan kalıp, aynı metne çevirme, yanlış hedef dosya, boş liste, okunamayan kaynak.
6. Geniş takım (G190, G191): `test_surucu_genis` hedeflerinin tam listesi; hangileri tam takımda da var, hangisinin hangi ürün parçasını sınadığı, her birinin tek başına süresi ve tepe belleği (QEMU'lular tek tek; toplam 2 saati aşarsa en uzunları "ölçülmedi" yaz). Hangileri tam takıma girebilir, hangileri yalnız geniş kalmalı: gerekçeli öneri. Tam takıma alma kararını sen verme.
7. Son geniş takım koşusunun yaşını söyleyen küçük araç: depo içi kayıt dosyası (commit, tarih, sonuç) ve "kayıttan beri sürücü/masaüstü kaynağı değişti" uyarısı. Kayıt dosyasına ölçülmemiş satır yazma.
8. G302: `test_tani_sikligi` 15 kodun ilk 20'de olmasını ister; korpusa örnek eklemek kapıyı düşürüyor. Sınamanın korumak istediği şeyi yaz, korpus büyümesine dayanıklı ölçüte çevir, eski kusuru hâlâ yakaladığını göster.
9. `codex158_ilerleme.md`, `docs/drivers/codex158_bulgular.md`. `calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler lint` yeşil (`git fetch` yapma).
