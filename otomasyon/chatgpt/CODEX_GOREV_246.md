# CODEX GÖREVİ 246 — Kitaplık, altıncı tur: kalan 35 iş

**1.0 ölçütü: H0**.

**Neden:** 90 ölçümün 55'inde C'nin en az %3 önündeyiz. Kalan 35 işin çoğu ayırma, sayı dönüşümü ve küçük girdi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex237_bulgular.md` ve ölçüm tablosu, `docs/drivers/codex237_yamalar/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Bu dalgada `stdlib/` değişebilir (`stdlib/kripto/` hariç). Genel adlar, sonuçlar, panikler ve sınır denetimleri aynı; yeni `güvensiz` blok yok. 237'de geri alınan adayları yeniden deneme.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`, `stdlib/kripto/**`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga246` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `stdlib/**`, `tests/kit246/**`, `tests/hiz195/**`, `tests/kit237/**`, `tests/drivers/mk/246-*.mk`, `docs/drivers/codex246*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/246-*.tsv`, üretilen haritalar.

1. 35 satırı kökene göre sırala; C karşılığının ne yapıp bizim ne yapmadığımızı makine kodundan yaz.
2. Sayı dönüşümü (tam ve kesirli, iki yön).
3. Tablo ve küme: ekleme, büyütme, gezinme.
4. Küçük girdilerde sabit maliyet.
5. Eski/yeni eşlik: her değişen işlevde 100 bin rastgele girdi ve uç değerler.
6. Kapı `calistir_kit246` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C246-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex246_yamalar/`.

Kapanış: `docs/drivers/codex246_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex246_ilerleme.md`, envanter `docs/drivers/codex246_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kit246 calistir_kit237 calistir_hiz195 calistir_lig198 calistir_altin_cikti calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
