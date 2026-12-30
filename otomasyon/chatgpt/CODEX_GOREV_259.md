# CODEX GÖREVİ 259 — Kabuk: günlük kullanım

**1.0 ölçütü: H5**.

**Neden:** Masaüstü uygulamaları senaryolarla sınandı; kabuk için aynı çalışma yapılmadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/` içindeki kabuk kılavuzu, `docs/drivers/codex242_bulgular.md`, `docs/drivers/codex254_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

İki mimaride aynı davranış.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga259` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `test/ornekler/kem_os_x86_kabuk.kem`, `test/kullanici/**` (masaüstü hariç), `belgeler/` içindeki kabuk kılavuzu, `tests/kabuk259/**`, `tests/drivers/mk/259-*.mk`, `docs/drivers/codex259*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/259-*.tsv`, üretilen haritalar.

1. Kırk günlük senaryo: dosya, arama, boru, yönlendirme, betik, süreç, ağ. Takılanları listele.
2. Hata iletileri: ne oldu, ne yapmalı.
3. Satır düzenleme, geçmiş, tamamlama, Türkçe karakter.
4. Betikler: değişken, koşul, döngü, çıkış kodu.
5. Her düzeltme için iki mimaride senaryo sınaması.
6. Kapı `calistir_kabuk259` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C259-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex259_yamalar/`.

Kapanış: `docs/drivers/codex259_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex259_ilerleme.md`, envanter `docs/drivers/codex259_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kabuk259 calistir_surec242 calistir_kilavuz calistir_kem_os_arm calistir_arm_kabuk_tahliye calistir_bm_x86_kabuk_tahliye calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
