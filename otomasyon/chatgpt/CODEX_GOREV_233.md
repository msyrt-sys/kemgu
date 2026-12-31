# CODEX GÖREVİ 233 — Tam takım süresi: en yavaş kapılar

**1.0 ölçütü: H7**.

**Neden:** Tam takım Spark'ta yaklaşık bir saat, HP'de birkaç saat. Her paket iki makinede de onu bekliyor; süre doğrudan geliştirme hızıdır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tools/kosucu/README.md` (varsa), `test/olcum/agirlik182.tsv`, `tools/kosucu/bellek.tsv`, LOOP.md içinde D-1703 satırı.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Hiçbir denetim zayıflatılmaz: sınanan girdi kümesi, bozma sayısı ve eşikler aynı kalır. Tam takımı koşturma, tek tek kapı ölç.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga233` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `tools/kosucu/**`, `tools/kapi/**`, `test/*_harness.sh`, `test/olcum/agirlik182.tsv`, `tests/takim233/**`, `tests/drivers/mk/233-*.mk`, `docs/drivers/codex233*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/233-*.tsv`, üretilen haritalar.

1. `test/olcum` ağırlıklarından en yavaş 30 kapıyı çıkar; her birinde süreyi derleme, açılış, bekleme ve denetim diye böl.
2. Yinelenen derlemeleri ortak üretime topla (girdi özeti anahtarlı).
3. Sabit bekleme yerine olay bekle: konuk çıktısı, dosya, çıkış.
4. Bağımsız alt sınamaları makine çekirdeğine göre koştur; bellek payı doğru yazılsın.
5. Koşucu: iç içe kapıların bellek payında kilitlenme olasılığını yapay grafiklerle sına.
6. Önce/sonra tablo ve kapı `calistir_takim233` (30 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C233-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex233_yamalar/`.

Kapanış: `docs/drivers/codex233_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex233_ilerleme.md`, envanter `docs/drivers/codex233_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_takim233 calistir_takim182 calistir_kapi_kayit calistir_uretilenler calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
