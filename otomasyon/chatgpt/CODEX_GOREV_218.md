# CODEX GÖREVİ 218 — Masaüstü akıcı olsun: kare süresi, çizim, yazı, kaydırma ve altı uygulama

**1.0 ölçütü: H5 / H6**.

**Neden:** Hedef, her karede 60 Hz bütçesinin (16,6 ms) çok altında kalmak. Bugün hangi işin kaç komut tuttuğu masaüstünde toplu olarak bilinmiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/KEMGU_1.0_Hedefi.md` H6, `tests/qemu/cizim135.py`, `docs/drivers/codex135*`, `docs/drivers/codex174_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

`masaustu.kem`in `güvensiz` blok sayısı (84) ARTMAZ; ortak parçayı `test/kullanici/parcalar/` altına taşıyabilirsin.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/blok/`, `drivers/disk/`, `drivers/ag/`, `runtime/mimari/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga218` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `test/kullanici/**`, `drivers/ekran/**`, `tests/masa218/**`, `tests/qemu/cizim*.py` (yeni satır), `tests/drivers/mk/218-*.mk`, `docs/drivers/codex218*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/218-*.tsv`, üretilen haritalar.

1. Ölçüm (ARM64 ve x86_64 konuk, komut sayısı): boşta kare, pencere sürükleme, yazı yazma, uzun belge kaydırma, dosya listesinde 1000 giriş, resim açma, uygulama açılışı; kopyalanan ve ekrana yazılan bayt.
2. Yalnız değişen dikdörtgenler çizilsin ve ekrana gitsin; örtülen pencere çizilmesin; boşta kare SIFIR çizim.
3. Dikdörtgen doldurma, kopya, saydam karıştırma: geniş yol (var olan dil araçlarıyla). Sonuç piksel piksel eski yolla aynı, en az 100 bin rastgele durumda.
4. Yazı: harf önbelleği (bellek tavanı yazılı), satır ölçümü önbelleği; kaydırmada var olan satırlar taşınsın.
5. Altı uygulamanın kullanım eksikleri: klavye ile tam gezinme, seçme/kopyalama/yapıştırma, geri alma, hata iletileri; H6 maddeleriyle eşleştir.
6. Kapı `calistir_masa218` (60 sn'den kısa): komut tavanları, piksel eşliği, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C218-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex218_yamalar/`.

Kapanış: `docs/drivers/codex218_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex218_ilerleme.md`, envanter `docs/drivers/codex218_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_masa_eslik117 calistir_arm_masa103 calistir_uyg192 calistir_x86_bozuk_dosya calistir_sabotaj158 calistir_uretken calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
