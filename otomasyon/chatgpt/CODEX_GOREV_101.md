# CODEX GÖREVİ 101 — Çekirdekte eşzamanlılık: kesme, görev, kanal ve yük altında ara sıra düşen kapılar

**1.0 ölçütü: H5 (24 saat dayanıklılık) ve H3 (garantiler çekirdekte)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex101_bulgular.md`'de "1.0 sonrası" başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 75 dakikada bitmezse o anki sonucu yaz, sonrakine geç.

**DALGA TABANI:** `origin/entegre/97` (dalga 97–99 ve D-1060 çekirdek ayırıcı onarımı içinde). Teslimden önce `git merge origin/main`; rebase YOK. Auto-merge ve `gh pr ready` YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.

**MAKİNE YÜKLÜ:** `make` en çok -j2, aynı anda en çok 2 QEMU. Tam takım KOŞMA; dokunduğun kapıları tek tek koş.

**DOKUNMA:** `selfhost/`, `tohum/`, `stdlib/`, `src/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/altin`,
`tools/{altin,derleme,tohum,kural}/`, `belgeler/dil/`, `belgeler/kitap/`, `belgeler/KEMGU_1.0_Hedefi.md`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Dalga 100'ün alanı: masaüstü uygulamaları ve `tests/qemu/masa*.py`.
Derleyici ya da ayırıcı kusuru: onarma, en küçük programıyla **C101-xxx** kaydı.

**KAPSAM:** `drivers/**`, yukarıda yasaklanmayan `runtime/**/*.kem`, `boot/**`, `test/ornekler/**`, `tests/qemu/**`, `tests/drivers/**`, `tools/{yuk,kosucu,kapi}/**`, `docs/drivers/codex101_*`, `test/kapi_haritasi.d/101-*.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Envanter (önce; kod yazmadan)
1. Kesme işleyicisi ile görev kodunun, iki görevin ya da iki çekirdeğin birlikte eriştiği her çekirdek değişkeni ve halka için tablo: kim yazar, kim okur, ne korur (kilit, kesme maskesi, atomik, tek yazar), hangi kapı sınar.
   Koruması olmayan ya da "tek yazar" varsayımı kodda denetlenmeyen satır "açık"tır. ARM64 ve x86 ayrı sütun. `tools/smp_ap_erisim.py` ve dalga 99 tabloları başlangıçtır; yeniden yazma, tamamla.
## B. Kesme girişinde kayıt durumu
2. Kesme ve istisna girişinde kesirli sayı/vektör yazmaçları (x86 XMM + MXCSR, ARM64 V0–V31 + FPSR/FPCR) saklanıyor mu, ölç: görev uzun kesirli ve `vektör` hesabı yaparken 1 kHz kesme; işleyici de aynı yazmaçları bilerek bozar. Sonuç kesmesiz
   koşuyla bit bit aynı olmalı. Bozuluyorsa onar; işleyicinin bu yazmaçları hiç kullanmadığı kanıtlanabiliyorsa (nesne dosyası taraması) saklamak yerine o taramayı kalıcı kapı yap. Seçimin talimat bedelini yaz.
3. İç içe kesme, yığın taşması ve kesme yığını: her görev ve kesme yığınının en derin kullanımı ölçülür, taşmada sessiz bozulma yerine panik görülür.
## C. Kanal ve görev
4. Çekirdek `kanal`ı: bir ve iki gönderen, bir ve iki alıcı, dolu/boş kuyruk, kapanan uç; her birinde ileti kaybı, yineleme ve sıra ölçülür (sıra numaralı ileti, en az 100.000). Tasarım tek gönderense ikinci gönderen sessizce ileti kaybetmemeli:
   çok gönderenli yap ya da açık hata ver. Dilin izin verdiği her kullanım doğru çalışmalı (`belgeler/dil/`deki eşzamanlılık bölümü ölçüttür).
5. Görev yaşam döngüsü: 100.000 başlat/bitir/birleştir turunda yığın, bölge ve görev yuvası sayısı başa döner; birleştirilmeyen görev, hata ile biten görev, görev yuvaları doluyken başlatma.
6. Çok çekirdek: kilit, semafor ve bariyer için aynı turlar iki ve dört çekirdekte; ölü kilit bekçisi hangi görevin neyi beklediğini yazar.
## D. Yük altında ara sıra düşen kapılar (kök neden; süre sınırını büyütmek onarım SAYILMAZ)
7. LOOP'taki G50 (`calistir_bm_x86_tcp_kayip`: konuk sayacı 132, pcap 131), G56 (`calistir_x86_usb_cikar_tak`: PS/2 tuşu tüketilmedi), G76 (`calistir_usb_yuk`, `calistir_tcp_coklu`: S5 kapanmadı), G90 (`calistir_arm_smp`: TIK HATA) ve
   `calistir_bm_x86_http` (25.12 takımında `Tüketilen tuş apostrophe: 8 sn`). Her biri için: konağı yavaşlatarak (`taskset` ile tek çekirdekte QEMU + yük üreten süreç) yeniden üret, hatanın üründe mi testte mi olduğunu
   kanıtla, kökünü onar, onarımdan sonra aynı baskıda en az 20/20 yeşil göster. Üretemiyorsan denenen baskıyı ve sayıyı yaz.
8. Aynı kalıbı taşıyan öteki kapıları tara (duvar saatiyle bekleyen, olayı sabit süre sonra yollayan): `tests/qemu/tus.py` ve `bekle.py` tek yoldur; sapanları taşı.
## E. Teslim
9. Kısa kapılar `test_tumu`ya (toplam artış en çok 3 dakika), uzunlar `test_surucu_genis` ya da `test_dayaniklilik`e. Yeni kapının `kapi_sinifi_*:` satırı, `tools/kosucu/bellek.tsv` satırı ve kapı haritası kaydı olur
   (`calistir_kapi_butcesi`, `calistir_kapi_kayit`). Her onarımın sabotajı tek betikte.
10. `docs/drivers/codex101_ilerleme.md`, `docs/drivers/codex101_bulgular.md` (A tablosu dolu hâliyle); taslak PR.

## Ek havuz (yalnız 1–10 bittiyse)
1. Aynı eşzamanlılık turlarının 8 saatlik hâli `test_dayaniklilik`te. 2. ARM64 KVM ile dört çekirdekte aynı turlar. 3. Kesme gecikmesinin dağılımı (p50, p99, en çok) iki mimaride.
