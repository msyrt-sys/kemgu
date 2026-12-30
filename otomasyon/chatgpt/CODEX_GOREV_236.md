# CODEX GÖREVİ 236 — Çekirdek ağ dosyaları: bağ tablosu ve kısa bağlantı

**1.0 ölçütü: H0 / H5**.

**Neden:** Dalga 230 yerinde güncellemenin alışı %36–38 hızlandırdığını ölçtü ama bağ tablosunun durduğu dosya kapsam dışındaydı. Kısa bağlantı ise %4,75 yavaşladı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex230_bulgular.md`, `docs/drivers/codex230_yamalar/`, `tests/ag230/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Kayıp, sırasız ve yinelenen paket sınamaları ile bellek tavanı aynı kalır.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/disk/`, `test/kullanici/`, `runtime/kem_heap.kem`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga236` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `drivers/ag/**`, bağ tablosunu tutan `test/ornekler/kem_os_*` ve `runtime/mimari/arm64/*ag*`, `runtime/mimari/arm64/*soket*` dosyaları (230 bulgusunda adı geçenler), `tests/ag236/**`, `tests/drivers/mk/236-*.mk`, `docs/drivers/codex236*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/236-*.tsv`, üretilen haritalar.

1. Bağ yapısının kopyalandığı her yeri komut dökümüyle bul.
2. Yerinde güncelleme; hata yolunda yapı yarım kalmaz.
3. Kısa bağlantı: kurulum, kapanış ve zamanlayıcı maliyeti. Hedef 230 öncesinin altı.
4. Çok bağlantı: 1, 8, 32 eşzamanlı bağ; paket başına maliyet bağ sayısıyla büyümesin.
5. Uçtan uca 16 MB ve 1000 küçük istek; Linux oranı.
6. Kapı `calistir_ag236` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C236-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex236_yamalar/`.

Kapanış: `docs/drivers/codex236_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex236_ilerleme.md`, envanter `docs/drivers/codex236_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_ag236 calistir_ag230 calistir_ag227 calistir_aktarim213 calistir_ag104 calistir_ag105 calistir_ag199 calistir_kem_os_arm_ag calistir_arm_oturum104 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
