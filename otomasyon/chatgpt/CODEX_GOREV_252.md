# CODEX GÖREVİ 252 — Dil kılavuzu ve on iki örnek uygulama

**1.0 ölçütü: H3 / H6**.

**Neden:** 1.0 için dilin her konusunu örnekle anlatan bir kılavuz gerekiyor. Dil tanımı kesin ama öğretici değil.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/Ilk_Gun.md`, `belgeler/README.md`, `docs/drivers/codex234_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Kılavuzdaki her kod parçası kapıda derlenir ve çıktısı karşılaştırılır. Belge adı var olan dosyayla çakışmasın.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga252` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `belgeler/kilavuz/**`, `belgeler/README.md`, `ornekler/**`, `tests/kilavuz252/**`, `tests/drivers/mk/252-*.mk`, `docs/drivers/codex252*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/252-*.tsv`, üretilen haritalar.

1. On bölüm: değerler, işlevler, yapılar ve çeşitler, `seçimlik`/`sonuç`, sahiplik ve bölge, genel tipler, modüller, görev ve kanal, dosya ve ağ, sınama.
2. Her bölümde bir sık hata ve derleyicinin iletisi.
3. On iki küçük uygulama, girdisi ve beklenen çıktısıyla.
4. C, Rust ve Python bilene kısa karşılık tabloları.
5. Takıldığın her yeri bulgu yaz: ileti kötü, işlev eksik ya da kural şaşırtıcı.
6. Kapı `calistir_kilavuz252` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C252-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex252_yamalar/`.

Kapanış: `docs/drivers/codex252_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex252_ilerleme.md`, envanter `docs/drivers/codex252_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_kilavuz252 calistir_belge154 calistir_dil_tanimi calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
