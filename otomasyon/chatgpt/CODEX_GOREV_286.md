# CODEX GÖREVİ 286 — Kitaplık hızı: günlük işlevler

**1.0 ölçütü: H1**.

**Neden:** 34 işlik tablo döngüleri ölçüyor. Gerçek programların zamanı metin, JSON, sıralama, eşlem ve dosya işlevlerinde geçiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex266_bulgular.md`, `docs/drivers/codex265_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**STDLIB İZNİ:** `stdlib/**` (kripto hariç) değiştirilebilir; imzalar ve gözlenen davranış aynı kalır. Denetimsiz erişim ve `güvensiz` blok eklenmez.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga286` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `stdlib/**` (kripto hariç), `kütüphane/**`, `tests/kithiz286/**`, `tests/drivers/mk/286-*.mk`, `docs/drivers/codex286*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/286-*.tsv`, üretilen haritalar.

1. Yirmi günlük işlev için C karşılığıyla (aynı yöntem) komut ve süre tablosu.
2. En geride beş işlevin nedeni.
3. Yöntem ve ayırma sayısını iyileştir.
4. Küçük, orta ve büyük girdide gerileme yok.
5. Tepe bellek.
6. Kapı `calistir_kithiz286` (60 sn): komut tavanı ve referans modelle eşlik.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C286-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex286_yamalar/`.

Kapanış: `docs/drivers/codex286_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex286_ilerleme.md`, envanter `docs/drivers/codex286_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kithiz286 calistir_tutar266 calistir_basvuru260 calistir_lig276 calistir_codegen_bootstrap calistir_altin_sonuc calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
