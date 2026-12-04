# CODEX GÖREVİ 22 — D7c2 alan gizliliği göçü (U045 → 0) · yük altında aralıklı ağ kâhinleri

Dalga 1'in kuralları geçerlidir (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5; yeniden oku). Ayrıca:
- Dalga 18'in test altyapısı kuralları: `test/calisma_dizini.sh`, `test/kapi_butce.tsv`, `test/kapi_haritasi.tsv`
  (`python3 tools/kapi/kapi_haritasi.py --yaz`), kapı-yüzey haritası (`python3 tools/kapi/yuzey_haritasi.py --yaz`),
  kapı kaydı (`test/olcum/kapi_disarida.tsv`, `python3 tools/kapi/kayit_denetimi.py`).
- Dalga 6'nın gerçek QEMU kâhin kuralı (`CODEX_GOREV_6.md` §0).

Soru sorma, durma. Bu görev **insansız** (`codex exec`) koşuyor: kimse sana cevap veremez. 60 dakika ilerleme
olmazsa takılmayı `otomasyon/chatgpt/codex22_bulgular.md`'ye yaz ve sonraki bölüme geç.

## ⏱ Çalışma biçimi
- Bölümler sırayla yapılır; bir bölüm bitince durma, rapor yazıp bekleme, sonrakine geç.
- Her bölümün sonunda: (1) bölümün kapılarını + sabotajlarını koş, (2) ayrı commit at:
  `SURUCU(codex): Dalga 22 bölüm N — ...` ya da `ALTYAPI(codex): Dalga 22 bölüm N — ...`,
  (3) `otomasyon/chatgpt/codex22_ilerleme.md`'ye kısa not: yapılan, ölçümler, sabotaj sonuçları, süre.
- **Her sabotajı gerçekten uygula ve çıktısını yaz.** Sessiz kalan sabotajda önce sabotajın gerçekten uygulandığını
  (`grep -c`), sonra korpusu/kâhini şüpheli say. Sabotajdan sonra ilgili `.o`'yu ve ikiliyi `rm -f` ile sil.
- Bölüm 3'ün sonunda ve teslimden önce tam takım: önce `ls -d build/*.?????? build/kemgu-py.*` artıklarını sil,
  sonra `make -k -j10 --output-sync=target test_tumu_olcum`. Kırmızı varsa kökünü bul; yük altında aralıklı olduğunu
  iddia ediyorsan kapıyı TEK BAŞINA en az 3 kez koş ve sonuçları yaz.
- Draft PR'ı yalnız tüm bölümler bittikten (ya da her biri için takılma notu yazıldıktan) sonra aç:
  `gh pr create --draft --base main`. **Auto-merge AÇMA. `gh pr ready` YAPMA.** PR açıldıktan sonra zorla gönderme.

---

## 0. Hedef

