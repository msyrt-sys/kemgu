# CODEX GÖREVİ 38 — x86 test koşucusu: x86 QEMU kapılarını KVM'li ikinci bir makinede koşturma

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Geliştirme makinesi
DGX Spark **ARM64**: ARM konukları KVM ile koşar, x86 konukları TCG ile TAKLİT edilir. Ölçüm (Dalga 36 entegrasyonu,
`build/zaman.tsv`): tam takımda 259 kapının toplam süresi 177 dk; **x86 QEMU kapıları 151 dk (%85)**, ARM QEMU 5 dk,
derleyici/parite 21 dk. En yavaş 12 kapının 11'i x86 QEMU. Koşucu olarak kullanıcının **Windows 11 + WSL2 (Ubuntu 24.04)** çalışan AMD Ryzen 5 5600 masaüstü (6 çekirdek / 12 iş
parçacığı; KVM WSL2 içinde İÇ İÇE sanallaştırmayla) kullanılacak; ileride ayrı bir Linux makine de olabilir. Bu dalga, x86 QEMU kapılarını o makinede KVM ile, geri kalanını Spark'ta
**eş zamanlı** koşturan altyapıyı kurar. Makine henüz YOK: her şey koşucu olmadan da çalışmalı ve uzak yol, aynı makinede
taklit edilen bir koşucuyla sınanmalı (aşağıda).

**Güvenlik ve sınırlar:** Gerçek bir uzak makineye bağlanma, SSH anahtarı üretip bir yere yükleme, kullanıcının `~/.ssh`
dizinini değiştirme YOK. Uzak yürütme bir **taşıma soyutlaması** arkasındadır (`KOSUCU=yerel` | `KOSUCU=ssh://kullanici@ana`
| test için `KOSUCU=sahte:<dizin>`); `ssh://` yolunun gerçek bağlantısını kullanıcı makine gelince kendisi dener. `sahte:`
taşıması aynı makinede ayrı bir çalışma dizininde ayrı süreçlerle koşar ve uzak yolun tüm aşamalarını (eşitleme, derleme,
koşma, sonuç geri alma, zaman aşımı, bağlantı kopması) sınar. root/sudo YOK; koşucu kurulum betiğini kullanıcı çalıştırır.

