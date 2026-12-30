# CODEX GÖREVİ 239 — Dil tanımı ile derleyici: bölüm bölüm uygunluk

**1.0 ölçütü: H2 / H8**.

**Neden:** 1.0 için dil tanımının her cümlesi sınanmış olmalı. Bugün hangi maddenin örneği yok bilinmiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/` içindeki dil tanımının içindekiler tablosu, `tools/belge/dil_uret.py`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Tanım ile davranış ayrışırsa hangisinin doğru olduğuna sen karar verme: bulgu yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga239` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `tests/uygunluk239/**`, `belgeler/` içinde yalnız dil tanımına madde numarası ekleme, `tests/drivers/mk/239-*.mk`, `docs/drivers/codex239*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/239-*.tsv`, üretilen haritalar.

1. Her normatif cümleye değişmez bir madde numarası.
2. Her madde için kabul örneği ve ret örneği; ret örneğinde beklenen kod.
3. Çalışma zamanı davranışı olan maddede bağımsız kâhinle sonuç.
4. Madde → örnek → sonuç tablosu; örneksiz madde kapıyı düşürür.
5. Ayrışma listesi: tanım, davranış, en küçük örnek, öneri.
6. Kapı `calistir_uygunluk239` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C239-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex239_yamalar/`.

Kapanış: `docs/drivers/codex239_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex239_ilerleme.md`, envanter `docs/drivers/codex239_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_uygunluk239 calistir_dil_tanimi calistir_belge154 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
