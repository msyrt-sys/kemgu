# CODEX GÖREVİ 109 — 1.0 kabul provası: temiz kurulum, uzun masaüstü oturumu, bağlantı dayanıklılığı, takımın kısaltılması

**1.0 ölçütü: H5 (günlük kullanım), H6 (masaüstü), H7 (ARM64), H8 (belgeler ve kurulum)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex109_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 120 dakikada bitmezse o anki sonucu yaz, sonrakine geç; yarım kalan madde ağacı kırık bırakmaz.

**DALGA TABANI:** `codex/dalga109` dalının ilk commit'i (Dalga 108 + `entegre/110`). `make test_secili TABAN=` için bu commit'in karmasını kullan. Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Yalnız QEMU içi ağ.

**MAKİNE PAYLAŞIMLI:** `make` en çok -j3, aynı anda en çok 3 QEMU. Tam takım KOŞMA; dokunduğun kapıları tek tek koş. Elle koştuğun her program `~/sinirli.sh <komut>` (8 GB sınır) ile koşar. Süre ölçümü yük ortalaması 20'nin üstündeyken karar vermez, "ÖLÇÜLEMEDİ" yazılır.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kdl_bolge.*`, `runtime/kdl_dizi.inc`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `runtime/mimari/x86_64/kullanici/kem_kullanici_arac.kem`, `runtime/mimari/arm64/kullanici/kem_llvm.kem`, `test/kullanici/parcalar/ir_elf.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/bellek_bitti`, `test/altin`, `test/uretken_acik`, `tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, telefon/Termux kılavuzu, ARM64 `sunucu http` komutu (LOOP G240), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. (Bunlarda başka işler sürüyor.)
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C109-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `linker/user-*.ld`, `test/ornekler/**`, `test/kullanici/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi,donusum}/**`, `docs/drivers/codex109_*`, `test/kapi_haritasi.d/109-*.tsv`, `belgeler/` altındaki kurulum ve kullanım kılavuzları ile `belgeler/Surum_Notlari_1.0.md` (tek sürüm notu dosyası), `otomasyon/chatgpt/**`, üretilen haritalar. `Makefile`: yalnız D bölümünün gerektirdiği satırlar.

