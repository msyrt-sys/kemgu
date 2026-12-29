# CODEX GÖREVİ 139 — Masaüstü: neyin tıklanabilir, neyin seçili olduğu ilk bakışta belli olsun

**1.0 ölçütü: H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** Dalga 135 pencereleri kullanılır boya getirdi. Bağımsız bir göz yeni ekranları eleştirdi (`otomasyon/chatgpt/dalga139_elestiri.md`, 12 madde): düğmeler düz metin gibi, seçili satır zeminle aynı tonda, hata iletisi köşede gözden kaçıyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `belgeler/KEMGU_OS_*.md` ve `belgeler/kullanici/` (dalga 137'de; değişen kısayol ya da adı bulguya yaz), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga139` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske yazma.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `test/kullanici/masaustu.kem` ve kullanıcı uygulamaları, `drivers/ekran/**`, `tests/qemu/*139*` ve masaüstü kâhinleri, `tests/drivers/masa139/**`, `tests/drivers/mk/139-masa.mk`, `test/kapi_haritasi.d/139-masa.tsv`, `docs/drivers/codex139*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ortak düzen
1. Renk, boşluk, satır yüksekliği ve çubuk boyları tek yerde adlandırılmış sabit olsun; altı uygulama ve çerçeve yalnız onları kullansın. Kaynakta dağınık renk sayısı kalmasın (kapı sayar). Metin/zemin karşıtlığı her çiftte en az 4,5:1, büyük yüzeyde 3:1; ölç.
## B. On iki madde
2. Eleştirinin her maddesini uygula ya da ölçümle reddet. Çizilen her düğme fareyle çalışır, tıklama alanı çizilenle aynıdır, klavye yolu durur. Seçim, odak ve basılı durum birbirinden ayırt edilir.
3. Hata ve onay kutusu tek ortak bileşen: başlık, iki kısa cümle (ne oldu, ne yapılacak), düğmeler; Enter/Esc ve fare. Bütün uygulamalar onu kullanır.
## C. Kısıt
4. Dört çözünürlük, %100 ve %200 ölçek, en dar pencere: kesik yazı, taşma, üst üste binme yok (dalga 135'in denetimi genişletilir). Çizim maliyeti: dalga 135'in piksel ve glif sayaçlarında artış en çok %5; bir saatlik oturumda artma eğilimi yok. Bellek artışını yaz.
## D. Teslim
5. Önce/sonra ekranları `docs/drivers/codex139_ekran/` (en çok 40 PNG). `codex139_ilerleme.md`, `codex139_bulgular.md` (en üstte üç cümle). En az on sabotaj. 100, 117, 120, 127 ve 135 masaüstü kapıları iki mimaride, `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil (`git fetch` yapma).
