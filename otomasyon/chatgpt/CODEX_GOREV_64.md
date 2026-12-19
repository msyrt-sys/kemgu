# CODEX GÖREVİ 64 — Test altyapısı: tam takımın konak tarafı maliyeti (profil + önbellek), kuyruk engelleri, KVM uyumu

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Tam takım Spark'ta
~24 dk (264 kapı, kapı toplamı ~3 sa 40 dk, -j10). Claude'un 19.12 ölçümleri (ham veri: `build/zaman.tsv`,
`build/kosucu/sure-gecmisi.json`, PR #487 ve #490 açıklamaları):

- **x86 QEMU kapılarının süresi konuk emülasyonundan GELMİYOR.** Aynı 63 kapı KVM'li x86 koşucuda (i5-10500T, -j6) Spark
  TCG'ye göre medyan 1,03× sürdü; `bm_x86_kaynak_editor_bolum_c_*`, `bm_x86_dosyalar_bolum_*_gezgin*` koşucuda 2,7–3×
  YAVAŞ (Spark ~100 sn, koşucu ~290 sn). Süre konak tarafı işten geliyor (derleme, imaj kurma, Python kâhinleri,
  ekran görüntüsü karşılaştırma, sabit beklemeler) — hangisi olduğu ÖLÇÜLMEDİ.
