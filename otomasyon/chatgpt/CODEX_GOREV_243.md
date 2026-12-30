# CODEX GÖREVİ 243 — Kapı süresi, ikinci tur: ortak açılış

**1.0 ölçütü: H7**.

**Neden:** Dalga 233 en yavaş kapılardan birini %45 kısalttı. Kalan sürenin çoğu aynı imajın yinelenen kurulumu ve açılışı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex233_bulgular.md`, `docs/drivers/codex233_*.tsv`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Hiçbir denetim zayıflatılmaz: girdi kümesi, bozma sayısı ve eşik aynı. Tam takımı koşturma. Dalga 240 ve 241 `tests/qemu` içinde kırmızı kapılar üzerinde çalışıyor: masa100, masa139, akicilik89, donanim, kaynak_cocuk, guckes dosyalarına dokunma.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga243` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `tests/qemu/**` ve `tests/drivers/**` (yukarıdakiler hariç), `tools/kosucu/**`, `tools/kapi/**`, `test/*_harness.sh`, `test/olcum/agirlik182.tsv`, `tests/takim243/**`, `tests/drivers/mk/243-*.mk`, `docs/drivers/codex243*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/243-*.tsv`, üretilen haritalar.

1. En uzun otuz kapıda imaj kurma, açılış, iş ve kapanış süresi.
2. Aynı girdiden kurulan imajları özet anahtarlı ortak önbelleğe al; anahtar bütün girdileri kapsar.
3. Aynı açılışta art arda koşabilecek sınamaları tek konukta birleştir, arada temiz durum doğrula.
4. Konak derlemelerini paylaş, yinelenen ASan çalışma zamanı kurulumunu bir kez yap.
5. Önce/sonra tablo; hedef ilk otuz kapının toplamında %30.
6. Kapı `calistir_takim243` (30 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C243-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex243_yamalar/`.

Kapanış: `docs/drivers/codex243_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex243_ilerleme.md`, envanter `docs/drivers/codex243_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_takim243 calistir_takim233 calistir_takim182 calistir_kapi_kayit calistir_uretilenler calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