**(A) D7c2 göçü — Bölüm 2-4.** Mehmet kararı (2026-12-04): yapı alanları ileride **varsayılan gizli** olacak (T041'in
alan karşılığı). Kademeli göç: 1. adım D-919 ile main'de — başka bir dosya-modülündeki SAYDAM (`opak` olmayan) yapının
`genel` işaretsiz alanına modül dışından erişim **U045 uyarısı** verir (ölümcül değil, yalnız C `--check` stderr'inde).
D-920 (bu dalın ilk commit'i, Claude'un) uyarıya yapı ve alan adını ekledi:
```
uyari[U045]: yapi alani 'genel' degil: XhciIz.adim; alanlar varsayilan gizli olunca (D7c2) ...
  --> tests/drivers/usb/xhci_qemu_model_test.kem:41:17
```
Bu dalganın işi: dışarıdan GERÇEKTEN erişilen alanları tanımlarında `genel` olarak işaretlemek, böylece 2. adımda
(U045 → T045 hata) hiçbir şey kırılmasın. Söz dizimi (bkz. `test/moduller/nl_geo.kem`):
```
genel yapı Nokta { genel x: tam32; genel y: tam32; }
```

**(B) Yük altında aralıklı ağ kâhinleri — Bölüm 1 (LOOP G47).**

**Kapsam DIŞI (dokunma):**
- **Derleyici**: `src/`, `selfhost/`, `stdlib/` (kullanman serbest, değiştirmen değil). D-920 commit'ini değiştirme,
  geri alma. Derleyici kusuru bulursan `codex22_bulgular.md`'ye **C22-xxx** olarak yaz, etrafından dolan.
- **Derleyici fikstürleri**: `test/moduller/`, `test/cg_korpus/`, `test/check_korpus/` — buradaki U045'ler KASITLI
  (ör. `test/moduller/ana_alan_uyari.kem` uyarının kendi kapısıdır). Dokunma.
- `LOOP.md`, `DECISIONS_LOG.md` (D-numarası Claude merge anında verir), `donanim/tani` dalı.
- Yapıyı `opak` yapma, `opak` yapının alanını açma, alan adı/tipi/sırası değiştirme — yalnız `genel` ekle.
- Fiziksel makine, root/sudo, gerçek ağ taraması, iç diske yazma. Yalnız QEMU ve imaj dosyaları.

---

## 1. Bugünkü durum (Claude ölçtü — yine de kendin doğrula)

- Makine: DGX Spark (ARM64, 20 CPU), QEMU 8.2.2; x86 konukları TCG ile (yavaş). Worktree KISA yolda:
  `/home/msyrt/Desktop/kc22` (QMP soketi 108 baytlık `sun_path` sınırı). Temiz ağaçta önce `make -j10`.
- **U045 envanteri (main + D-920, `build/kemgu --check <dosya>` depo kökünden):** 250 dosya, **19 405 uyarı**,
  **133 yapı, 715 farklı alan**. En büyük yapılar: `XhciIz` 5733 · `GcYanit` 1616 · `Fat32Bpb` 1545 ·
  `XhciYetenek` 989 · `TusEsleme` 814 · `UsbUc` 790 · `KlavyeDurumu` 522 · `XhciOlay` 479 · `FatKayit` 435 ·
  `DizinGirdisi` 433 · `XhciOlayHalkasi` 414 · `UsbArayuz` 350. Tanımların dağılımı: `drivers/usb` 22 yapı,
  `drivers/fs` 17, `drivers/ag` 14, `drivers/acpi` 11, `drivers/nvme` 7, `tests/drivers` 6, `drivers/virtio` 6, …;
  6 yapı derleyici fikstürlerinde (kapsam dışı).
- ⚠ `--check` uyarıyı **içe aktaranın** konumunda basar; tanım başka dosyadadır. Yapı adından tanımı bul
  (`git grep -nE "yapı\s+(opak\s+)?<Ad>\b" -- '*.kem'`). Aynı adlı iki yapı varsa hangisinin içe aktarıldığını
  `kullan` satırından doğrula.
- ⚠ Modül yolu depo kökünden çözülür (`kullan drivers::usb::...`): `--check`'i **depo kökünden** koş.
- G47 ölçümleri (D-916/D-919 tam takımları, yük altında; tek başına 3/3 yeşil):
  - `calistir_bm_x86_ag_l3`: `tests/qemu/ag_l3_kahin.py:110` `assert len(sorgu)==2,len(sorgu)` → `AssertionError: 1`
    (pcap'te ES_IP için tek ARP sorgusu).
  - `calistir_bm_x86_tcp_verim_self_olcekli`: `tests/qemu/ag_tcp_kayip.py:46` `assert not p.bayrak&4,
    'Konuk RST gönderdi'` (`ag_tcp_secenek.py:142` `aktar(es,65536,600)` yolundan).

---

## Bölüm 1 — G47: yük altında aralıklı ağ kâhinleri

1. `ag_l3_kahin.py`: kâhinin NEDEN tam 2 ARP sorgusu beklediğini kaynaktan oku (ARP önbellek süresi, ping aralığı,
   senaryo). Sayıyı gevşetme; doğru değişmezi ölç: ör. "önbellek süresi dolmadan yeniden sorgu YOK" ve "süre dolunca
   yeniden sorgu VAR" — zamanlamaya değil olaya bağla. Değişmez yanlışsa (konuk gerçekten fazla/az soruyorsa) bu bir
   sürücü kusurudur: `drivers/ag/` altında onar.
2. TCP RST: yük altında konuğun neden RST gönderdiğini bul (zaman aşımı mı, pencere mi, yeniden iletim sınırı mı).
   Gerçek kusursa sürücüde onar; kâhin zamanlaması ise kâhinin süre bütçesini yükten bağımsız yap.
3. Yük altında ölçüm: `stress-ng` YOK varsa `python3 -c` ile 18 çekirdeği meşgul eden yük üret, kapıyı yük altında
   10 kez koş; önce/sonra kırmızı sayısını yaz.
4. Sabotaj: düzelttiğin değişmezi ihlal eden sürücü değişikliği → kapı KIRMIZI (gevşetmenin kapıyı kör
   bırakmadığını kanıtla).

## Bölüm 2 — U045 tavan kapısı (göçten ÖNCE)

1. `tools/kapi/u045_tavan.py`: depodaki tüm `.kem` dosyalarını (derleyici fikstür dizinleri hariç) depo kökünden
   `build/kemgu --check` ile tara; dosya başına U045 sayısını `test/olcum/u045_taban.tsv` (`dosya<TAB>sayı`) ile
   karşılaştır. Herhangi bir dosyada sayı ARTARSA ya da tabanda olmayan dosyada U045 çıkarsa kırmızı. Azalan
   dosyada tabanın güncellenmesini ister (bayat taban da kırmızı — D-534). `--yaz` tabanı yeniden üretir.
2. Kapıyı Makefile'a `calistir_u045_tavan` olarak bağla (`test_tumu`, `.PHONY`, `test/kapi_butce.tsv`, haritalar).
3. Sabotaj: bir sürücü dosyasına dışarıdan gizli alan erişimi ekle → kırmızı; geri al.

## Bölüm 3 — göç: USB + dosya sistemi (`drivers/usb`, `drivers/fs`, `tests/drivers/usb`, `tests/drivers/fs`)

- Uyarı listesinden (yapı.alan) yalnız **dışarıdan erişilen** alanları `genel` yap; erişilmeyen alanlara dokunma.
- Her alt dizin ayrı commit. Her commit'ten sonra: `calistir_u045_tavan` (`--yaz` ile taban azalır),
  `calistir_surucu_diff`, `calistir_check_genis`, `calistir_check_kapisi`, ilgili QEMU kapıları, ARM kapıları
  (paylaşılan `drivers/`).
- Bölüm sonunda tam takım.

## Bölüm 4 — göç: kalan her şey (`drivers/*`, `tests/*`, `test/ornekler`, `test/kullanici`, `runtime/mimari`)

- Aynı kurallar. Bitince kapsam içindeki U045 sayısı **0** olmalı; taban dosyası yalnız kapsam dışı fikstürleri
  içerir (ya da onlar zaten hariçse boş).
- Hedef: `--check` stderr'inde sürücü/test dosyalarından U045 kalmaması. Kalan varsa nedenini bulgular dosyasına yaz.

## Bölüm 5 — teslim

1. `codex22_ilerleme.md`: bölüm bölüm ölçümler, önce/sonra U045 sayıları (dizin başına), sabotaj çıktıları.
2. Tam takım yeşil (ya da her kırmızı için tek başına 3 koşum + kök notu).
3. Draft PR: başlık `Codex dalga 22: D7c2 alan gizliliği göçü (U045 → 0) + G47 ağ kâhinleri`, gövdede ölçümler.
   Auto-merge açma, ready yapma.
