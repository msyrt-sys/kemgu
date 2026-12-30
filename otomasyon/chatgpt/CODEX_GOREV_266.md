# CODEX GÖREVİ 266 — Kitaplık tutarlılığı: bulguların kapatılması

**1.0 ölçütü: H3**.

**Neden:** Belge çalışmaları kitaplıkta şaşırtıcı ve tutarsız davranışlar buldu (C260-001…004, C252, C234). 1.0'dan sonra bunları değiştirmek zorlaşır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex260_yamalar/`, `codex252_yamalar/`, `codex234_yamalar/`, `belgeler/kitaplik/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Bu dalgada `stdlib/` değişebilir (`kripto/` hariç). Var olan genel adı kaldırma ya da anlamını değiştirme; gereken yerde öneri yaz. Yeni ad ekleyebilir, hatayı düzeltebilirsin.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`, `stdlib/kripto/**`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga266` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `stdlib/**`, `belgeler/kitaplik/**`, `ornekler/**`, `tests/tutar266/**`, `tests/drivers/mk/266-*.mk`, `docs/drivers/codex266*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/266-*.tsv`, üretilen haritalar.

1. Açık kitaplık bulguları tablosu: hata mı, eksik mi, ad mı.
2. Hataları düzelt, her biri için sınama.
3. Aynı işi yapan işlevlerde parametre sırası, hata türü, sınır davranışı tablosu; aykırılar.
4. Eksik temel işlevler: günlük yirmi programı yaz, eksik kalanı ekle.
5. Geriye uyum: eski örneklerin hepsi aynı çıktıyı verir.
6. Kapı `calistir_tutar266` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C266-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex266_yamalar/`.

Kapanış: `docs/drivers/codex266_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex266_ilerleme.md`, envanter `docs/drivers/codex266_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_tutar266 calistir_basvuru260 calistir_kit246 calistir_kit237 calistir_altin_cikti calistir_kilavuz252 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
