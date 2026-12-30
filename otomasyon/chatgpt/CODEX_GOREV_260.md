# CODEX GÖREVİ 260 — Kitaplık başvurusu: her genel ada çalışan örnek

**1.0 ölçütü: H3 / H6**.

**Neden:** 1.0'da kitaplığın her genel işlevinin açıklaması ve çalışan örneği olmalı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/kilavuz/README.md`, `tools/belge/`, `docs/drivers/codex252_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Başvuru kaynaktaki belge yorumlarından ÜRETİLİR, elle yazılmaz. `stdlib/` içinde yalnız belge yorumu değişebilir; IR bayt bayt aynı kalmalı. `stdlib/kripto/` için yalnız başvuru üret.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga260` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `stdlib/**` (yalnız belge yorumu, `kripto/` hariç), `tools/belge/**`, `belgeler/kitaplik/**`, `tests/basvuru260/**`, `tests/drivers/mk/260-*.mk`, `docs/drivers/codex260*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/260-*.tsv`, üretilen haritalar.

1. Genel adların sayımı: belgesi ve örneği olan/olmayan.
2. Eksikleri yaz: bir cümle, parametreler, panik ya da hata koşulu, örnek.
3. Her örnek derlenir, çıktısı karşılaştırılır.
4. Üretici: bölüm sayfaları, dizin, çapraz bağlar.
5. Tutarsız adlandırma ve şaşırtıcı davranışları bulgu yaz.
6. Kapı `calistir_basvuru260` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C260-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex260_yamalar/`.

Kapanış: `docs/drivers/codex260_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex260_ilerleme.md`, envanter `docs/drivers/codex260_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_basvuru260 calistir_belge154 calistir_kit246 calistir_altin_cikti calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
