# CODEX GÖREVİ 173 — KEMGU-OS'un hızı: ölç, karşılaştır, darboğazı bul

**1.0 ölçütü: H6** (kullanılabilir masaüstü); hız projenin üç kurucu ilkesinden biri.

**Neden:** Kabuğa açılış QEMU'da ortanca 1,8 sn; masaüstü, ağ, disk ve süreç hızını başka bir sistemle karşılaştıran düzenli ölçüm yok. "Hızlı" iddiasının kanıtı da, çürütülmesi de eksik.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". `docs/drivers/dalga51_performans.md`, `docs/drivers/codex93*`, `codex111*` hizmet ölçümlerini oku; var olan aracı yeniden yazma.
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `editor/`, `belgeler/dil/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga173` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok iki QEMU; tam, geniş ve uzun dayanıklılık takımı yok.
**KAPSAM:** `tests/qemu/**`, `tests/drivers/**`, `tests/hizos173/**`, `tools/hizos/**`, `tests/drivers/mk/173-*.mk`, `drivers/**` ve `test/kullanici/**` (YALNIZ ölçümle kanıtlanmış hız onarımı; davranış aynı), `docs/drivers/codex173*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/173-*.tsv`, üretilen haritalar.

## A. Ölçüm (konuk içi sayaçla; TCG süresi donanım hızı DEĞİLDİR, her tabloda yaz)
1. Açılış: donanım yazılımı / çekirdek / sürücü taraması / masaüstü hazır; her aşamanın payı, sabit beklemeler ayrı.
2. Masaüstü: kare başına çizilen piksel ve kopyalanan bayt; fare hareketi, pencere sürükleme, yazı yazma, kaydırma. Tuş → ekrandaki piksel gecikmesi.
3. Disk: sıralı ve dağınık okuma/yazma; NVMe, AHCI, USB; istek boyu, istek sayısı, bayt başına kopya sayısı.
4. Ağ: TCP alma/gönderme; çerçeve başına kopya, pencere doluluğu, bekleme.
5. Süreç: başlatma, bağlam geçişi, sistem çağrısı, boru; 1/8/32 süreçle zamanlayıcı maliyeti.
6. Bellek: ayırma/geri verme, sayfa hatası.
Her ölçümde komut sayısı (`-icount` ya da QEMU eklentisi) ile bayt/istek sayaçları asıl ölçü olsun: konak yükünden etkilenmez.

## B. Karşılaştırma
Konakta hazır bulunan bir Linux çekirdeğiyle aynı QEMU ayarında aynı işi yapabiliyorsan (indirme YOK) yap; yapamıyorsan kuramsal alt sınırı yaz (ör. 1 MiB okuma için gereken en az istek ve kopya) ve bizim sayımızı ona oranla.

## C. Onarım
En pahalı beş nedenden kapsam içinde ve dar olanları onar: önce/sonra sayaç, davranış kapıları yeşil, onarımı geri alınca ölçüm kapısı kırmızı. Çekirdek çalışma zamanı (`runtime/`) ya da derleyici gerektirenleri kanıtıyla `C173-xxx` olarak yaz.

## D. Kapı ve sonuç
`calistir_hizos173` (3 dakikadan kısa, sayaç tabanlı tavanlar), tek sayfa sonuç `docs/drivers/codex173_hiz.md`: neyimiz iyi, neyimiz yavaş, neden; kötü sonuç saklanmaz. `codex173_ilerleme.md`, `docs/drivers/codex173_bulgular.md`, envanter `docs/drivers/codex173_belgeler.tsv`. Yeşil: `calistir_hizos173 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_belge154 calistir_tarif_tasinabilir lint` ve değiştirdiğin sürücünün kapıları (`git fetch` yapma).
