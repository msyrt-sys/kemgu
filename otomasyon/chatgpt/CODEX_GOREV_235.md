# CODEX GÖREVİ 235 — Birikmiş küçük derleyici kusurları ve iletiler

**1.0 ölçütü: H1 / H2**.

**Neden:** Dalga 220, 221 ve 234 küçük, bağımsız derleyici kusurları ve anlaşılmayan iletiler buldu. Yamaları hazır, uygulanmadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex221_yamalar/`, `docs/drivers/codex220_yamalar/`, `docs/drivers/codex234_yamalar/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Yalnız ileti, konum, küçük kusur ve hız. Bellek güvenliği, sahiplik, bölge ve sınır denetimi kurallarına dokunma; öneri oraya giriyorsa bulgu yaz ve atla. `kemgu` kendini derler ve iki tur çıktısı aynı kalır.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga235` dalının ilk commit'i (taban `h0/k119-onar`).
**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** `selfhost/codegen.kem` değişebilir. Sınırları:
- Yalnız tanı iletisi, tanı konumu, yanlış tanı kodu ve testi açık küçük kusurlar. Bugün reddedilen bir program kabul edilir hâle GELMEZ; bugün doğru çalışan program reddedilmez. İstisna gerekiyorsa uygulama, bulgu yaz.
- Bellek güvenliği, tip, sahiplik, bölge, tahliye, görev, sınır denetimi ve `sabitsüre` kurallarına dokunma; `-none` hedefinin çıktısı aynı.
- Doğru programların üretilen IR'ı değişmez (`test/cg_korpus` ve `test/ornekler` üzerinde eski/yeni karşılaştır). Değişmesi gereken yama varsa ayrı commit ve gerekçe.
- Eski tohumla kurulmalı; iki kuşak aynı çıktı.

**KAPSAM:** `selfhost/codegen.kem`, `tests/kusur235/**`, `test/altin/` (yalnız araçla), `belgeler/` içinde yalnız hata sözlüğü, `tests/drivers/mk/235-*.mk`, `docs/drivers/codex235*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/235-*.tsv`, üretilen haritalar.

1. 221'in G numaralı yamalarını tek tek uygula (`G423-sonuc` hariç); her biri ayrı commit ve önce/sonra örneği.
2. 220'nin tanı önerileri (L011/L013 ve ötekiler).
3. 234 bulguları: ayrılmış ad, döngü koşulu ve ötekilerde iletinin kök nedeni söylemesi.
4. Yeni başlayanın en sık yirmi hatası için iletiyi dene; anlaşılmayanı düzelt.
5. Derleme süresi %1'den fazla artmaz (komut sayısıyla ölç).
6. Kapı `calistir_kusur235` (60 sn): her düzeltme için olumlu ve olumsuz örnek, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C235-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex235_yamalar/`.

Kapanış: `docs/drivers/codex235_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex235_ilerleme.md`, envanter `docs/drivers/codex235_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kusur235 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_belge154 calistir_dil_tanimi calistir_lsp168 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
