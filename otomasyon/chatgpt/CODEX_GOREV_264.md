# CODEX GÖREVİ 264 — Belge görüntüleyici: günlük HTML sayfaları

**1.0 ölçütü: H4**.

**Neden:** Masaüstü tarayıcısı için gerçekçi sayfalarla senaryo çalışması yapılmadı. Kitaplık başvurusu artık HTML ve KEMGU-OS içinde okunabilmeli.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/kitaplik/`, `docs/drivers/codex261_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

x86 masaüstü imajı 1.572.864 bayt sınırında; 10.000 bayttan fazla büyütme. Betik dili ve dış ağ yok.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/ag/`, `drivers/nvme/`, `drivers/usb/`, `drivers/virtio/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga264` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `test/kullanici/**`, `drivers/ekran/**`, `tests/html264/**`, `tests/drivers/mk/264-*.mk`, `docs/drivers/codex264*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/264-*.tsv`, üretilen haritalar.

1. Kitaplık başvurusundan ve el yapımı yirmi sayfadan örnek küme; Linux'ta üretilmiş beklenen düzen tablosu.
2. Başlık, liste, tablo, kod bloğu, bağlantı, çapa.
3. Bul, geri/ileri, kaydırma, klavye.
4. Hız: 1 MB sayfada açma ve kaydırma maliyeti.
5. Bozuk ve yarım sayfa: 5 bin rastgele kesme, takılma yok.
6. Kapı `calistir_html264` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C264-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex264_yamalar/`.

Kapanış: `docs/drivers/codex264_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex264_ilerleme.md`, envanter `docs/drivers/codex264_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_html264 calistir_masa261 calistir_masa254 calistir_masa248 calistir_x86_masa100 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
