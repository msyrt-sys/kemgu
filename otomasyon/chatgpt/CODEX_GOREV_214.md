# CODEX GÖREVİ 214 — Derleyicinin kendisi: tanı yolunda karesel süre, derleme süresi, sabit tablolar

**1.0 ölçütü: H0 / H1**.

**Neden:** Yoğun tanı veren dosyada süre tanı sayısının karesiyle büyüyor. Sabit tamsayı dizisi literali her çağrıda öğe öğe `dizi_ekle` ile kuruluyor (G632). `ver metin_baytlardan(d,0,dizi_boyut(d))` ölü `d`yi yeniden kopyalıyor (G652).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce LOOP.md içinde yalnız G632, G652, G653, G610 satırları (`grep -n`), `tests/derleme188/`, `docs/drivers/codex188*`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** `selfhost/codegen.kem` değişebilir. Sınırları: hiçbir programın kabulü ve tanı metni/sırası değişmez; sınır denetimi kaldırılmaz; tip, sahiplik, bölge, tahliye, görev ve `sabitsüre` kurallarına dokunma; `-none` hedefinin çıktısı aynı kalır; eski tohumla kurulmalı; kaynak iki kez kendini derleyince çıktı aynı. Başka bir dalda döngü hız kuralları (`onl_*`, `mon_*`, `srt_*`, `ekl_*`, `ky_*`, `adim_*`, `uyum_*`, `kal_*`) değişiyor: O İŞLEVLERE DOKUNMA.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga214` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `selfhost/codegen.kem`, `test/cg_korpus/cg_dalga214*.kem`, `tests/derleme214/**`, `test/altin/` (yalnız araçla), `tests/drivers/mk/214-*.mk`, `docs/drivers/codex214*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/214-*.tsv`, üretilen haritalar.

1. Ölçüm: derleme süresi ve tepe belleği (codegen.kem, en büyük beş kullanıcı programı, 1000/2000/4000/8000 tanı veren üretilmiş dosya). Komut sayısı ya da `taskset` ile en az süre.
2. Tanı yolunu doğrusala yakın yap: satır/sütun bulma, yineleme eleme, sıralama. Tanı metni ve sırası bit bit aynı.
3. En pahalı on derleyici işlevini ölç, algoritma ya da ayırma kaynaklı olanları hızlandır. Hedef: codegen.kem derlemesi en az %15 kısa. Olmazsa neden, sayıyla.
4. G632: yalnız sayı literallerinden oluşan ve hiç yazılmadığı kanıtlı dizi durağan veriden okunsun. Kanıt yoksa bugünkü yol. Durağan verinin bölge/ömür açısından güvenli olduğunu tek tek göster (büyütme, `ver`, yapı alanı, göreve verme, kapanış, takma ad).
5. G652: kopyasız metin dönüşü; yalnız dizi bir daha okunmuyorsa.
6. G653/G610 kapı kırmızıları: neden, küçük onarım ya da yama önerisi.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C214-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex214_yamalar/`.

Kapanış: `docs/drivers/codex214_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex214_ilerleme.md`, envanter `docs/drivers/codex214_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_esdeger calistir_lig680 calistir_derleme_olcum calistir_dizi_sinir_test calistir_check_kapisi calistir_kural_korpus calistir_lsp168 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
