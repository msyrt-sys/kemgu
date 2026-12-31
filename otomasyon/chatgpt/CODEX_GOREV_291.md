# CODEX GÖREVİ 291 — Dil turu: çalışan dersler

**1.0 ölçütü: H3**.

**Neden:** Yeni gelenin ilk saatini taşıyacak sıralı, küçük ve sınanan dersler yok; kılavuzlar başvuru biçiminde.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex280_bulgular.md`, `docs/drivers/codex269_bulgular.md`, `docs/drivers/codex266_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Türkçe düz ve kısa. Dış ağ yok. Bulunmayan özelliği anlatma; dilin hatası çıkarsa bulgu yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/codegen.kem`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga291` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `belgeler/tur/**`, `ornekler/**`, `selfhost/` içindeki araçlar (codegen.kem hariç), `tests/tur291/**`, `tests/drivers/mk/291-*.mk`, `docs/drivers/codex291*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/291-*.tsv`, üretilen haritalar.

1. Yirmi beş ders: her biri bir kavram, en çok bir ekran, çalışan örnek ve bir alıştırma.
2. Her alıştırmanın başlangıç, çözüm ve sık yapılan iki yanlışı; yanlışın iletisi derste açıklanır.
3. Sıra: her ders yalnız öncekileri kullanır (denetlenir).
4. C, Python ve Rust bilenler için birer sayfalık geçiş.
5. HTML sürümü KEMGU-OS görüntüleyicisinde açılır.
6. Kapı `calistir_tur291` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C291-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex291_yamalar/`.

Kapanış: `docs/drivers/codex291_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex291_ilerleme.md`, envanter `docs/drivers/codex291_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_tur291 calistir_ilkgun159 calistir_proje280 calistir_basvuru260 calistir_html273 calistir_belge_baglari calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
