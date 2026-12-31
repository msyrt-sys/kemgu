# CODEX GÖREVİ 250 — Dalga 245 deneyini ürün derleyicisine taşı

**1.0 ölçütü: H0**.

**Neden:** Dalga 245 derleyiciyi %5–6 hızlandıran değişiklikleri yalnız deney ikilisinde denedi. Bu dalgada ürüne, yani `selfhost/codegen.kem` kaynağına yazılacaklar.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex245_bulgular.md`, `docs/drivers/codex245_yamalar/`, `tests/derhiz245/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR; ayrı deney ikilisi yeterli teslim değildir. Sınırı: üretilen IR, tanılar, sıraları ve çıkış kodları BAYT BAYT aynı kalır. Tip, sahiplik, bölge, tahliye ve sınır denetimi kurallarının anlamına dokunma. Yeni önbellek ancak anahtarı bütün girdilerini kapsıyorsa ve ağacı yazan her yol onu geçersiz kılıyorsa; yazan yolların listesini bulguya koy. Eski tohumla kurulmalı, iki kuşak aynı çıktı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga250` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `selfhost/codegen.kem`, `tests/derhiz250/**`, `tests/derhiz245/**`, `test/altin/` (yalnız araçla), `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `tests/drivers/mk/250-*.mk`, `docs/drivers/codex250*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/250-*.tsv`, üretilen haritalar.

1. C245-001: sayı ağacı sorularını düğüm başına bir kez yanıtla.
2. C245-002: çıplak işlev sorgusunda ikili arama.
3. Sayıdan metne ve ad süsleme yollarında gereksiz birleştirmeyi kaldır.
4. Çocuk listelerinde ilk büyütmeyi önle.
5. Eşlik: bütün `.kem` dosyalarında üç hedefte eski/yeni IR ve tanı aynı; önbellek için geçersiz kılmayı atlayan bozmalar kırmızı.
6. Kapı `calistir_derhiz250` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C250-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex250_yamalar/`.

Kapanış: `docs/drivers/codex250_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex250_ilerleme.md`, envanter `docs/drivers/codex250_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_derhiz250 calistir_derhiz245 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_derleme_olcum calistir_perf_bellek calistir_olcum112 calistir_kusur235 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
