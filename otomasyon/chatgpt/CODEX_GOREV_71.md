# CODEX GÖREVİ 71 — Paralel geliştirme altyapısı: üretilen dosyalar, çakışmasız kapı kayıtları, takım hızı

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 64 (takım hızı).

**Bağlam:** İki Codex dalgası artık PARALEL çalışıyor (kullanıcı onaylı deneme). Ölçülen sorun: çakışmalar kodda DEĞİL,
ortak/üretilen dosyalarda çıkıyor ve her biri bir CI turu (~45 dk) kaybettiriyor. Son 24 saatte yaşananlar:
- `tests/drivers/Makefile.drivers` sonuna iki dalga aynı yere blok ekledi → metin çakışması.
- `test/kapi_haritasi.tsv`'ye iki dalga aynı deseni ekledi → birleşme sonrası ÇİFT satır, `calistir_kapi_secici`
  "satır geçersiz" (CI iki platformda kırmızı).
- `boot/kabuk_yardim.dat`, `boot/kilavuz.dat`, `test/ornekler/kem_os_kilavuz_indeks.kem` (kılavuzdan üretilen) ve
  `belgeler/KAPI_YUZEY_HARITASI.md` birleşmede çakıştı/bayatladı; elle yeniden üretildi.
- Makefile tarifi değişince yüzey haritası bayat kaldı (CI kırmızı).
- `PYTHONPATH=a:b` Windows'ta çalışmıyor (`;`) — bir kapı Windows CI'da düştü.
Hedef: bu sınıfları YAPISAL olarak kapatmak + paralel yük altında takım süresini ölçüp iyileştirmek.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 71 dakikada ilerlemezse `codex71_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal dalga 70 dalının (`80d88b035c7d77026491a0821ea371b3f50cdbef`, kuantum sonrası kripto) üstünde başlar; dalga 70 PR'ı main'e
henüz girmemiş olabilir — beklenen durum. **Dalga 69 AYNI ANDA ayrı bir Codex oturumunda çalışıyor** (paralel, MAVLink):
`drivers/mavlink/**`, `tests/drivers/mavlink/**`, `tests/qemu/*mavlink*`, `belgeler/KEMGU_Drone_Baglantisi.md`, kabuk
`mavlink` komutlarına DOKUNMA. Bu dalga ortak altyapı dosyalarını (Makefile.drivers, kapı haritası) YENİDEN DÜZENLER;
dalga 69 bu dosyalara blok ekleyecek — bu beklenen tek seferlik çakışmayı Claude entegrasyonda çözer. Bunu kolaylaştırmak
için: taşıdığın blokların içeriğini DEĞİŞTİRME (yalnız yer değiştir), eski dosyada `include` satırları dışında içerik
bırakma, ve taşımayı TEK commit'te yap (commit mesajı: "altyapı: ... taşı (salt taşıma)"). Tam takımlar Spark'ta kilitle
sıraya girer; bekleme normaldir. Teslimden (son tam takımdan) önce `git merge origin/main`; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex71_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex71_bulgular.md`'ye **C71-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex71_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga71` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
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
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga71`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Üretilen dosyalar
1. Envanter: depoda bir kaynaktan ÜRETİLEN ve depoya işlenen tüm dosyaları bul (kılavuz .dat/indeks, yüzey haritası,
   envanterler, kapı kayıt türevleri, …): `tools/kapi/uretilenler.tsv` (hedef dosya, üretici komut, kaynaklar).
2. `make uretilenler_yenile` (hepsini yeniden üretir, idempotent) ve `calistir_uretilenler` kapısı (hepsi güncel mi;
   kırmızıda TEK satırlık çözüm: "make uretilenler_yenile"). Var olan tekil denetimler bu kapıya bağlansın (çift
   denetim yok). Sabotaj: her üretileni tek tek bayatlat → kırmızı.
3. `.gitattributes` + git birleştirme sürücüsü önerisi: üretilen dosyalarda birleşme çakışması yerine "ours + yeniden üret"
   (`tools/kapi/birlesim_sonrasi.sh`: birleştirmeden sonra üretilenleri yeniler, çift kapı haritası satırını SERT hata
   olarak raporlar). Gerçek bir iki-dal birleşmesiyle (geçici depoda) sına.

## B. Çakışmasız kayıtlar
4. `tests/drivers/Makefile.drivers`: dalga bloklarını `tests/drivers/mk/*.mk` dosyalarına TAŞI (dalga/konu başına bir
   dosya), Makefile.drivers yalnız ortak tanımlar + `include $(sort $(wildcard tests/drivers/mk/*.mk))`. Hedef adları,
   bağımlılıklar ve `test_tumu` üyeliği BİREBİR aynı kalmalı: taşıma öncesi/sonrası `make -pn` hedef listesi + her
   hedefin tarifi karşılaştırması (kâhin). Windows mingw32-make uyumu (wildcard/sort davranışı) ölçülsün.
5. `test/kapi_haritasi.tsv` → `test/kapi_haritasi.d/*.tsv` (dalga/konu başına) + okuyucuların hepsi (kapi_secici,
   yüzey haritası, kayıt denetimi, …) dizini okusun; ÇİFT desen dosyalar arasında da SERT hata (dosya:satır ikisini de
   göster). Aynı yöntemle sık çakışan diğer ekleme-yalnız tablolar (kapı kaydı, bütçe, `kapi_disarida.tsv` …) ölçülüp
   gerekirse bölünsün. Her bölmede okuyucu sabotajı (bir dosyayı okumazsa kırmızı).
6. Taşınabilirlik denetimi: Makefile/Makefile.drivers/mk tariflerinde `PYTHONPATH=…:…`, `/dev/fd`, `/tmp` sabit yolu gibi
   POSIX varsayımlarını tarayan kapı (`calistir_tarif_tasinabilir`); var olanları düzelt (Python tarafında `sys.path`
   betik içinden, `Path(__file__)` tabanlı). Windows'ta koşmayan kapılar açık ATLANDI satırı basmalı.

**→ 6. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## C. Takım hızı (paralel yük altında)
7. Ölçüm: tam takım tek başına ~20–22 dk, paralel Codex ara sınamaları sürerken 46–50 dk. `~/.kemgu_takim.gunluk`
   biçimindeki kilit günlüğünü (depoya kopyası yok; biçimi: `tarih saat aldı|bekliyor pid=N dizin`) okuyabilen ve kapı
   sürelerini `test/olcum/` kayıtlarıyla birleştiren bir rapor aracı (`tools/kapi/yuk_raporu.py`); hangi kapılar yük
   altında en çok uzuyor (QEMU TCG, derleme).
8. İyileştirme: QEMU kapılarının eş zamanlılığı için iş yuvası (jobserver uyumlu sınır, örn. `KEMGU_QEMU_YUVA`), ara
   sınamaların (`test_secili`) da aynı yuva sınırına uyması; ölçülebilir kazanç yoksa değişiklik YAPILMAZ, negatif sonuç
   yazılır.

## D. Küçük donanım bulgusu
9. G6 gerçek donanım günlüğünde HDA için önce `PCI_BAG 251 başlatılamadı HDA halkaları kurulamadı`, ardından ses sürücüsü
   kendi yolundan `HDA_ADIM 7 bagli` ve `PCI_BAG 251 bağlı`. Aynı aygıt iki yoldan bağlanmaya çalışılıyor. QEMU'da
   (`-device intel-hda -device hda-duplex`) yeniden üret, tek bağlama yoluna indir; açılışta `başlatılamadı` satırı
   çıkmamalı (kâhin + sabotaj). `drivers/usb/**` ve `ag_i219_*` dokunulmaz.

## E. Teslim
10. `git merge origin/main` → `## Son tam takım` (yeşil); `codex71_ilerleme.md`, `codex71_bulgular.md`; draft PR.

## Ek havuz
1. `tools/kapi/birlesim_sonrasi.sh`'ın entegrasyon betiklerine nasıl bağlanacağını anlatan kısa belge (`docs/`), Claude uygular.
