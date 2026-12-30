# CODEX GÖREVİ 237 — Kitaplık hızı, beşinci tur: kalan 37 iş

**1.0 ölçütü: H0 / H2**.

**Neden:** 90 işin 53'ünde C'nin önündeyiz. Kalan 37 işte neden çoğunlukla bellek ayırma, sonuç dizisini büyütme ve genel eşitlik çağrısı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex232_bulgular.md`, `docs/drivers/codex232_*.tsv`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**KİTAPLIK İZNİ:** var olan `stdlib/*.kem` gövdeleri değişebilir; genel imzalar, hata davranışı ve karmaşıklık sınırı değişmez. `güvensiz` yok. Kıyas C'si zayıflatılmaz. Kitaplıkta çözülemeyen kalem için derleyiciye küçük örnekli öneri yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga237` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `stdlib/*.kem`, `tests/kit237/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/**` (araçla), `test/altin/` (yalnız araçla), `tests/drivers/mk/237-*.mk`, `docs/drivers/codex237*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/237-*.tsv`, üretilen haritalar.

1. Kalan 37 işi neden kümesine göre ayır.
2. Ayırma: sonuç boyunu önceden hesapla, ara dizileri kaldır.
3. Arama ve eşlem: parmak izi, toplu karşılaştırma, tek yoklama.
4. Metin ve sayı dönüşümü: sekiz basamaklı yol, tek geçiş.
5. Üç boyda ölç; küçük girdide %3'ten fazla gerileme yok; bağımsız kâhinle eşlik.
6. Kapı `calistir_kit237` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C237-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex237_yamalar/`.

Kapanış: `docs/drivers/codex237_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex237_ilerleme.md`, envanter `docs/drivers/codex237_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kit237 calistir_kit232 calistir_lig198 calistir_lig202 calistir_hiz195 calistir_hiz185 calistir_belge154 calistir_altin_cikti calistir_altin_sonuc calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