**KAPSAM:** `Makefile` (kapı listesi ve paralel düzen — kapıları SİLME/ATLAMA), `test/**/*.sh`, `tests/**`, `tools/**`,
`belgeler/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`), işletim sistemi
kaynakları (`test/ornekler`, `runtime`, `drivers` — bu dalga yalnız test ALTYAPISI; bir kâhin KVM altında zamanlama
varsayımı yüzünden kırılıyorsa kâhini düzelt, çekirdeği değil), derleyici fikstürleri, `LOOP.md`, `DECISIONS_LOG.md`,
`CLAUDE.md`, fiziksel makine, dış ağ. Kusurları `codex38_bulgular.md`'ye **C38-xxx**.
**Derleme belleği** tavanlarını ve **hiçbir kapının eşiğini** gevşetme; KVM'de bir eşik yeniden ayarlanacaksa ölçüm + gerekçe
bulguya yazılır ve TCG değeri korunur (eşik konak hızlandırıcısına göre seçilir).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex38_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-37 ile aynı — doğru uygulandı, sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kapının ayırt edici olduğunu gösteren bilinçli hata enjeksiyonu)
  + ayrı commit + `codex38_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yerel kipte), sonuç `## Ara tam takım N` başlığıyla. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- **Kapı kümesi DEĞİŞMEZ:** bölmeden önce ve sonra koşulan kapı adlarının kümesi birebir aynı olmalı (`kapi_secici`/`kapi_butcesi`
  ile denetle). Bir kapı uzakta da yerelde de "atlandı" olursa bu bir kırmızıdır.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga38`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Hızlandırıcı seçimi
1. Tüm QEMU başlatma noktalarının envanteri (Makefile tarifleri, `test/*.sh`, `tests/qemu/*.py`): hangi mimari, hangi
   `-accel`/`-cpu`/`-machine`. Tek bir yardımcı (`tests/qemu/hizlandirici.py` + kabuk eşleniği): konak mimarisi konuğunkiyle
   aynı VE `/dev/kvm` okunup yazılabiliyorsa KVM (`-accel kvm -cpu host` ya da kapının gerektirdiği sabit CPU modeli), değilse
   TCG. `KEMGU_HIZLANDIRICI=tcg` zorlaması. Seçilen hızlandırıcı her kapının günlüğüne yazılır.
2. Bugünkü davranış Spark'ta BİREBİR korunur (ARM → KVM, x86 → TCG); ölçüm: tam takım öncesi/sonrası kapı listesi ve
   sonuçları aynı. Birim testi: yardımcı, sahte `/proc/cpuinfo`/`uname` ve sahte `/dev/kvm` ile dört durumu doğru seçer.
3. KVM altında zamanlamaya duyarlı kâhinler: TCG'ye göre ayarlanmış beklemeler (ör. açılış süresi kararları, zamanlayıcı Hz
   bantları) envanteri. Bu dalgada x86 KVM yok; ama ARM kâhinleri zaten KVM'de koşuyor — aynı desenleri x86 kâhinlerinde
   hızlandırıcıya göre eşik seçen ortak yardımcıya taşı. Eşikleri gevşetme.

## B. Kapı bölme
4. Kapı sınıflandırması: her `test_tumu` kapısı `x86-qemu` / `arm-qemu` / `derleyici` / `diger` sınıfında (Makefile'da tek
   bir tablo; yeni kapı eklenince sınıfsız kalırsa `kapi_butcesi` kırmızı). Ölçüm tablosu `build/zaman.tsv` sınıf sütunu alır.
5. `make test_tumu_bolunmus KOSUCU=...`: `x86-qemu` sınıfı koşucuya, kalanı yerelde, ikisi EŞ ZAMANLI. Sonuçlar tek rapora
   birleşir (kapı başına konum + hızlandırıcı + süre). Herhangi bir taraf kırmızıysa toplam kırmızı; koşucu yoksa ya da
   ulaşılamıyorsa tüm kapılar yerelde ve bu durum ADIYLA bildirilir (sessiz geçiş YOK).
6. Eşitleme: koşucuya aynı commit'in ağacı (git paketi ya da rsync), koşucuda `make` (kendi derleyicileri) ve yalnız seçili
   kapılar; sonuç günlükleri ve `zaman.tsv` geri alınır. Kaynak ağacı kirliyse (commit'lenmemiş değişiklik) bu fark da taşınır
   ve raporda işaretlenir.

## C. Taklit koşucu ile sınama
7. `KOSUCU=sahte:<dizin>` taşıması: ayrı dizinde ayrı süreç ağacı, ağ yok; uzak yolun tüm adımları aynı kodla. Kapı:
   `test_tumu_bolunmus KOSUCU=sahte:...` Spark'ta yerel `test_tumu` ile AYNI kapı kümesini AYNI sonuçla verir.
8. Hata yolları: koşucu yarıda ölür, zaman aşımı, eşitleme bozulur, koşucuda `make` kırmızı, farklı commit → her biri açık
   ileti ve kırmızı; mutasyon denetimi her yol için.
9. Paralellik: koşucu tarafında iş sayısı (`-j`) çekirdek sayısı ve BELLEK'ten seçilir (her QEMU kapısının konuk belleği
   tablodan okunur; toplam bellek sınırını aşmayacak paralellik). Ölçüm ve seçim mantığı birim testli.

## D. Koşucu kurulumu ve belgeler
10. `tools/kosucu/kur.sh` (kullanıcı koşucuda sudo ile çalıştırır; bu dalgada ÇALIŞTIRMA; hedef Ubuntu 24.04, WSL2 ve çıplak
    Linux ikisi de): Ubuntu paketleri (clang/llvm/lld
    sürümleri Spark'takiyle aynı ana sürüm, qemu-system-x86, ovmf, python3, gerekli Python modülleri), `kvm` grubu, depo
    klonu. `tools/kosucu/dogrula.sh`: sürüm eşleşmesi, `/dev/kvm`, bellek/çekirdek, örnek bir x86 kapının KVM ile koşması.
    Kâhin: betiklerin `shellcheck` temizliği (varsa) ve `--kuru` kipinde basılan komut listesinin beklenenle aynı olması.
11. `belgeler/Test_Kosucu.md`: Windows 11 + WSL2 kurulumu (`.wslconfig`: `nestedVirtualization=true`, `networkingMode=mirrored`,
    bellek/işlemci payı; WSL içinde `sshd` ve Spark'tan erişim; Windows uyku/güncelleme ayarları) ve çıplak Linux kurulumu, Spark'tan SSH erişimi (kullanıcı kendi anahtarıyla), `make test_tumu_bolunmus`,
    sorun giderme, hangi kapıların nerede koştuğu.
12. Codex/entegrasyon betikleri için: `KOSUCU` ortam değişkeni tanımlıysa bölünmüş takım, yoksa yerel — `otomasyon/` altındaki
    örnek betiklerde ve belgede.

## E. Ölçüm ve kararlılık
13. `build/zaman.tsv` raporu: sınıf başına toplam, kritik yol (en uzun tek kapı), paralellik verimi; `test_tumu_olcum` çıktısına
    "yerel / bölünmüş" satırı.
14. Yük altında aralıklı kırmızılar (LOOP G56 `x86_usb_cikar_tak`, G50 `tcp_kayip`): yük-duyarlı bekleme ortak yardımcısı
    hızlandırıcıyı ve konak yükünü dikkate alır; 3× tek başına + 1× yüklü (paralel tam takım sırasında) ölçüm.

## F. Teslim
15. `make test_tumu` (yerel) davranışı ve kapı kümesi değişmedi kanıtı; bölünmüş takım `sahte:` ile iki ardışık yeşil.
16. Mutasyon envanteri; iki ardışık tam takım; `codex38_ilerleme.md`, `codex38_bulgular.md`; draft PR.

## Ek havuz
1. Koşucuda ARM konukları da TCG ile çalışabilir (yalnız yük dengesi için; varsayılan kapalı).
2. Kapı süresi geçmişinden (önceki `zaman.tsv`) en uzun kapıları önce başlatan sıralama (kritik yolu kısaltır).
3. İkinci bir koşucu (birden fazla `KOSUCU`) — sınıf içinde dağıtım.
