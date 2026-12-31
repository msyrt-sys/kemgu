# CODEX GÖREVİ 279 — Açılış süresi, ikinci tur

**1.0 ölçütü: H5**.

**Neden:** Açılıştan kabuğa ve masaüstüne geçen süre son hız dalgalarından sonra yeniden dökülmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex223_bulgular.md`, `docs/drivers/codex253_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Açılış güvenlik denetimleri ve aygıt sınamaları kalkmaz. Aygıt bekleme süreleri gerçek donanım belgesindeki en az sürenin altına inmez.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga279` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `runtime/mimari/**`, `runtime/*.kem` (yasaklı ikisi hariç), `drivers/**`, `boot/**`, `test/ornekler/kem_os*`, `tests/acilis279/**`, `tests/acilis223/**`, `tests/drivers/mk/279-*.mk`, `docs/drivers/codex279*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/279-*.tsv`, üretilen haritalar.

1. İki mimaride evre evre konuk komutu ve bekleme.
2. Sabit beklemeler: hangisi olayla değiştirilebilir.
3. Birbirinden bağımsız aygıt kurulumları.
4. Aygıt yokken geçen süre.
5. İmaj boyutu ve çözme maliyeti.
6. Kapı `calistir_acilis279` (60 sn): konuk komutu tavanı.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C279-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex279_yamalar/`.

Kapanış: `docs/drivers/codex279_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex279_ilerleme.md`, envanter `docs/drivers/codex279_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_acilis279 calistir_acilis223 calistir_kem_os_arm calistir_x86_masa100 calistir_x86_akicilik89 calistir_x86ilkel253 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
