# CODEX GÖREVİ 251 — Dosya sistemi: yol arama, dizin ve küçük dosya

**1.0 ölçütü: H0 / H5**.

**Neden:** Aygıt sürücüsü ucuzladı. Küçük dosyada kalan maliyetin çoğu yol çözme, dizin tarama ve ayırma tablosu.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex247_bulgular.md`, `docs/drivers/codex229_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Diskteki biçim, yazma sırası ve boşaltma sayısı AYNEN kalır. Yalnız QEMU.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/ag/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga251` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `drivers/fs/**`, `test/ornekler/kem_os_x86_kabuk.kem`, `tests/fs251/**`, `tests/drivers/mk/251-*.mk`, `docs/drivers/codex251*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/251-*.tsv`, üretilen haritalar.

1. Ölçüm: 1/100/5000 girdili dizinde açma, listeleme, oluşturma, silme; ext2 ve FAT32; Linux oranı.
2. Yol çözmede yinelenen dizin taraması.
3. Boş küme ve blok arama.
4. Uzun ad ve büyük/küçük harf karşılaştırması.
5. İz eşliği: 50 bin rastgele işlemde disk imajı bayt bayt aynı, `fsck` temiz.
6. Kapı `calistir_fs251` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C251-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex251_yamalar/`.

Kapanış: `docs/drivers/codex251_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex251_ilerleme.md`, envanter `docs/drivers/codex251_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_fs251 calistir_aygit247 calistir_kem_os_arm calistir_bm_x86_disk calistir_bm_x86_kabuk_tahliye calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
