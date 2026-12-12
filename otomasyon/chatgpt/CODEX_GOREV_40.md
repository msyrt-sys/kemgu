# CODEX GÖREVİ 40 — İki makineyi tam verimle kullanan test takımı

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 38 (x86 test koşucusu: `belgeler/Test_Kosucu.md`, `tools/kosucu/`).

**Bağlam:** KEMGU'nun tam test takımı (`make test_tumu_olcum`) bugün yalnız Spark'ta (ARM64, 20 çekirdek, 128 GB) koşuyor:
duvar saati ~20,5 dk, toplam kapı işi ~3,0 saat, ortalama paralellik 8,8 (`-j10`). Dalga 38 bir x86_64 KVM koşucusu ekledi ve
bu koşucu artık GERÇEK: Windows 11 + WSL2 Ubuntu 24.04, Ryzen 5 5600 (12 iş parçacığı), WSL'e ayrılmış ~23 GB bellek,
`/dev/kvm` erişimi, LLVM 18.1.3 (Spark ile birebir), QEMU 8.2.2 (x86 + ARM). Adres:
`KOSUCU=ssh://bakva@192.168.1.108:2222` (Spark'tan anahtarla erişim hazır, sunucu parmak izi known_hosts'ta kayıtlı).

**Claude'un ölçtükleri (2026-12-11, yeniden ölç, körü körüne güvenme):**
1. İlk bölünmüş koşumda koşucu `make -j1` ile çalıştı (yük 0,23). `tools/kosucu/bellek.py:sec()` en büyük N konuğun aynı
   anda koşacağını varsayıyor; `calistir_x86_pc_genis` (6144 MiB × 2 = 12288) ve 4096×2'lik matrisler yüzünden 23 GB'a ikinci
   iş sığmıyor → TÜM koşucu kapı kümesi tek işe iniyor. `kaynaklar.json`: `{"cpu": 12, "kullanilabilir_mib": 23042, "is": 1}`.
2. Tek kapı karşılaştırması, aynı commit: `calistir_kem_os_x86` Spark TCG 20,6 sn / koşucu KVM 23,5 sn / koşucu TCG 22,4 sn;
   `calistir_bm_x86_uefi_kabuk` 215,1 / 213,2 / 205,1 sn. **KVM bu kapılarda hızlandırmıyor.** cProfile (`bm_uefi.py`):
   237 sn'nin 150 sn'si `bekle()` içinde `time.sleep` (konuk çıktısı beklemesi, 10 ms aralık), 41 sn QMP soket okuması
   (ekran görüntüleri). Yani bu kapılar işlemciye değil gerçek zamana bağlı.
3. En uzun kapılar (Spark, son tam takım): `calistir_bm_x86_ekran_fare` 7,1 dk · `calistir_bm_x86_dosyalar` 5,9 ·
   `calistir_codegen_bootstrap` 4,6 · `calistir_bm_x86_kaynak_cocuk` 4,6 · `calistir_bm_x86_cok_surec_cocuk` 4,2 ·
   `calistir_bm_x86_kaynak_editor` 4,1 · `calistir_bm_x86_v1_tam` 4,1 · `calistir_bm_x86_kabuk_tahliye` 3,9.
   Takım bu kapıların en uzununun altına inemez; kaç çekirdek eklenirse eklensin taban ~7 dk.

**HEDEF (ölçülebilir):** iki makineyle tam takım duvar saati **≤ 9 dk**, yalnız Spark'la **≤ 15 dk**; aynı kapı kümesi, aynı
sonuçlar, yeni aralıklı kırmızı YOK. Hedefe ulaşılamazsa neden ulaşılamadığı ölçümle `codex40_bulgular.md`'ye.

**KAPSAM:** `tools/**`, `tests/**`, `test/*.sh`, `test/*.py`, Makefile'ın test/kapı hedefleri, `belgeler/Test_Kosucu.md`,
`docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`), işletim sistemi kodu
(`test/ornekler/*.kem`, `runtime/*.kem`, `drivers/**`) — yalnız ölçülmüş bir test-altyapısı kusuru için ve bulguya yazarak;
derleyici fikstürleri, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`.

**Koşucu kuralları:** Koşucuya YALNIZ depodaki araçlarla (`KOSUCU=ssh://...`) ya da düz `ssh -p 2222 bakva@192.168.1.108`
ile erişilir. Koşucuda yalnız `/tmp/k*` altına ve `~/kemgu` altına yazılır. sudo YOK, paket kurulumu YOK, Windows/WSL
ayarı (`.wslconfig`) değiştirilmez — bellek artışı faydalıysa ölçüp ÖNERİ olarak bulguya yazılır. Her iki makinede `~/.ssh`
dosyalarına ve sistem sshd ayarına DOKUNULMAZ. Koşucuda aynı anda en fazla BİR tam takım koşar. Spark'ta başka bir Codex
oturumu (dalga 39) ve Claude da test koşturuyor olabilir: süre ölçümlerini 3× tekrarla, medyanı yaz, gürültüyü belirt.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex40_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-39 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kapının ayırt edici olduğunu gösteren bilinçli hata
  enjeksiyonu) + ayrı commit + `docs/drivers/codex40_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 3., 6. ve 9. bölümden hemen sonra hem `make -k -j10 --output-sync=target test_tumu_olcum`
  hem bölünmüş takım (`test_tumu_bolunmus KOSUCU=ssh://bakva@192.168.1.108:2222`); ikisi de yeşil olmadan ilerleme.
