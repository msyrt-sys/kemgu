# CODEX GÖREVİ 271 — Ağ araçları: günlük kullanım

**1.0 ölçütü: H5**.

**Neden:** İndirme, uzak kabuk, ad çözme ve sunucu araçları hızlandı; kullanıcı gözüyle senaryo çalışması yapılmadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex249_bulgular.md`, `docs/drivers/codex259_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Yalnız QEMU iç ağı; dış ağ yok. Kripto ilkelleri, doğrulama kuralları ve anahtar biçimleri değişmez.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga271` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `test/kullanici/**` (masaüstü hariç), `drivers/ag/**`, `belgeler/` içindeki kabuk kılavuzu, `tests/arac271/**`, `tests/drivers/mk/271-*.mk`, `docs/drivers/codex271*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/271-*.tsv`, üretilen haritalar.

1. Otuz senaryo: indirme, sürdürme, yönlendirme, ad çözme hatası, sunucu kapalı, yavaş bağlantı.
2. İletiler: ne oldu, ne yapmalı; çıkış kodları tutarlı.
3. İlerleme gösterimi ve Ctrl+C.
4. Kablo çıkıp takılınca (QEMU bağlantı kapatma) toparlanma.
5. İki mimaride aynı sonuç.
6. Kapı `calistir_arac271` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C271-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex271_yamalar/`.

Kapanış: `docs/drivers/codex271_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex271_ilerleme.md`, envanter `docs/drivers/codex271_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_arac271 calistir_http249 calistir_ag236 calistir_kabuk259 calistir_kem_os_arm_ag calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
