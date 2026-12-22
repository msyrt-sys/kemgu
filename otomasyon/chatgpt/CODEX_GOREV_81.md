# CODEX GÖREVİ 81 — H3/H1: rastgele geçerli program üreticisi + garanti envanteri (iki derleyici karşı karşıya, C emekli olmadan)

**1.0 ölçütü: H3 ve H1(e)** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir `codex81_bulgular.md`'de "1.0
sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler: "rc=0 bir İDDİADIR", "Beklenmedik
sonuç önce ARACI şüpheli kılar", "Generic fallback sessiz yanlış cevap üretebilir; ayırt edici tip kullan (`tam64` + 2^33)".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex81_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** `b39c4ad8` (birleşik dal; dalga 77/78/79 ve Claude'un derleyici işi içinde, main'e birazdan girer). **Dalga 80
AYNI ANDA ayrı bir oturumda koşuyor.** Tam takımlar Spark'ta kilitle sıraya girer (bekleme normaldir; `~/kemgu-bin/make` kilidi
KENDİSİ alır, dışına ikinci `flock` SARMA). Makine dolu: süre ölçümü `OLCULEMEDI` olabilir. Teslimden önce
`git merge origin/main`; rebase YOK.

**Bağlam (başlamadan ÖLÇEREK doğrula):**
- İki derleyici: `build/kemgu` (C) ve `build/codegen` (KEMGU ile yazılmış). C emekli olacak. Şu an ikisini karşılaştırabildiğimiz
  SON dönem: birinin sessiz yanlış ürettiği yeri bulmanın en ucuz yolu, aynı programı ikisiyle derleyip çalıştırmak.
- `tools/derleme/bozma_taramasi.py` (Claude) DENETLEYİCİYİ bozuk programlarla sınar. Eksik olan: GEÇERLİ programlarda ÇALIŞMA
  sonucunun karşılaştırılması. Elle yazılmış korpus (`test/cg_korpus`, ~280 program) aynı şekilleri tekrar ediyor.
