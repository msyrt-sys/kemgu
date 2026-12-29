# CODEX GÖREVİ 167 — Geniş takımın kalanı: 115'ten beri bütünüyle koşmamış hedefler

**1.0 ölçütü: H1.6, H6.4** (bütün takımlar birlikte yeşil, uygulama çizimleri).

**Neden:** `1ef505b1e` masaüstü yerleşimini değiştirdi ve geniş takım (`test_surucu_genis`) o günden beri ilk kez dış koşucuda bütünüyle koştu: 50'den fazla kırmızı. Dalga 164 bunların 13'ünü onardı (158'in ölçebildikleri); kalanı hiç bakılmadı. Kırmızı listesi ve son satırları `~/k116g_kirmizi.txt`, tam günlük `~/k116g_ara.log` (ikisi de yalnız okunur).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". `docs/drivers/codex164_bulgular.md`yi oku; aynı yöntemi sürdür.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `editor/`, `belgeler/dil/`, `test/kullanici/**` (dalga 166 orada çalışıyor; ürün kusuru bulursan yaz, düzeltmeyi `build/` altındaki kopyada doğrula), `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga167` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU, tam, geniş ve uzun dayanıklılık takımı yok; yalnız listedeki hedefler ve onardığın dosyayı kullanan öteki hedefler.
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `tools/kosucu/**`, `tests/drivers/mk/167-*.mk`, `docs/drivers/codex167*`, `docs/drivers/codex164_konumlar.tsv`, `docs/drivers/codex158_envanter.tsv` (yalnız `tools/sabotaj/denetle.py --yaz` ile), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/167-*.tsv`, üretilen haritalar.

1. Listedeki her hedefi sınıfla: bayat ekran konumu / test aracı kırık (içe aktarma, bilinmeyen senaryo adı) / konakta eksik araç / süre sınırı / ürün kusuru. Hüküm için kanıt göster; "herhâlde konum" yeterli değil.
2. Bayat konumlar: `gorunum139` modelinden hesapla, kareden kopyalama. Aynı yardımcıyı kullanan bütün hedefleri tek yerden onar.
3. `tests/drivers/**` altından `gorunum139` içe aktarması modülü bulamıyor (`dalga41_guncel_qemu.py`): yolu açıkça kur; aynı eksiği taşıyan bütün betikleri bul. İçe aktarılabilirliği QEMU'suz ölçen hızlı bir denetim ekle (her senaryo betiği yüklenebiliyor, her make hedefinin senaryo adı tanınıyor).
4. Eksik araç (`keytool`, `/usr/share/qemu-efi-aarch64/QEMU_EFI.fd` gibi): hedef ne eksik olduğunu söyleyip açıkça ATLANDI yazsın, bilinen öteki yolları da denesin (`AAVMF_CODE.fd`). Araç varken atlama yasak; `KEMGU_TAM_TAKIM` altında atlamalar sayılır ve özetlenir.
5. Süre sınırları: sınırı büyütmeden önce ne beklendiğini ve gerçek süreyi ölç. TCG ile KVM farkını ayrı yaz.
6. Onarılan her sınamanın sonraki adımları ilk kez koşacak: hedef baştan sona geçene kadar sürdür. Gerçek ürün kusuru çıkarsa (C167-xxx) en küçük tekrar yolu, beklenen, gelen, düzeltilmiş kopyada sonuç.
7. Kalıcı çözüm: yerleşim modelini değiştiren bir commit geniş takımı koşmadan geçemesin. `tools/kapi` seçicisine dokunmadan, modelin ve masaüstü yerleşim işlevlerinin karmasını son geniş koşum kaydına bağlayan ucuz bir uyarı öner ve `tools/sabotaj/yas.py` yaş kaydının yanına ekle.
8. Bozma: içe aktarılamayan betik, tanınmayan senaryo, yanlış konum, sessiz atlama beklenen iletiyle kırmızı.
9. Yeni belge sayfası eklersen envanter satırını (`docs/drivers/codex167_belgeler.tsv`) da ekle. `codex167_ilerleme.md`, `docs/drivers/codex167_bulgular.md` (her hedefin önce/sonra rc'si ve sınıfı). `calistir_yerlesim164 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 lint` yeşil (`git fetch` yapma).
