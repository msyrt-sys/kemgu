# CODEX GÖREVİ 263 — Sürüm paketi: x86_64 Linux ve disk imajları

**1.0 ölçütü: H6**.

**Neden:** Dalga 244 ARM64 Linux arşivini üretti. 1.0 için x86_64 Linux arşivi, KEMGU-OS imajları ve sürüm notu da gerekiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tools/kurulum/`, `docs/drivers/codex244_bulgular.md`, `tests/drivers/mk/143-*.mk`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Yayımlama, imzalama anahtarı ve lisans seçimi YOK. Ağdan indirme yok; çapraz üretim eldeki araçlarla. Eldekiyle yapılamayanı bulgu yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga263` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `tools/kurulum/**`, `tools/surum/**`, `belgeler/KURULUM.md`, `belgeler/surum/**`, `tests/paket263/**`, `tests/drivers/mk/263-*.mk`, `docs/drivers/codex263*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/263-*.tsv`, üretilen haritalar.

1. x86_64 Linux arşivi: çapraz üretim ve `qemu-user` varsa duman denemesi; yoksa ELF denetimi.
2. ARM64 ve x86_64 KEMGU-OS imajı: tek komut, bayt bayt yinelenebilir, SHA256 listesi.
3. İmajın QEMU'da ilk açılış denemesi ve USB'ye yazma kılavuzu (yalnız belge, aygıta yazma).
4. Sürüm notu taslağı: özellikler, sınırlar, donanım gereği; her sayı kaynağa bağlı.
5. Eksik ya da bozuk arşivi reddeden denetim.
6. Kapı `calistir_paket263` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C263-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex263_yamalar/`.

Kapanış: `docs/drivers/codex263_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex263_ilerleme.md`, envanter `docs/drivers/codex263_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_paket263 calistir_kurulum244 calistir_surum143 calistir_belge154 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