- **Kuyruk engeli:** son dalga 61 takımında `calistir_codegen_bootstrap*` ve `calistir_bm_x86_disk` ancak 21,1. dakikada
  başladı (Makefile'da `TEST_TUMU_ERKEN_KAPILAR` ile en başa alınmış olmalarına rağmen) ve takımın son ~3 dakikasını
  tek başına taşıdı; aynı anda onlarca kısa kapı 21,1'de toplu bitti. Kapı işi / 10 yuva alt sınırı ~21,9 dk.
- **KVM uyumu:** `calistir_bm_x86_smp_bellek` KVM'de kırmızı: `tests/qemu/surec_kahin.py:357 assert toplam == 53137`,
  KVM'de toplam 53138 (`boş=44971, ELF=8112, NIC=43, EFI=12`).
- `calistir_bm_x86_acilis_suresi` çekişmede 12,5 dk'ya uzayabiliyor (sessiz yeniden ölçüm, D-794).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 64 dakikada ilerlemezse `codex64_bulgular.md`'ye kısa not yazıp geç.
**Hız işi kapı GÜCÜNÜ azaltamaz:** hiçbir kapı silinmez/atlanmaz/inceltilmez, hiçbir eşik gevşetilmez, kâhin kapsamı
düşmez. Her hızlandırma için önce/sonra ölçümü ve "aynı kusuru hâlâ yakalıyor" sabotajı zorunludur. Önbellek, girdisi
değişince GEÇERSİZLEŞMELİ (anahtar = tüm girdilerin özeti) — bayat önbellek sahte yeşil üretir; bunun negatif testi şart.

**DALGA TABANI:** Bu dal, dalga 63 dalının (`7b5d692f579c3808d798f6007699b2b3a3568c66`) üstünde başlar; dalga 63 PR'ı henüz main'e birleşmemiş olabilir —
bu BEKLENEN durumdur (dalgalar üst üste bindiriliyor). Teslimden (son tam takımdan) önce `git merge origin/main` yap;
rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex64_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-63 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex64_bulgular.md`'ye **C64-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex64_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga64` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
  `test/kapi_haritasi.tsv`'ye doğru kapılarla ekle (`python3 tools/kapi/kapi_haritasi.py --yaz`), seçiciyi yeniden koş.
  Notta seçilen kapı sayısını ve rc'yi yaz.
- **TAM TAKIM BU DALGADA YALNIZ İKİ KEZ:** (1) 10. bölümden hemen sonra `## Ara tam takım 10`; (2) teslimden önce,
  `git merge origin/main` sonrasında `## Son tam takım`. İkinci onay takımını entegrasyon betiği koşar — "iki ardışık
  yeşil tam takım" ARTIK İSTENMEZ. Kırmızı tam takımdan sonra: kırmızı kapıları tek başına düzelt/koş, sonra BİR tam takım
  daha (bu durumda üçüncü takım serbesttir). Aynı anda birden fazla tam takım koşma. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga64`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Ölçüm (ÖNCE BU — tahminle optimizasyon YASAK)
1. Konak tarafı profil aracı `tools/kosucu/profil.py`: bir kapıyı koşarken alt süreçleri (derleyici, clang/lld, qemu,
   python kâhini, mtools/mkfs, sleep) türüne göre toplam duvar ve CPU süresiyle ayır (`/proc` örnekleme veya `strace -f -c`
   yoksa `perf`süz yöntem; kök gerekmez). En yavaş 25 kapı için tablo: `docs/drivers/codex64_profil.md`.
2. Kapılar arası TEKRARLANAN iş envanteri: aynı girdiden aynı çıktıyı üreten derleme/imaj adımları (ör. her kapıda yeniden
   derlenen ortak çekirdek, aynı FAT imajı, aynı kullanıcı ELF'leri). Kaç kez, toplam kaç sn.
3. Sabit beklemeler (`sleep`, sabit zaman aşımı döngüleri) envanteri: koşul-tabanlı beklemeye çevrilebilecek olanlar.
4. 21,1. dakika engeli: `TEST_TUMU_ERKEN_KAPILAR` neden geç başlıyor — önkoşul zinciri, kilit (`tools/kapi/kilitli.py`),
   `.NOTPARALLEL`/sıra-yalnız önkoşul, FORCE? Kanıtla (zaman.tsv) ve kök nedeni yaz.

## B. Azaltma (her biri ayrı commit + önce/sonra + sabotaj)
5. A4 engelini kaldır (kapı davranışı değişmeden); takım duvar saatinde kazancı ölç.
6. A2'deki en büyük tekrarlanan işleri içerik-adresli önbelleğe al (`build/` altında; anahtar = girdi dosyalarının + aracın
   + bayrakların özeti). Negatif test: girdi değişince önbellek kullanılmaz (sabotaj: anahtardan bir girdiyi çıkar → test
   kırmızı).
7. A3'teki sabit beklemelerden güvenli olanları koşul-tabanlıya çevir (üst sınır aynı kalır).
8. Python kâhinlerinde ölçülen sıcak noktalar (ör. piksel karşılaştırma) — algoritmik iyileştirme, sonuç bit-bit aynı.
9. `uzun_once.py` (PR #487) sıralamasını alt ağaç süresiyle doğrula; gerekirse kapı grupları için kritik yol tahmini.
10. `calistir_bm_x86_acilis_suresi` çekişme davranışı: sessiz yeniden ölçüm sayısının üst sınırı ve rapora yazılması.

**→ 10. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı) — önceki takımla duvar saati karşılaştırması.**

## C. KVM uyumu
11. `smp_bellek` sayfa toplamı: 53137 sabiti neye dayanıyor? KVM/OVMF bellek haritası farkıysa kâhin toplamı sabit
    yerine ölçülen bileşenlerden (boş + ELF + NIC + EFI + kabuk) DOĞRULASIN; KEMGU kusuruysa (bir sayfa sızıntısı)
    kusuru bul. `KEMGU_HIZLANDIRICI` ile iki kipte de kâhin. KVM Spark'ta ARM içindir; x86 KVM sınaması Claude'un
    koşucusunda yapılacak — `docs/drivers/codex64_kvm.md`'ye Claude için koşturma adımlarını yaz.
12. Diğer sabit sayılı kâhinlerin (toplam sayfa/bayt/çevrim) envanteri: hızlandırıcıya duyarlı olanlar.

## D. Teslim
13. `belgeler/Test_Kosucu.md` ve `belgeler/KEMGU_Test_Altyapisi.md`: profil aracı, önbellek kuralları (anahtar, geçersizleşme,
    temizleme), ölçülen kazanç tablosu.
14. `git merge origin/main` → `## Son tam takım` (yeşil) + önceki takımla duvar saati/kapı toplamı karşılaştırması;
    `codex64_ilerleme.md`, `codex64_bulgular.md`; draft PR.

## Ek havuz
1. `test_tumu_olcum` raporuna "konak tarafı süre dağılımı" bölümü (profil.py özetinden).
2. Kapı başına `build/` disk yazımı envanteri (en çok yazan 20 kapı) ve gereksiz kopyaların azaltılması.
3. Seçicinin (`make test_secili`) eşlenmeyen dosya oranı: son 10 dalganın yeni dosyalarından kaçı tam takıma düşürdü; harita
   eksiklerini kapat.
