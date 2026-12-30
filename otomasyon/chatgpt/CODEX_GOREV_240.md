# CODEX GÖREVİ 240 — PC masaüstü kapılarının onarımı

**1.0 ölçütü: H4 / H7**.

**Neden:** Paket 119 kapı turunda dört PC masaüstü kapısı kırmızı; iki makinede de tekrarlanıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/drivers/mk/89-masaustu.mk`, `100-masaustu.mk`, `139-masa.mk`, LOOP.md içinde D-1690…D-1716 başlıkları (`grep -n`).
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Önce kökü bul, sonra düzelt. Kusur üründeyse ürünü düzelt; sınama eski davranışı bekliyorsa beklentiyi yeni davranışın ÖLÇÜLMÜŞ gerekçesiyle güncelle. Hiçbir denetimi kaldırma, eşiği gerekçesiz gevşetme; her düzeltilen kapı bozmayla hâlâ kırmızı olabilmeli. Her kapı için bulguda bir satır: kök, ürün mü sınama mı, kanıt.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/ag/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga240` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `test/kullanici/**`, `drivers/ekran/**`, `test/ornekler/kem_os_x86_kabuk.kem`, `tests/qemu/**`, `tests/drivers/**`, `tests/masa240/**`, `tests/drivers/mk/240-*.mk`, `docs/drivers/codex240*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/240-*.tsv`, üretilen haritalar.

1. `calistir_x86_akicilik89`: profil yapraklarında `masa_piksel` yok (satır içine alınmış olabilir).
2. `calistir_x86_masa100`: `terminal(c)` içinde `c.bos_cerceve() < bos` tutmuyor (çekirdek artık daha az bellek kullanıyor olabilir).
3. `calistir_masa139`: `terminal` adımında düşüyor.
4. `calistir_kilavuz`, `calistir_akis184`, `calistir_masa_eslik117`, `calistir_gunluk_masa127`: HP makinesinde düştü; yük altında (`nice` ile 12 işçi) tekrarlanıyor mu bak, sabit süre varsa olaya bağla.
5. Her düzeltilen kapıyı üç kez art arda koştur.
6. Kapı `calistir_masa240` (30 sn): düzeltilen beklentilerin birim sınaması ve bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C240-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex240_yamalar/`.

Kapanış: `docs/drivers/codex240_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex240_ilerleme.md`, envanter `docs/drivers/codex240_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_masa240 calistir_x86_akicilik89 calistir_x86_masa100 calistir_masa139 calistir_masa231 calistir_kilavuz calistir_akis184 dalga43-kilit calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
