# Dalga 120 ilerleme kaydı

28.12.2026, İstanbul. Çalışma dalı `codex/dalga120`. İlk commit `dbfd0239`, üstü yalnız görev metniyle ayrılan Dalga 116 tabanı `b20592e1`. Bölüm seçimi için `make -j1 test_secili TABAN=dbfd0239`. Tam takım ve geniş takım çalıştırılmadı. Fiziksel bağlantı yok.

## A · H6

- Üründe `ks_masa_muhurle` imzalı `KEMGU/MASA.CFG` içinden otomatik açılışı seçer. `ksv_masa_hazir` boyutu ve `ksv_masa_bolgeleri` RGB karmalarını bildirir. `ksv_kayit_komut` olayları kuyruğa koyar. `tools/g6/kabul.py` açılışta kabuğu, `tools/kosucu/kabul87_kos.py` isteğe bağlı seri olayları izler. `tools/yuk/masa107.py` iki terminali karşılaştırır. Altı uygulamanın bağımsız beklentileri, sıralı iletim ve kayıp kararı eksikti.
- Yalnız geçici kabul derlemesinde bu kuyruğa olay eklenir. Okuma, masaüstü tekrar olay bekleyene dek ertelenir. İç disk ve USB yazma girişimleri blok sayacından sonra reddedilir. İmzalı kök salt okunur. Ürünün kaynak ve derleme tarifleri değişmedi. [Fiziksel prova tarifi](codex120_g6_kosu.md).
- 15.16 · `make -j1 calistir_masa_kabul120` 112,30 sn. q35 OVMF, e1000e, xHCI, PXE, 1 vCPU 800×600 ve 6 vCPU 1024×768. Her açılışta 21 gerçek GOP bölgesi ve ayrıca konuk belleğinde 4 boyut × 2 biçim, satır başına 13 dolgu pikseli. QMP iki açılışta da NVMe 5, USB 19 okuma, yazma 0. Karma, odak sırası, Türkçe glif ve yazma sabotajları sağlaması yenilenince kırmızı. Satır kaybı, bozuk sağlama ve yarım kayıt ölçülmedi.
- 15.17 · Bölüm seçimi 5 hedef. Köprü 322 test, kayıt 930 kapı, QEMU belleği 248 kapı. Koşucu 58 birim testinde ShellCheck kurulu olmadığı için bir koşullu atlama. Seçim güncellenmemiş iki haritada durdu (rc 2). Üretilenler yenilendikten sonra D bölümünde tekrarlandı.
- 15.23 · `tests/qemu/kabul120.py --dakika 10 --imaj build/uzun120` ile kurulan imaj aynı `prova` işlevinde 6 vCPU ve 1024×768 ile çalıştı. `tools/kosucu/masa120.py build/deneme120.ut7s/6/gunluk.txt --dakika 10` 601.021 ms, 54 tam tur, 1.134 bölge, 1.189 sıralı kayıt. Canlı yığın 15.974.384–16.433.472 bayt, boş sayfa 90.204–90.204. Konuk ve QMP iki aygıtta da sıfır yazma. NVMe 5, USB 19 okuma. Sekiz saatlik ve fiziksel koşu yapılmadı.
- 15.33 · `make -j1 masa_imaj120 D120_SUNUCU=10.0.2.2 D120_IMAJ=build/m120-prova` ile sanal ağ için üç dosya üretildi. Önbellekle 6,36 sn.

## B · H1

