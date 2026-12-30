# CODEX GÖREVİ 258 — ext2: büyük dizinde oluşturma ve silme

**1.0 ölçütü: H5**.

**Neden:** Dalga 251 ext2'de 5000 girdili dizinde oluşturma ve silmenin desteklenmediğini yazdı. Günlük kullanımda bu sınıra ulaşılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex251_bulgular.md`, `tests/fs251/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Yazma sırası kuralı aynı: yarım kalan işlem `fsck` ile onarılabilir kalmalı. Yalnız QEMU ve imaj dosyası.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/ag/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga258` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `drivers/fs/**`, `test/ornekler/kem_os_x86_kabuk.kem`, `tests/ext258/**`, `tests/fs251/**`, `tests/drivers/mk/258-*.mk`, `docs/drivers/codex258*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/258-*.tsv`, üretilen haritalar.

1. Sınırın kökü ve hangi işlemleri kestiği.
2. Dizini birden çok bloğa büyütme, tek ve çift dolaylı bloklar.
3. Silme, yeniden adlandırma ve boşalan girdinin yeniden kullanımı.
4. 50 bin rastgele işlem: Linux `debugfs`/`fsck` ile içerik eşliği.
5. Hız: 5000 girdide oluşturma maliyeti girdi sayısıyla nasıl büyüyor?
6. Kapı `calistir_ext258` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C258-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex258_yamalar/`.

Kapanış: `docs/drivers/codex258_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex258_ilerleme.md`, envanter `docs/drivers/codex258_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_ext258 calistir_fs251 calistir_aygit247 calistir_bm_x86_disk calistir_bm_x86_kabuk_tahliye calistir_kem_os_arm calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
