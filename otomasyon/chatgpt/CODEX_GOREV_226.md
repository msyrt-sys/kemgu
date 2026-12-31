# CODEX GÖREVİ 226 — Kitaplık ikinci tur ve çok çekirdek açıkları

**1.0 ölçütü: H0 / H2**.

**Neden:** Dalga 215 sonrası 90 ölçümün 47'sinde C geçildi, sekizinde gerileme var. Dalga 216'nın dört açık bulgusu duruyor (C216-001…004).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex215_bulgular.md`, `docs/drivers/codex216_bulgular.md`, `tests/lig215/`, `tests/paralel216/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**KİTAPLIK İZNİ:** `stdlib/**` (`kripto/**` hariç). Genel ad, imza, sonuç, ileti ve panik davranışı aynı. `güvensiz` ekleme. `vektor_tablo` kullanma.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga226` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `stdlib/**`, `test/stdlib/**`, `tests/stdlib/**`, `tests/lig215/**`, `tests/paralel216/**`, `tests/lig226/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/**` (araçla), `belgeler/paralel*`, `test/altin/` (yalnız araçla), `tests/drivers/mk/226-*.mk`, `docs/drivers/codex226*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/226-*.tsv`, üretilen haritalar.

1. Sekiz gerilemeyi gider ya da eski gövdeye dön.
2. C'nin gerisinde kalan 43 ölçüm: en büyük on fark için kök neden ve düzeltme; derleyicinin yapması gereken varsa C226-NNN ve tavanı.
3. Paralel kitaplığı sıralama, eşlem, sözcük sayma ve JSON satırları için kullanıma hazır yap; C + OpenMP ile kıyas.
4. C216 bulguları: kitaplıkta çözülebilenler; dil desteği gerekenler için öneri ve kazanç.
5. Kullanım sayfasını `belgeler/paralel_programlama.md` olarak yaz, örnekleri koşan sınamayla.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C226-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex226_yamalar/`.

Kapanış: `docs/drivers/codex226_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex226_ilerleme.md`, envanter `docs/drivers/codex226_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lig206 calistir_lig215 calistir_hiz180 calistir_hiz176 calistir_kanal_omru calistir_altin_cikti calistir_altin_sonuc calistir_belge154 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
