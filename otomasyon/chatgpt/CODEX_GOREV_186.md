# CODEX GÖREVİ 186 — KEMGU-OS'u Linux'la yan yana ölçmek ve geçmek

**1.0 ölçütü: H5 / H6 (hız)**.

**Neden:** Kullanıcının kararı: hız olabilecek en üst seviyeye çıkacak, tek sınır güvenlik. Bugüne kadar çekirdeği kendi eski sürümüyle karşılaştırdık (dalga 173, 174, 176, 179, 181). Artık kıstas Linux. Elimizde Linux'un taşımadığı üstünlükler var: tek dil, bellek güvenli çekirdek, bölge tabanlı bellek, geriye uyumluluk yükü yok.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme (Linux görüntüsü de: yalnız bu makinede zaten bulunan çekirdek, `/boot` okunabiliyorsa, ya da konak Linux). G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve dayanıklılık takımı yok.
**DALGA TABANI:** `codex/dalga186` dalının ilk commit'i (taban `entegre/paket117`).
**KAPSAM:** `runtime/mimari/**`, `runtime/kem_ag_arm.kem`, `runtime/kem_virtio_*.kem`, `drivers/ag`, `drivers/blok`, `drivers/nvme`, `drivers/fs`, `tests/hizos186/**`, `tests/qemu/**`, `tests/drivers/**`, `tests/drivers/mk/186-*.mk`, `docs/drivers/codex186*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/186-*.tsv`, üretilen haritalar. Dalga 184 aynı anda `test/kullanici` ve `drivers/ekran` içinde çalışıyor: oraya dokunma.

**DEĞİŞMEZ:** süreç yalıtımı, sayfa temizliği (başka sürecin verisi görünmez), kullanıcı gösterge denetimi, dosya sistemi dayanıklılığı ve TCP doğruluğu aynı kalır. Denetim kaldırarak hız yok.

1. Aynı ölçüm, iki sistem: ARM64'te KVM altında KEMGU-OS ve (bulunabiliyorsa) aynı sanal donanımda Linux; değilse konak Linux, farkı açıkça yazılarak. İşler: boş sistem çağrısı, süreç başlatma ve bitirme, bağlam değişimi, boru gidiş dönüşü ve aktarım hızı, sayfa hatası, 4 KiB ve 1 MiB dosya okuma (önbellekte ve soğuk), küçük dosya oluşturma ve silme, dizin listeleme, TCP yerel gidiş dönüşü ve aktarımı, açılıştan kabuğa süre. İlk teslim: tablo ve en kötü beş oran.
2. En kötü orandan başlayarak nedenini komut ve sayfa düzeyinde ayır (konuk içi döngü sayacı, `profil` komutu), sonra düzelt. Adaylar: sistem çağrısı giriş/çıkışında gereksiz kayıt, sayfa temizliğini önceden yapan boş çekirdek, paylaşılan salt okunur program sayfaları, istek üzerine eşleme, büyük sayfa, toplu bildirim, kopyasız boru ve soket, dizin önbelleği, kilit bölme.
3. Her iyileştirme: önce/sonra/Linux sayısı, değişmez için bozma sınaması, geri alınca kırmızı.
4. Linux'u geçemediğimiz yerlerde kalan farkın nedenini ve gereken tasarımı yaz (bellek ayırıcı gerektirenler dahil; onları entegrasyon yapacak).

Kapanış: `calistir_hizos186` (90 sn'den kısa; süre yerine iş ve komut sayacı), `docs/drivers/codex186_bulgular.md`, `otomasyon/chatgpt/codex186_ilerleme.md`, envanter `docs/drivers/codex186_belgeler.tsv`. Yeşil: `calistir_hizos186 calistir_hiz174 calistir_hiz176 calistir_hiz179 calistir_onarim181 calistir_arm_smp calistir_kem_os_arm calistir_kem_os_arm_ag calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değişen parçaların kapıları (`git fetch` yapma).
