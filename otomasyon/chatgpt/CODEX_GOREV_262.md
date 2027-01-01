# CODEX GÖREVİ 262 — Seri kabukta satır düzenleme: ARM64 eşliği

**1.0 ölçütü: H5**.

**Neden:** Dalga 259: ARM64 seri düzenleyicisinde geçmiş, tamamlama ve UTF-8 geri silme eksik; x86_64'te var. 1.0'da iki mimari aynı davranmalı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex259_bulgular.md`, `docs/drivers/codex259_yamalar/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Ortak kod tek yerde dursun, iki kopya yazma.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `test/kullanici/masaustu.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga262` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `runtime/mimari/arm64/**`, `runtime/kullanici/**`, `drivers/seri/**`, `test/kullanici/**` (masaüstü hariç), `test/ornekler/kem_os_x86_kabuk.kem`, `tests/seri262/**`, `tests/kabuk259/**`, `tests/drivers/mk/262-*.mk`, `docs/drivers/codex262*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/262-*.tsv`, üretilen haritalar.

1. İki mimaride satır düzenleme davranış tablosu; farkları listele.
2. Geçmiş: yukarı/aşağı, arama, oturum içi sınır.
3. Tamamlama: komut, yol, Türkçe adlar.
4. UTF-8: silme, imleç, geniş satır, terminal genişliğinde sarma.
5. Senaryolar iki mimaride aynı çıktı.
6. Kapı `calistir_seri262` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C262-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex262_yamalar/`.

Kapanış: `docs/drivers/codex262_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex262_ilerleme.md`, envanter `docs/drivers/codex262_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_seri262 calistir_kabuk259 calistir_kem_os_arm calistir_arm_kabuk_tahliye calistir_bm_x86_kabuk_tahliye calistir_kilavuz137 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
