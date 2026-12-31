# CODEX GÖREVİ 256 — Derleyici: birikmiş küçük kusurlar

**1.0 ölçütü: H3**.

**Neden:** Son dalgalar derleyicide küçük kusur ve kötü ileti buldu, kapsam dışı diye belgelenip bırakıldı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex252_yamalar/`, `codex255_yamalar/`, `codex234_yamalar/`, `codex237_yamalar/`, `codex235_yamalar/`, `codex221_yamalar/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** bu dalgada `selfhost/codegen.kem` DEĞİŞTİRİLİR. İzinli olan: ileti metni ve konumu, çökme ya da yanlış tanı veren küçük kusurlar, geçerli programı yanlışlıkla reddeden durumlar. İzinsiz olan: tip, sahiplik, bölge, tahliye, sınır denetimi ve `sabitsüre` kurallarını gevşetmek ya da yeni ret getirmek; bunları yama önerisi olarak yaz. Geçerli programların IR'ı bayt bayt aynı. Eski tohumla kurulmalı, iki kuşak aynı çıktı. `test/altin/` yenilenince her değişen satırın nedeni bulguda.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga256` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `selfhost/codegen.kem`, `test/cg_korpus/` (yalnız yeni dosya), `tests/kusur256/**`, `tests/kusur235/**`, `test/altin/` (yalnız araçla), `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `tests/drivers/mk/256-*.mk`, `docs/drivers/codex256*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/256-*.tsv`, üretilen haritalar.

1. Açık önerileri tek tabloda topla: hâlâ geçerli mi, sınıfı ne, bu izne giriyor mu.
2. İzne girenleri küçükten büyüğe düzelt; her biri için en küçük örnek ve bozma.
3. Kılavuzdaki (`belgeler/kilavuz/`) on hatalı örneğin iletileri: ilk okuyan düzeltebiliyor mu?
4. Yirmi yeni yarım ya da bozuk program: çökme ve tanı seli yok.
5. Eşlik: bütün `.kem` dosyalarında kabul/ret değişmedi, istisnalar gerekçeli.
6. Kapı `calistir_kusur256` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C256-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex256_yamalar/`.

Kapanış: `docs/drivers/codex256_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex256_ilerleme.md`, envanter `docs/drivers/codex256_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kusur256 calistir_kusur235 calistir_tani136 calistir_ilkgun159 calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_kilavuz252 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