- 22.12'de elle bulunan örnek: `iki<T>(a: T, b: T)` + `iki("a", 5)` iki derleyicide de kabul ediliyor ve çöküyordu.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge.*`, `test/*_harness.sh` (mevcutlar),
`test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/gomulu_korpus`, `tools/derleme/`, `tools/lsp/`, `tools/altin/`,
`tools/tohum/`, `tests/derleyici/` (mevcut dosyalar), dalga 80'in alanı (`drivers/**`, `test/ornekler/**`, `tests/drivers/**`
mevcutları, `tools/disk/**`, `tools/g6/**`, `tests/qemu/**`), `belgeler/kitap/**`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`. Derleyici kusurunu DÜZELTME: **C81-xxx**
(en küçük tekrar üretimi + iki derleyicinin çıktısı + hangisi yanlış ve neden).

**KAPSAM:** `tools/uretici/**`, `test/uretilen_korpus/**`, `test/garanti/**`, `tests/uretici/**`, `tests/drivers/mk/81-*`,
`belgeler/KEMGU_Garanti_Envanteri.md`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile` (yalnız `include` satırı),
`test/kapi_haritasi.d/81-*`, `test/olcum/kapi_disarida.tsv`, üretilen haritalar.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-80 aynı düzenle yürüdü).
PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: fiziksel makine, G6/AMT/PXE sunucusu/`10.57.0.0/24`,
root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i, indirme.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (derleyici kaynağını değiştirmeden: `build/` altındaki IR'ı ya da çıktıyı
  bozan ara adım) + ayrı commit + `docs/drivers/codex81_ilerleme.md` notu. Mutasyonun uygulandığını SAY. POZİTİF şekil de olsun.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Eşlenmeyen dosyayı `test/kapi_haritasi.d/81-*.tsv`'ye ekle; tam takım KOŞMA.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı** (`tests/drivers/mk/81-*.mk` + kök `Makefile`'da `include`). Doğrula:
  `make calistir_kapi_kayit`. Yeni kapıların toplam süresi ≤ 4 dk (Linux), Windows'ta ≤ 2 dk (sayı `$(EXE)`ye göre). `/dev/fd`,
  `fork`, sinyal çıkış kodu varsayımı YOK (Windows'ta `abort` 127, POSIX'te 134).
- Python standart kitaplığı; yeni bağımlılık YOK.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga81`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Üretici
1. **`tools/uretici/uret.py --tohum N`:** tür-yönelimli üretim: önce tip ve işlev imzaları, sonra o tipi veren ifadeler. Program HER ZAMAN
   geçerli ve sonlanır olmalı (döngüler sınırlı, özyineleme derinliği parametreyle azalan) ve kendi sonucunu bir özete katlayıp
   (karışım işlevi `tam64`, sarma tanımlıdır: D-591) yazdırmalı. Üretici aynı zamanda beklenen sonucu HESAPLAMAZ; kâhin iki derleyicinin
   ve iki optimizasyon düzeyinin (`-O0`, `-O2`) anlaşmasıdır.
2. **Dil kapsamı (ölçülür, tabloyla raporlanır):** bütün tamsayı genişlikleri ve işaretlilik, dönüşümler (`olarak`), kaydırma/bit
   işleçleri, kesirli, metin (birleştirme/kesme/eşitlik), yapı (iç içe, dizi alanlı, generic), çeşit (yüklü, generic) + `eşleş`,
   `seçimlik`/`sonuç`, `Dizi` (iç içe, yapı/çeşit elemanlı, büyüyen, referansla geçirilen), generic işlev/yapı/metot, özellik +
   `uygula`, kapanış (yakalama, dizide/alanda saklama), referans ve `&değişken`, `için`/`iken` + erken `ver`, `tekkez`,
   blok gölgelemesi, modül. Her kural için "kaç programda geçti" sayacı; hiç geçmeyen kural kırmızı.
3. **Ayırt edicilik:** değerler dar tipin sınırlarında ve 2^31/2^33 çevresinde seçilir; yapı alanları farklı genişliktedir; dizi elemanları
   farklıdır (yanlış öteleme/genişlik görünsün).

## B. Karşılaştırma ve küçültme
4. **`tools/uretici/kos.py`:** her program için: iki derleyicinin `--check` kararı, IR üretimi, bağlama, iki optimizasyon düzeyinde çalışma;
   çıkış kodu + stdout karşılaştırması; ASan'lı koşu (çalışma zamanı + IR `-fsanitize=address`, sızıntı kapalı) örneklemde. Sınıflar:
   AYNI · KARAR FARKI · IR GEÇERSİZ (hangi derleyici) · ÇALIŞMA FARKI · ÇÖKME · BELLEK HATASI. Paralel, süre sınırlı, yeniden
   üretilebilir (tohum + sürüm).
5. **`tools/uretici/kucult.py`:** farkı koruyarak programı küçültür (deyim/işlev/alan silme, ifadeyi alt ifadesiyle değiştirme). Çıktı ≤ 25
   satır hedefi; C81-xxx kayıtları bununla yazılır.
6. **Tarama:** en az 20 000 program (birden çok tohum). Her ayrı KÖK için bir C81-xxx; aynı kökü tekrar sayma. Bulunan şekilleri
   üreticide geçici olarak kapatan bir liste (`bilinen.tsv`, gerekçeli) ile taramaya devam et ki sonraki kök görünsün.
7. Kapı `calistir_uretici`: sabit tohumla ~150 program + bilinen listesi YALNIZ küçülür. Mutasyon: IR'da bir `add`i `sub` yapan, bir alan
   ötelemesini kaydıran, bir işaretli karşılaştırmayı işaretsiz yapan ara adım yakalanır.

## C. Garanti envanteri
8. **`belgeler/KEMGU_Garanti_Envanteri.md`:** dilin ilan ettiği her güvenlik garantisi (bellek güvenliği: sınır, kullanım-sonrası, çift
   serbest; null yok; istisna yok; lineer tipler; veri yarışı; sabit süre; bölge kaçışı; yetki/MMIO; aritmetik davranış; generic tip
   uyumu). Her satır: kaynağı (belge bölümü), onu uygulayan kural kodları, derleme zamanı mı çalışma zamanı mı, onu sınayan korpus
   dosyaları (yolla), eksik sınama. Kural kodu listesi kaynaktan ÜRETİLİR (elle sayı yazma), belge kapısı bayatlığı yakalar.
9. **`test/garanti/`:** her garanti için en az 5 düşmanca program (kuralı dolaylı yoldan aşmaya çalışan: generic, kapanış, iç içe desen,
   modül sınırı, referans zinciri üzerinden) ve 2 geçerli ikiz. Beklenti dosyada yazılı: derleme reddi (kod) ya da çalışma zamanı
   panik iletisi ya da değer. Kapı `calistir_garanti` iki derleyiciyle koşar. **Kuralın kaçtığı yer bulgudur** (C81-xxx) ve
   `bilinen.tsv`'ye gerekçeli girer; liste YALNIZ küçülür.

## D. Teslim
10. `git merge origin/main` → `## Son tam takım`; `codex81_ilerleme.md`, `codex81_bulgular.md` (C81-xxx önem sırasıyla: önce sessiz yanlış
    ve bellek hatası; "1.0 sonrası"; önerilen LOOP metni); draft PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. Çok dosyalı program üretimi (2–4 modül, geçişli ithalat) ve ayrı derleme (`--birim`) ile tek birim sonucunun karşılaştırılması.
2. Eşzamanlılık şekilleri (görev + kanal; sonucu sıradan bağımsız programlar).
