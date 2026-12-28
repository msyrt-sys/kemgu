# CODEX GÖREVİ 126 — Derleme maliyeti yamalarının birleştirilmesi, modül zinciri ve iki tutarsızlık

**1.0 ölçütü: H0 (derleyici hızı), H3 (doğruluk)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex126_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**KAYNAK (salt oku):** `/home/msyrt/Desktop/kc124/docs/drivers/codex124/` (yamalar, tablolar), `/home/msyrt/Desktop/kc124/docs/drivers/codex124_bulgular.md`, `/home/msyrt/Desktop/kc124/test/buyume124/`.
**BİÇİM:** depodaki `selfhost/`, `stdlib/`, `tohum/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` DEĞİŞMEZ. Çıktı `docs/drivers/codex126/` altında yamalardır. Deneme izlenmeyen kopyada (`build/oneri/`). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga126` dalının ilk commit'i (`h0/hiz121`in sabit noktası). Bu taban C121-001'in onarımını (D-1296) İÇERİR. Birleştirme ve rebase YOK, **push ve PR YOK**: yalnız yerel commit (Claude alacak). G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI VE YÜKLÜ; tam takım koşuyor:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Her deneme `systemd-run --user --scope -p MemoryMax=2G` ile koşar.
**KAPSAM:** `docs/drivers/codex126*`, `test/buyume124/**`, `tools/derleme/*124*`, `tools/derleme/*126*`, `tests/drivers/mk/12[46]-*.mk`, `test/kapi_haritasi.d/12[46]-*.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Birleşik yama
1. C124_001–006, 008–011, 013–015'i yeni tabana taşı ve sıralı bir dizi yap (`N126_01.patch` …, her biri öncekilerin üstüne `git apply --check` ile geçer). Aynı işi yapan dizinler ortaklaştırılır; ortak yardımcı tek yerde durur.
2. Dizinlerin GEÇERLİLİĞİNİ kanıtla: tablo büyüyünce, kapsam kapanınca, modül değişince ve generic örnekleme sırasında bayat girdi okunmaz. Her dizin için bunu bozacak en az iki program ve bir sabotaj (dizini güncellemeyi atla → bir kapı kırmızı).
3. Ölçüt: bütün izlenen `.kem`lerde `--checkdump` VE `--llvm` çıktısı tabanla bayt bayt aynı; iki kuşak IR aynı; birleşik çekirdekte `--check`/`--llvm` süresi, CPU'su ve tepe belleği kötüleşmez (dönüşümlü en az 41 çift). Tek başına ölçülebilir kazancı olmayan yamayı DİZİDEN ÇIKAR ve yaz.
## B. Modül zinciri (C124-007, C124-016)
4. `modul_yukle` n(n+1)/2 kez çalışıyor. Her dosya bir kez ayrıştırılacak biçimde yeniden tasarla; belleği eski tepe değerin 1,2 katını aşmasın. Tanı sırası, dosya adı ve satırı aynı kalır (karşılıklı içe aktarma, eksik dosya, bozuk dosya, elmas biçimi, yıldızlı içe aktarma, aynı adlı modüller). Tasarım 90 dakikada bitmezse kısmi sonuç ve ölçülmüş tasarım notu.
5. 400 dosyalık zincirde 8 MiB yığında sinyal 11: kök yığın izi, en küçük tanık, yayındaki derleyicide de var mı (`/home/msyrt/Desktop/kg99/build/codegen`, salt koş). Yama: özyineleme yerine açık yığın ya da belgeli derinlik sınırıyla T040. Aynı sınıfı derin iç içe modül, derin tip ve derin blokta ara.
## C. Denetim ile üretim uyuşmazlığı (C124-012)
6. `R0…R27` sonlu çeşit zinciri `--check`ten geçip `--llvm`de reddediliyor (`cys_n >= 24`). Gerçek sonsuz büyümeyi sonlu zincirden ayıran ölçüt öner (yama) ve kalan ret varsa aynı tanıyı `--check`te de verdir. Üreticide sabit sayıya bağlı BÜTÜN sınırları listele (dosya:satır, sınır, denetimde karşılığı var mı, en küçük tanık).
## D. Kapılar ve teslim
7. `calistir_std113`te "mevcut C tanımlarını yeniden ekliyor" dediğin kırmızıyı bu tabanda yeniden ölç: kök, tek satırlık yama önerisi. `calistir_uretilenler` için de aynı.
8. Büyüme kapısını (`test/buyume124`) tabana uyarla: 60 saniyeden kısa, paylaşılan makinede kararlı (süre değil sayaç ya da kullanıcı süresi oranı), bekleyen liste onarılınca düşmeyi zorlar.
9. `docs/drivers/codex126/SIRA.md`, `docs/drivers/codex126_ilerleme.md`, `docs/drivers/codex126_bulgular.md` (en üstte üç cümle). `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil.
