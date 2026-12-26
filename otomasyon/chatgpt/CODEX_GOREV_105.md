# CODEX GÖREVİ 105 — ARM64 masaüstünde eski kodun kalkması, çok bağlantılı ağ ve uzun oturum

**1.0 ölçütü: H6 (masaüstü), H7 (ARM64) ve H8 (belgeler)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex105_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz.

**DALGA TABANI:** `origin/codex/dalga104`. İlk iş `git merge origin/h1/kucukler` (ARM64 çekirdeği artık `--tahliye` ile derleniyor, `runtime/kem_tahliye.kem` birleşik birimde; bellek bitince çekirdek ve program `PANIK: bellek bitti` verir; boş işaretçi bekleyen çağrı `kdl_bolge_ayir_dene` kullanır). Çakışan üretilen dosyayı üreticiyle yenile, elle birleştirme. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE YÜKLÜ:** `make` en çok -j3, aynı anda en çok 3 QEMU (ARM konukları KVM ile). Tam takım KOŞMA; dokunduğun kapıları tek tek koş.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge.*`, `runtime/kdl_dizi.inc`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/bellek_bitti`, `test/altin`,
`tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C105-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `linker/user-*.ld`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi}/**`, `docs/drivers/codex105_*`,
`test/kapi_haritasi.d/105-*.tsv`, `belgeler/` altındaki kullanım kılavuzları ve `belgeler/SURUM_NOTLARI_1.0.md` (yeni), `otomasyon/chatgpt/**`, üretilen haritalar.

## Durum
Dalga 104: ayarlar ve kilit iki mimaride kalıcı, soket çağrıları ARM64'te çalışıyor, 74 programdan 73'ü eş. Eski RAMFB masaüstünün 2.257 satırı yalnız şu yüzden duruyor: `masaustu.elf` terminali `calistir bir.ks` betiğini "Program acilamadi" ile reddediyor. ARM64 ağı bir dinleme ucu ve bir TCP akışı taşıyor. ELF işleri ARM64'te yalnız açılış işlemcisinde.

## A. Betik ve eski kodun kalkması
1. `masaustu.elf` terminali `.ks` betiğini iki mimaride yürütür: çıktı, çıkış kodu, arka planda çalıştırma, izleyiciden durdurma. Kabukla aynı betik yorumlayıcısı kullanılır, ikinci bir yorumlayıcı YAZILMAZ. Yorumlayıcı çekirdekte kalıyorsa terminal onu süreç olarak başlatan ortak bir çağrı kullanır; seçim gerekçesiyle yazılır.
2. `masa100.py`, `masa102.py`, `masa104.py` senaryolarının tamamı ARM64'te `masaustu.elf` ile geçer. Sonra `runtime/mimari/arm64/kem_vfs_hw.kem` içindeki eski uygulama işleyicileri silinir; ortak çizim ve girdi yordamları kalır. Silinen ve kalan satır sayısı yazılır. Bu madde 105'in ana teslimidir.
3. `merhaba` programının `argv[0]` farkı kapanır: iki mimaride aynı kural (hangisi seçildi, kılavuzda bir cümle). Tablo 74/74.
## B. Ağ
4. ARM64 soket tablosu x86 ile aynı ortak koddan: aynı anda en az 4 dinleme ucu ve 16 TCP akışı, seçenekler eşit. İki mimaride aynı betik: 16 eşzamanlı istemci, yarıda kesilen bağlantı, dolu kuyruk, süreç ölümünde iade. Yalnız QEMU içi ağ.
5. ARM64 SSH sunucusu x86 oturum betiğiyle geçer (dosya aktarımı ve 20 ardışık oturum); yığın eğimi 0 ölçülür. Kimlik ve anahtar kodu değişmez, yalnız taşıma katmanı.
## C. Süreçler
6. ELF süreçleri ARM64'te bütün işlemcilerde koşar (x86'daki kuyruk ve sahiplik kuralı, ortak seçim kodu). Doğruluk: 4 işlemcide 8 süreç, 200 aç-kapat, çerçeve ve FD sayıları başa döner; TLB geçersizleme sabotajı kırmızı olur.
7. Dalga 104 "kalan ayrımlar" tablosundan en az iki satır daha ortak dosyaya taşınır; her taşımadan sonra iki mimarinin süreç kapıları yeşil.
## D. Uzun oturum (H6 ölçütü: 8 saat masaüstü)
8. Betikli fare ve klavyeyle masaüstü oturumu: altı uygulama, pencere işlemleri, betik, ağ indirmesi, kilit. İki mimaride 2 saat, saat başı yığın, çerçeve, FD ve gecikme (ortanca, %99) kaydı; eğim sıfırdan ayırt edilemez. Aynı betik süre parametresiyle 8 saate uzar (`test_surucu_genis`); G6'da da sürülebilsin diye girdi yolu seçilebilir (QMP ya da seri).
## E. Belgeler (H8)
9. Kurulum kılavuzu sıfırdan izlenir: temiz bir dizinde yalnız kılavuzdaki komutlarla tohumdan derleyici, x86 USB/PXE imajı ve ARM64 imajı kurulur, QEMU'da açılır; her komut bir kapıda koşar. Bayat ya da eksik adım onarılır.
10. `belgeler/SURUM_NOTLARI_1.0.md` taslağı: ne var, bilinen sınırlar, desteklenen donanım, sürüm numarası kuralı. Her iddia bir kapıya bağlanır (kapı adı yazılır); kapısı olmayan iddia yazılmaz.
## F. Teslim
11. Kısa kapılar `test_tumu`ya (toplam artış en çok 3 dakika), uzunlar `test_surucu_genis`e. Yeni kapının `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı ve kapı haritası kaydı olur (`calistir_kapi_butcesi`, `calistir_kapi_kayit`). QEMU'suz makinede kapı "ATLANDI" der, düşmez. Her onarımın sabotajı tek betikte.
   ARM çekirdek kapıları (`calistir_kem_os_arm`, `calistir_arm_kabuk_tahliye`, `calistir_bm_arm_gorev_bellek`, `calistir_bm_arm_es101`, `calistir_arm_masa_eslik`, dalga 103 ve 104 kapıları) ve x86 kabuk/masaüstü kapıları (`calistir_x86_masaustu_pxe`, `calistir_kilavuz`) yeşil. İşlev taşırken onu metin olarak kesen kâhinleri (`git grep "islev("`) de güncelle: 102'de ikisi tam takımda kırıldı.
12. `docs/drivers/codex105_ilerleme.md`, `docs/drivers/codex105_bulgular.md`; taslak PR.

## Ek havuz (yalnız 1–12 bittiyse)
1. ARM64 konuğunda `kemgu --check` ve `--llvm` gerçek süreç olarak, 1 MiB'a kadar kaynakla. 2. ARM64 panik ekranı x86 ile aynı biçimde. 3. Masaüstü oturumunun 8 saatlik koşusu.