- **Kapsam korunur:** bir kapıyı bölmek ya da beklemesini kısaltmak, ölçtüğü iddiaların HİÇBİRİNİ düşürmemeli. Her bölmede
  önce/sonra iddia envanteri (kâhinin denetlediği satırlar/koşullar) çıkarılıp eşitliği gösterilir. Bir kâhin koşulunu
  gevşeterek ya da zaman aşımını kapı geçsin diye büyüterek hız kazanmak YASAKTIR.
- Aralıklı kırmızıyı tek başına 3× koş; hız için eklenen paralellik yeni bir yarış açmamalı.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga40`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Ölçüm tabanı
1. Taban: yalnız Spark (`test_tumu_olcum`) ve bölünmüş takım, her biri ölçümüyle: duvar saati, makine başına kapı listesi,
   `kaynaklar.json`, iki makinede CPU doluluğu (`/proc/stat` örneklemesi, 5 sn aralık) ve boşta geçen süre. Kritik yolu
   (bağımlılık zinciri + en uzun kapı) bir rapora dök: `tools/kosucu/rapor.py` genişlet.

## B. Bellek-farkında dinamik kabul ve yerleşim
2. Sabit `sec()` tahmini yerine **çalışma anında bellek kabulü**: her QEMU kapısı `bellek.tsv` payını başlamadan önce ortak
   bir havuzdan alır (dosya kilidi + sayaç; süreç ölürse pay geri döner), bitince bırakır. `make -j` iş parçacığı sayısına
   göre seçilir; bellek sınırı kabulle korunur. Birim testleri sahte bellekle; mutasyon: kabul kapatılınca bellek aşımı
   testi kırmızı.
3. Yerleşim: koşucu belleğine sığmayan kapılar (ör. `calistir_x86_pc_genis`) Spark'ta kalır; diğerleri geçmiş sürelere göre
   en uzun-önce (LPT) iki makineye dağıtılır. Spark'ın kendi iş sayısını da ölç (`-j10`, `-j14`, `-j18`; QEMU zaman
   kâhinleri kırılıyor mu?) ve en iyisini gerekçesiyle seç.

## C. Kritik yolun kısaltılması
4. En uzun 8 kapıyı (yukarıdaki liste; yeniden ölç) birbirinden bağımsız alt kapılara böl: her senaryo ayrı hedef, ayrı
   konuk. Şemsiye hedef eski adla kalır ve tüm alt kapıları çağırır. İddia envanteri önce/sonra eşit.
5. Gerçek zaman beklemeleri: kâhin koşulunu DEĞİŞTİRMEDEN gereksiz sabit gecikmeleri bul ve kaldır (ör. OVMF açılış menüsü
   zaman aşımı, sabit `sleep`, tuş enjeksiyonu aralıkları, ekran görüntüsünün gereğinden sık alınması). Her değişiklikte
   kapı 3× yeşil ve mutasyon hâlâ yakalıyor.
6. `calistir_codegen_bootstrap` ve derleyici kurulumunun kritik yoldaki payı: kendi ürününe gerek duymayan kapılar
   beklemeden başlasın; kaynak özetine bağlı önbellek varsa ölç, yoksa güvenli biçimde ekle (özet değişince geçersiz).

## D. Varsayılan kullanım ve gözlem
7. Koşucu ayarı depo dışı bir yerel dosyadan okunabilsin (ör. `~/.config/kemgu/kosucu`); `make test_tumu_hizli` bu ayar
   varsa bölünmüş takımı, yoksa yerel takımı koşar; koşucuya ulaşılamazsa yerelde koşar ve nedeni yazar.
8. Doluluk raporu: takım sonunda makine başına CPU doluluğu, boşta kalan süre, kritik yol ve "en çok bekleten 10 kapı".
9. ARM TCG kapılarının (`KOSUCU_ARM_TCG=1`) koşucuya taşınmasının faydasını ölç; faydalıysa yerleşime kat.

## E. Teslim
10. `belgeler/Test_Kosucu.md` güncel; hedef tablosu (taban / sonuç, iki makine ve yalnız Spark); mutasyon envanteri;
    iki ardışık yeşil tam takım + iki ardışık yeşil bölünmüş takım; `codex40_ilerleme.md`, `codex40_bulgular.md`; draft PR.

## Ek havuz
1. Koşucu sağlık denetimi: takım başında iki makinede araç sürümü, KVM, boş bellek ve disk; uyumsuzlukta açık hata.
2. Kapı süresi gerilemesi uyarısı: bir kapı geçmiş medyanının 1,5 katını aşarsa raporda işaretle.
3. Spark'ta aynı anda koşan ikinci bir takımı (başka ağaç) algılayıp iş sayısını ona göre azaltma.
