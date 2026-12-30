# CODEX GÖREVİ 261 — Terminal, ayarlar, izleyici ve görüntüleyici: günlük kullanım

**1.0 ölçütü: H4**.

**Neden:** Dalga 254 düzenleyici ve dosya yöneticisini elden geçirdi. Öteki masaüstü uygulamaları için senaryo çalışması yok.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex254_bulgular.md`, `tests/masa254/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

x86 masaüstü imajı 1.572.864 bayt sınırında; 15.000 bayttan fazla büyütme.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/ag/`, `drivers/nvme/`, `drivers/usb/`, `drivers/virtio/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga261` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `test/kullanici/**`, `drivers/ekran/**`, `tests/masa261/**`, `tests/drivers/mk/261-*.mk`, `docs/drivers/codex261*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/261-*.tsv`, üretilen haritalar.

1. Kırk senaryo yaz ve koştur, takılanları listele.
2. Terminal: seçme, kopyala/yapıştır, geri kaydırma, yeniden boyutlandırma.
3. Ayarlar: saat dilimi, klavye, tema; yeniden açılışta kalıcılık.
4. İzleyici ve görüntüleyici: büyük liste, bozuk dosya, sonlandırma onayı.
5. Pencere yönetimi: klavyeyle geçiş, küçültme, ekran dışı pencere.
6. Kapı `calistir_masa261` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C261-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex261_yamalar/`.

Kapanış: `docs/drivers/codex261_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex261_ilerleme.md`, envanter `docs/drivers/codex261_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_masa261 calistir_masa254 calistir_masa248 calistir_x86_masa100 calistir_masa139 dalga43-kilit calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
