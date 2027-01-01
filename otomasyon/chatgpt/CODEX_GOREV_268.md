# CODEX GÖREVİ 268 — Belge görüntüleyici: büyük dosya

**1.0 ölçütü: H4**.

**Neden:** Masaüstü belge sınırı 64 KiB. Kitaplık başvurusunun kimi sayfası ve günlük metin dosyaları bunu aşıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex264_bulgular.md`, `tests/html264/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

x86 masaüstü imajı 1.572.864 bayt sınırında; 8.000 bayttan fazla büyütme. Bellek dosya boyuyla sınırlı kalsın, kapatınca geri verilsin.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga268` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `test/kullanici/**`, `tests/belge268/**`, `tests/html264/**`, `tests/drivers/mk/268-*.mk`, `docs/drivers/codex268*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/268-*.tsv`, üretilen haritalar.

1. Sınırın bütün yerleri ve nedenleri.
2. Parça parça okuma: 4 MB düz metin ve 1 MB HTML.
3. Açılış, kaydırma, arama maliyeti ve bellek.
4. Yarım okuma, aygıt çıkması, değişen dosya: anlaşılır ileti.
5. Düzenleyicide aynı sınır varsa aynı yöntem.
6. Kapı `calistir_belge268` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C268-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex268_yamalar/`.

Kapanış: `docs/drivers/codex268_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex268_ilerleme.md`, envanter `docs/drivers/codex268_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_belge268 calistir_html264 calistir_masa254 calistir_masa261 calistir_masa248 calistir_x86_masa100 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
