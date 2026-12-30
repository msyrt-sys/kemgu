# CODEX GÖREVİ 232 — Kitaplık hızı, dördüncü tur: C'nin gerisindeki 40 iş

**1.0 ölçütü: H0 / H2**.

**Neden:** Kitaplık 90 işin 50'sinde C'yi geçti, 40'ında geride. Hedef en az 65.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex226_bulgular.md`, `docs/drivers/codex226_*.tsv`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**KİTAPLIK İZNİ:** var olan `stdlib/*.kem` gövdeleri değişebilir; genel imzalar, hata davranışı ve karmaşıklık sınırı değişmez. `güvensiz` yok. Kıyas C'si iyi yazılmış kalır, zayıflatılmaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga232` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `stdlib/*.kem`, `tests/kit232/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/**` (araçla), `test/altin/` (yalnız araçla), `tests/drivers/mk/232-*.mk`, `docs/drivers/codex232*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/232-*.tsv`, üretilen haritalar.

1. Geride kalan 40 işi orana göre sırala, her biri için neden (algoritma, kopya, sınır denetimi, çağrı) yaz.
2. En kötü 15 iş: algoritma ve veri yerleşimi değişikliği.
3. Sonraki 15 iş: vektör, parça işleme, tek geçiş.
4. Üç girdi boyunda ölç; küçük girdide %3'ten fazla gerileme kabul değil.
5. Her değişiklik için bağımsız kâhinle rastgele eşlik ve uç girdi.
6. Kapı `calistir_kit232` (60 sn): ARM komut tavanı, eşlik, bozmalar.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C232-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex232_yamalar/`.

Kapanış: `docs/drivers/codex232_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex232_ilerleme.md`, envanter `docs/drivers/codex232_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kit232 calistir_lig198 calistir_lig202 calistir_belge154 calistir_altin_cikti calistir_altin_sonuc calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