- `python3 -B tools/kosucu/genis120.py` tam küme, tekil çağrı ve önkoşul hatası denetimlerinden geçti. [İddia ve süre karşılaştırması](codex120_yinelenen.md). Geniş takım başlatılmadı.
- 15.29 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers KURAL_IS=2 dalga57-derle` 687,73 sn, rc 2. 137 çift, 278 hüküm ve 139.637 tekil deneyden sonra kural tablosunda 40 satırlık simetrik fark. Kapsam dışındaki tabloya yazılmadı. Kılavuz oturumu ayrıca çalıştırıldı.
- `dalga56-oz` 88,5 vCPU saniyesinde durdu. Geçici ölçümde de 273,86 vCPU saniyesi sonunda eski duvar tavanına varıldı. Kalibrasyonun sessiz aşaması, ikinci komutta ölçülen katsayının duvar tavanına etkisi ve çıktı karşılaştırmaları ayrı incelendi.
- 15.42 · `dalga53-arm` tek başına 463,54 sn. Tutamaçlar, LLVM ve ilk açılış geçti. Dokuz tüketici için make planı incelendi. Başarılı yapraklar varken üç şemsiye yeniden konuk açmıyor. Kılavuz, T4, T5, yeniden yükleme ve güvensiz kullanım işleri korunuyor.
- 15.49 · `build/m120-son` kabul imajı tek vCPU ile ayrıca iki gerçek GOP kipinde çalıştı. 1920×1080 ve 2560×1440 ayrı ayrı 21 bölge, 8 dolgulu bellek örneği, 5 NVMe ve 19 USB okuması, sıfır yazma. Konuk ölçümü 1.506 ve 2.323 ms. Bu süre açılışı içermez.
- 15.49 · B için bölüm seçimi 10 hedef. Belge kapısı 9/9 dalı ölçtü. Beş türevin yenilenmesi beklendiği için rc 2. Başta iki kapı haritasına kılavuz dizininin iki çıktısı ve kitap tanı dizini eklendi.
- 15.50 · `python3 -B tools/kural/olc.py --is 2 --rapor build/noktalar120.tsv` raporu 639 nokta içeriyor. Sadece 20 dosya sayısı değişmiş. Ölçüm farkı nedeniyle rc 1 beklenen biçimde korundu.

## C · H2, H5, H6, H7, H8

- `make -j1 calistir_dil_tanimi` 40 kural, 106 doğrulama, 46 anahtar kaydı, 137 yerleşik, 231 tanı. C110-001, C81-003, C81-005 ve C81-006 konak derleyicisiyle ayrı ayrı yeniden denendi. [Sonuçlar](codex120_bulgular.md).
- `calistir_kitap` gövdesinin ilk koşumu tanı sıklığı nedeniyle durdu. LR002 örneğini koruyarak T003 eklendi. Türev kontrolü hariç tekrarda 13 birim testi, 107 koşum ve 32 ret geçti. Kapanışta türevlerle birlikte geçti.
- `make -j1 -f Makefile -f tests/drivers/mk/97-belge.mk yedi97` 7/7, konuk oturumu 27,5 sn. İlk dosya, var olanı koruma, yönlendirme, pencere döşeme, yerel HTTP, düzenleme, derleme, 42 çıkışı, günlük, kapatma ve FAT karşılaştırması geçti. [Örnek komutların dökümü](codex120_komutlar.md).
- `calistir_pxe107` 64,82 sn. Salt okunur kök, HTTP ve iki terminal, NVMe 8 okuma ve USB 46 okuma, ikisi de 0 yazma. `calistir_ag105` 82,32 sn, iki mimaride 4 dinleyici, 16 etkin TCP akışı, tek dinleyicide 4 bekleyen bağlantı ve port iadesi.
- `calistir_pi_kuyruk` 7,84 sn. Ürün ve deney imajı 32 turda sıfır kayıp. Sanal makinede bariyer sabotajı kırmızı üretmedi. Fiziksel kart denenmedi.
- `calistir_kurulum_qemu` ilk koşumu 179,89 sn. `calistir_kurulum` temiz klonda tohumdan 42, 21 ve LSP adımlarından sonra x86 kabuğundaki `yardim cat` tutarsızlığını buldu. 0dff45a4 sonrasında `calistir_kurulum_qemu` 215,14 sn, rc 0. Küçük imajda yardım listesini, `yardim cat` yanıtını, RAM dosyasına yazıp okumayı ve `yardim kedi` reddini birlikte denetliyor. İmza reddi ve yetersiz bellek deneyleri geçti.
- 15.54 · C için bölüm seçimi 18 hedef. Belge ölçümü 9/9, ardından aynı beş türev bekleniyor (rc 2).

## D · Teslim doğrulaması

- 15.57 · `calistir_chatgpt_kopru` 322 test, 144,65 sn. `calistir_kapi_kapsam` ilk denemede beş çağrıyı yeni önkoşullarda göremedi. Tarihsel tabana dokunmadan make bağımlılıklarını izleyince 631 kalıp, 631 giriş, rc 0. `genis120.py` iki yoldan ulaşılan tek önkoşulu bir, doğrudan tekrarlanan işi iki, kopan işi sıfır saydı.
- 15.58 · `git fetch origin` ve `git merge --no-edit` ile sırasıyla `origin/main`, `origin/entegre/113`, `origin/codex/dalga116` kontrolü. Üçü de zaten dalın geçmişindeydi. `make -j1 uretilenler_yenile` 65 çıktıdan beşini yeniledi. Yalnız türevleri içeren commit 70bc8ea9.
- 15.58 · `make -j1 calistir_kapi_kayit calistir_uretilenler calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi lint` 28,60 sn, rc 0. 930 kapı, 65 güncel dosya, 631 çağrı, 136 belge, 1.897 sahiplik kaydı ve sıfır çakışma. Lint uyarısız.
- 15.59 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers dalga58-yuzey dalga59-envanter dalga60-envanter dalga61-envanter dalga62-konak dalga63-konak` 51 sn, rc 0. `make -j1 -f Makefile -f tests/drivers/mk/97-belge.mk belge97` geçti.
- 16.04 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers dalga56-oz` 1.993,97 sn, rc 0. `ir_elf.kem` 315,43 vCPU sn. `sade.kem` 1.274 vCPU sn, ölçekli 132,11. 59.478 ve 110.377 baytlık girdiler, 645.549 bayt IR, tahsis reddi ve küçük programın 42 çıkışı doğrulandı. Mevcut geniş hedef kısa takıma eklenmedi.
- 16.07 · `make -j1 calistir_kilavuz` 144,89 sn, 35 girdi/çıktı ve iki farklı ELF listesi doğrulandı. 16.08 · `make -j1 calistir_kurulum` ikinci temiz klonda 1.064,63 sn, rc 0. 42 ve 21, LSP, ARM64 seri kabuk ve 1280×800 ELF, x86_64 tek oturumda 78 komut ve 178 yardım yanıtı, iki masaüstü açılışı ve S5 kapanışı. Yönetici ve fiziksel USB adımları koşulmadı.
- 16.31 · D seçimi 20 hedef. 23 dk 51 sn sonra `calistir_kem_os_arm_ag` içinde `--ir` örneğinin ELF üst sınırında durdu. Ürün koduna ve 0x540f0000 sınırına dokunulmadı. 64 KiB IR alanını ön ucun küçük kaynak dosyaları için de bağlamak salt okunur bölümü 0x540f4927'ye taşıyordu. Kaynak alanı en uzun kaynak + NUL ile ayrıldı. IR alanı 65.536 bayt kaldı.
- 16.33 · Dış hizmetin kaydı tamamlandı. `docs/drivers/codex120_genis.tsv` 318 benzersiz hedef ve bir başlık satırı. `cmp` ile hizmet dosyasına eşit. İlk 213 kayıt Dalga 116, sonraki 105 kayıt Dalga 120 incelemesi. Ham toplam 304 yeşil, 14 kırmızı, 0 atlama. Sekiz yeni kırmızının yedisi yerel tekrarda yeşil.
- 16.34 · Kaynak alanı düzeltmesinden sonra altı teslim kontrolü yeniden yeşil, 29,57 sn. 16.48 · `make -j1 -f Makefile -f tests/drivers/Makefile.drivers dalga56-arm` 877,99 sn. Son yükleme bölümü 0x540e6050'de bitti. Kaynak alanı 2.599 bayt. 123 program, dört hedef ve 15 biçim reddi geçti.
- 16.50 · `make -j1 calistir_masa_kabul120` son bağımsız koşu 112,67 sn. Dört içerik bozulması kırmızı. Kayıp, çift satır, bozuk sağlama ve yarım kayıt ölçülmedi. CRLF geçti. Her iki açılışta konuk ve QMP iç disk 0, USB 0 yazma.
- 17.04 · `make -j1 test_secili TABAN=dbfd0239` 20 hedef, 30 dk 23 sn, rc 0. ARM64'te 123 program, kitapta 107 koşum ve 32 ret, köprüde 322 test, QEMU bellek tablosunda 248 kapı. Masaüstü kapısı önbellekle 50,18 sn. ShellCheck yokluğunda bir koşullu birim testi atlandı. 1 GiB ve altındaki ARM kiplerinde üst bellek, sanal PXE'de dört fiziksel kontrol atlandı. H5 son 30 turda 142 TCP işlemi ve sıfır hata.
- Son `git fetch origin` ve üç birleşme kontrolü güncel. `git diff --check dbfd0239` temiz. Dalga farkı 36 dosya. 368 dosyalık `origin/main` farkının 332 yolu yalnız tabandan geliyor. Görev dosyası, kabul ölçütü metinleri ve izin dışındaki kaynaklar tabana göre değişmedi. Yeniden kurma ve tam takım yok. Görev dosyası D bölümünde bitiyor, ayrı ek havuz tanımlanmamış.
