# CODEX GÖREVİ 285 — Kullanıcı kılavuzu ve sistem içi yardım

**1.0 ölçütü: H3**.

**Neden:** Klavye, ayarlar, dosya yöneticisi, ağ araçları ve büyük belgeler değişti; kılavuz, F1 ve kabuk yardımı dalga dalga yazıldı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex252_bulgular.md`, `docs/drivers/codex259_bulgular.md`, `docs/drivers/codex278_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Türkçe düz ve kısa; bulunmayan özelliği anlatma. Her adım ve komut gerçekten koşturulur. x86 imajını 2.000 bayttan fazla büyütme.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga285` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `belgeler/**` (spesifikasyonlar hariç), `test/kullanici/**` (yalnız yardım metinleri), `tests/kilavuz285/**`, `tests/drivers/mk/285-*.mk`, `docs/drivers/codex285*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/285-*.tsv`, üretilen haritalar.

1. Kılavuz ile gerçek davranış arasındaki farkların listesi.
2. Baştan sona tek kılavuz: kurulum ortamı, ilk açılış, masaüstü, dosyalar, ağ, kabuk, sorun giderme.
3. Masaüstünde açılan sürüm; bağlantı ve arama.
4. F1, kabuk yardımı ve kılavuz aynı kaynaktan.
5. Ekran görüntüleri üretimle, tekrarlanabilir.
6. Kapı `calistir_kilavuz285` (60 sn): eskimiş kısayol ya da komut kırmızı.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C285-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex285_yamalar/`.

Kapanış: `docs/drivers/codex285_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex285_ilerleme.md`, envanter `docs/drivers/codex285_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kilavuz285 calistir_html273 calistir_kabuk259 calistir_klavye278 calistir_belge_baglari calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