## A. Temiz makineden kurulum provası (H8) — ana teslim
1. Kurulum kılavuzunu okuyan bir araç: kılavuzdaki her komut bloğu sırayla, **boş bir ev dizini ve yeni bir klon** içinde (yalnız `git clone --no-hardlinks` ile yerel depodan; ağ yok) aynen koşar: tohumdan derleme → ilk program → çekirdek imajı → QEMU'da ağdan açılış → kabuk → masaüstü. `sudo` ya da gerçek aygıt isteyen bloklar kılavuzda işaretlidir ve araç onları koşmaz, SAYARAK yazar. Kılavuzda olmayan hiçbir adım araçta gizlenmez: eksik adım kılavuza yazılır.
2. Kullanım kılavuzu: anlatılan her kabuk komutu ve her masaüstü adımı bir kapıyla eşli mi? Eşsiz olanların listesi; koşulabilenler `calistir_kilavuz`a eklenir. Komutun `yardım` metni, kılavuz ve davranış üçü de aynı seçenekleri göstermeli; ayrışanları onar.
3. Sık karşılaşılan sorunlar bölümü: ağ yok, imza uymuyor, bellek yetmiyor, ekran modu yok, USB klavye yok. Her biri QEMU'da gerçekten üretilir; ekrandaki ileti kılavuzdakiyle aynı ve ne yapılacağını söylüyor olmalı.
## B. Masaüstünün uzun oturumu (H6)
4. `tools/yuk/masa108.py` ile **8 saatlik** QEMU oturumu (arka planda, tek QEMU; ötekiler bu sürede sürer). Sonda yığın, çerçeve, FD ve gecikme eğimi; panik 0. Kırmızıysa kökü bul, onar, en az 2 saat yinele.
5. Aynı 39 denetim ve pencere işlemleri ARM64'te (RAMFB, 1 ve 4 vCPU). İki mimarinin bölge karmaları aynı çözünürlükte eşit; ayrışan her bölge açıklanır ya da onarılır.
6. Uygulama kapanışı ve hata yolları: her uygulama açıkken bellek azalırsa, dosya silinirse, `/ram` dolarsa ne olur? Beklenen: anlaşılır ileti, masaüstü ayakta, kaybolan veri yok.
## C. Bağlantı ve aygıt dayanıklılığı (H5)
7. Ağ bağının kopması ve geri gelmesi (QEMU `set_link`): açılışta, DHCP sürerken, kira yenilenirken, açık TCP oturumunda, büyük dosya alırken; I219 (e1000e) ve virtio, iki mimari. Beklenen: kullanıcı müdahalesi olmadan yeniden kullanılabilir ağ, sızıntı 0, 100 kop-bağla turu.
8. USB klavye/fare çıkar-tak (LOOP G56: yük altında tek görülen kırmızı): kökü bul; 50 tur, basılı kalan tuş ve kaybolan tuş 0.
9. ARM64'te BSP'nin AP dilimini dönerek beklemesi (LOOP G241): AP hesap yaparken BSP kabuk girdisine yanıt versin. Kanıt: 4 vCPU, iki hesap işi varken tuş gecikmesi ortancası, önce/sonra; `smp_queue` ve kilit kapıları yeşil.
## D. Takımın kısaltılması (H1, H5)
10. LOOP G80: birçok QEMU kapısı `kemgu` ve `codegen` için iki tur koşuyor, ikisi artık **aynı ikili** (`cmp`). Envanterini çıkar; ikinci turu kaldır. Şartlar: iki ikilinin eşitliğini sınayan tek kapı kalır; hiçbir farklı girdi, sabotaj ya da kip kaybolmaz (önce/sonra denetim adları tabloda bire bir eşli); kazanılan süre ölçülür.
11. LOOP G190: geniş takım hiçbir akışta koşmuyor. `tools/kosucu` altında parçalara bölünmüş, kaldığı yerden süren, sonucu tek tabloya yazan komut; `dalga42-saglamlik` dayanıklılık sınıfına. Alt hedefleri zaten sayan üst adlar (`dalga62-qemu`, `calistir_bm_x86_rtc_stres`) iki kez koşmaz.
## E. ARM64 kart hazırlığı (H7; fiziksel iş YOK)
12. Raspberry Pi 4 imajı: `raspi4b` QEMU'sunda açılış, seri kabuk, çok çekirdek; SD kart içeriğini üreten komut (yalnız `build/` altına dosya); gerçek kartta koşulacak denetim listesi (seri bağlantı, beklenen ilk 20 satır, `smp_queue` ve bariyersiz ikizi). QEMU'nun ölçemediği her madde "yalnız kartta" diye işaretli.
## F. Teslim
13. Kısa kapılar `test_tumu`ya (toplam artış en çok 3 dakika), uzunlar `test_dayaniklilik`e. `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı, kapı haritası kaydı. **Ön koşullar QEMU'nun varlığına göre DEĞİŞMEZ** (`tests/drivers/mk/107-pxe.mk`de böyle bir satır CI'da haritayı ayrıştırdı); QEMU'suz makinede kapı tarif içinde "ATLANDI" der. PATH'te qemu yokken `calistir_uretilenler` de yeşil olmalı. Her onarımın sabotajı tek betikte. Dalga 103–108 kapıları ve `calistir_kilavuz` yeşil.
14. `docs/drivers/codex109_ilerleme.md`, `docs/drivers/codex109_bulgular.md`; taslak PR.

## Ek havuz (yalnız 1–14 bittiyse)
1. LOOP G121: `calistir_kem_os_x86` QEMU yokken sert hata verdiği için takım dışında; kuralına uydur ve bağla. 2. LOOP G73: `calistir_x86_bolum_kesinti` KVM'de 83 sn, TCG'de 13 sn; nedenini ölç. 3. ARM64 ilk pencere ve tuş gecikmesi için x86'daki (dalga 108 D) ölçümün eşi.
