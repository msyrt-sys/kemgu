# CODEX GÖREVİ 143 — Sürüm paketi: indir, aç, ilk programını çalıştır

**1.0 ölçütü: H8 (belgeler ve kurulum)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** KEMGU'yu bugün yalnız depoyu klonlayıp derleyen kullanabilir. 1.0 yayımlanacaksa indirilebilir bir paket, sürüm numarası ve paketin çalıştığını gösteren bir prova gerekir. Bunların hiçbiri yok.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `test/kullanici/**` (dalga 140 ve 141'de). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga143` dalının ilk commit'i. Birleştirme, rebase, push, etiket, GitHub sürümü ve PR YOK: hiçbir şey yayımlanmaz. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske yazma; `sudo` yok; ağdan hiçbir şey indirme.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `tools/surum/**`, `belgeler/Kurulum*.md`, `belgeler/Surum_Notlari_1.0.md`, `belgeler/kullanici/**` içinde yalnız kurulum sayfası, `README.md` kurulum bölümü, `tests/surum143/**`, `tests/drivers/mk/143-surum.mk`, `test/kapi_haritasi.d/143-surum.tsv`, `docs/drivers/codex143*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Paket
1. `python3 tools/surum/paketle.py --surum 1.0.0-aday1 --cikti build/surum`: dil paketi `kemgu-<sürüm>-<mimari>-linux.tar.gz` (derleyici, çalışma zamanı nesnesi ve kaynağı, standart kütüphane, örnekler, belgeler, `kemgu` giriş betiği, `SURUM`, `SHA256SUMS`) ve sistem paketi (KEMGU-OS imajları, QEMU başlatma betiği, USB'ye yazma belgesi). İçerik listesi tek dosyada durur; listede olmayan dosya pakete girmez, eksik dosya paketlemeyi düşürür.
2. Aynı commit'ten iki farklı klasörde üretilen paketler bayt bayt aynıdır (sahip, zaman, sıra, gzip başlığı sabit). Pakette kullanıcı adı, ev klasörü yolu, e-posta, yerel ağ adresi bulunmaz; bunu tarayan denetim her pakette koşar.
3. Giriş betiği: `kemgu calistir dosya.kem`, `kemgu derle dosya.kem -o prog`, `kemgu denetle dosya.kem`, `kemgu surum`. Derleyicinin bugünkü seçeneklerini sarar; derleyicinin kendisine `--surum` eklemek için küçük yama önerisini `docs/drivers/codex143_oneri/` altına koy, UYGULAMA. Eksik araçta (clang, ld.lld) hangi paketin kurulacağını tek cümleyle söyler.
4. Yöneticisiz kurulum (`kur.sh --hedef ~/.local/kemgu`), kaldırma ve üstüne yeni sürüm kurma: kullanıcının dosyasına dokunmaz, yarıda kesilirse eski sürüm çalışır kalır, boşluklu ve Türkçe harfli yolda çalışır.
## B. Prova
5. `calistir_surum143`: geçici ev klasörü ve en dar `PATH` ile (depo görünmeden) paketi aç, kur, kılavuzun ilk programını, standart kütüphaneden üç modülü, çok dosyalı bir programı ve bir hata iletisini dene; güncelle, kaldır, geride dosya kalmadığını say. Sistem paketinden x86_64 ve ARM64 imajını paketin kendi betiğiyle aç, kabuğa ulaş. En az on sabotaj.
6. Kurulum belgesini paketteki adımlara göre yaz; belgedeki her komut bu kapıda belgeden okunarak koşar. Sürüm notlarının 1.0 kapsamı ve bilinen sınırlar bölümünü bugünkü `belgeler/KEMGU_1.0_Hedefi.md` ve kılavuzla karşılaştır; tutmayan her cümleyi düzelt ya da bulgu yaz.
## C. Teslim
7. `codex143_ilerleme.md`, `codex143_bulgular.md`: yayımlamanın önünde kalan ve sahibinin kararını isteyen işler (lisans dosyası, sürüm adı, imza, barındırma) tek listede, her biri bir cümle öneriyle. `calistir_kurulum calistir_kitap calistir_kilavuz137 calistir_belge_baglari calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler lint` yeşil (`git fetch` yapma).
