# Dalga 114 ilerlemesi

H5 ve H6 kabul kapılarının işlemci maliyeti. Dal tabanı `bcad1bfd` (üstü `50a61cee`). 27 Aralık 2026 23.25'te temiz çalışma ağacı ve mevcut bootstrap ikilileriyle başlandı. Ortak makinede en çok üç make işi ve üç QEMU kullanıldı. Tam takım, geniş sürücü takımı ve dayanıklılık takımı entegrasyona bırakıldı.

## A — Taban

- 23.28–00.28, ARM64 Linux, clang 18, x86 TCG ve ARM TCG/KVM. Son takımın duvar süresi sırasındaki ilk 40 kapının tarifleri geçti. 6.157,758 CPU sn, 1.159 QEMU çağrısı. 57 çekirdek derlemesinin 16'sında aynı IR ve bayraklar tekrarlandı. Önbellek sınamasındaki tekrarlar bilinçli.
- Önce `exit 42` ve iki iş parçacığında clang/ld.lld ile sayaç sınandı. İlk grubun dış betiği çalışırken değiştirilince son tarih satırında kabuk hatası verdi. Make sonuna ulaştı. Her tarifin ayrı wait4 kaydı, son doğrulama satırı ve QEMU çağrı sayısı denetlendi. Sonraki iki grubun make dönüşleri de 0.
- İlk ölçümde `gic-version` makine seçeneği yanlışlıkla sürüm sorgusu sayılmıştı. Raporlayıcı artık tam argümanı ayırıyor. ARM SSH'nin üç çağrısı alt make'in Dalga 35/37 hedeflerine yazıldı. ASan raporu 144 başarılı, 52 atlama, 4 bilinen durum ve 2 sızıntı muafiyeti içeriyordu. Küçük RAM önkoşulundaki üst bellek ve PXE'nin dört alt adımı da günlüklerde ayrıca işaretli.

- 00.29–00.35, `make -j3 test_secili TABAN=bcad1bfd` geçti. Seçici beş hedef verdi. Belge15 sekiz kaynak ve 178 komutu denetledi. Yerel MAKE sarmalayıcısı seçicinin sabit -j10 değerini -j3 yaptı ve yasak takımları reddetti.

### Tekrar üretim

Son takım günlüğünün son zaman raporu yalnız sıralamayı verir. 1–3, 4–5 ve 6–40 ayrı make çağrılarında, aynı çalışma ağacında ölçüldü. Karşılaştırırken önbelleği ilk dolduran kapının sırasını korumak gerekir.

```bash
export UEFI_ACILIS_ISCISI=1 KEMGU_TAM_TAKIM=1
export OLC114="$PWD/build/olcum-114-1"
mkdir "$OLC114"
~/sinirli.sh make -j3 -k --output-sync=target -f Makefile -f test/olcum/cpu114.mk \
  KEMGU_QEMU_KAYIT_DIZINI="$OLC114/q" calistir_bm_x86_boru calistir_kem_os_arm_ag calistir_cekirdek_onbellek
# Diğer kapılar için yeni OLC114 dizinleri kullanılır.
python3 -B test/olcum/cpu114_rapor.py ~/te112_tumu_kopya.log build/olcum-114-*
```

`KEMGU_TAM_TAKIM=1` tekil kapılarda referansın kullanıcı ELF önbelleğini açar. Hedefler komutta tek tek verilir. Ölçüm ek makefile'ı normal takımda yüklenmez. Linux'ta yalnız tarifin kendi alt süreçleri izlenir. wait4 kullanıcı ve sistem zamanı toplamı tarif başına bir kez alınır. Yaprak araçların süreleri sınıflara ayrılır. Kaynak hazırlığı cat, awk, özet ve birleştirme araçlarını, bağlama simge ve nesne araçlarını da içerir. Kalan CPU denetim sütunundadır. Aynı Python sürecinde yapılan kaynak ve imaj hazırlığı da bu kalanda kalır. Sıfır, o sınıfta ayrı süreç ölçülmediği anlamına gelebilir. Üst hedefin önkoşulları kendi tariflerine yazılır. Duvar sütunu ilk tarif başlangıcından son tarif bitimine kadardır.

Çekirdek sayısı clang'a geçen k.ll, cekirdek.ll, kem_os.ll ve kem_os_x86.ll girdileridir. Tekrar sayısı sırayla daha önce görülen IR baytları, araç yolu ve bayrakları eşleşen girdilerdir. Ölçümde geçici çıktı yolları ayıklanır. Bu özet önbellek anahtarı olarak kullanılmaz. Kasıtlı yeniden derlemeler de sayılır.

## B — Derleme ve açılış

- 00.28–00.37 ek taban. 41–100 arasından 12 hedef ve ARM önkoşulu koşuldu. ARM bağ nesli derlemesinin sonundaki kısa duraklama konuk sayısını sınırlamak içindi. Açılış süresi kapısı konak çekişmesi yüzünden OLCULEMEDI bildirdi. Bu iç süreyi başarı olarak saymadım.
- 00.37–00.47 soğuk kurulum. Ölçüm günlüklerini ve önceki build içeriğini `build/d114` altında yalıttım. Etkin ürünler ve önbellekler boşken `~/sinirli.sh make -o selfhost/konak.kem -j3 build/kemgu build/codegen build/kdl_runtime.o build/kdl_runtime_mmio.o` geçti. Mevcut konak kaynağı değişmedi. Tohumdan kurulan codegen ile taban ikilisinin SHA-256 özeti aynı (dbea6f60226b73f2…).
- 00.47–01.02 soğuk ilk üç kapı geçti. Önbellek kapısında eski 26 satır geçici ad dışında birebir aynı. ARM ağda aynı 410 QEMU ve 961 sonuç/konuk satırı, iki ağ özeti değişmedi. Zaman ve ana yığın filigranı değişti. Kısa ömürlü nesne deposunda D52/D53 çekirdeği, arac.ll ve surucu.ll ikinci kez clang'a gitmedi. İlk ölçümün 13 IR derlemesi 10 oldu.
- Önbellek deneyi gerçek clang çağrılarını sayar. Girdi veya derleyici dosyasında tek bayt, iyileştirme bayrağı, IR sabiti, kapalı önbellek ve harici assembler girdisi yeniden derlemeyi tetikledi. Bozuk nesne ve kayıp asm simgesi reddedildi. İkinci kullanıcı ELF'inde kırık başlık ve yabancı kdl_ simgesi reddedildi. Tekli ve toplu sıcak yolda 75 ELF bayt bayt, 150 satır değişen anahtar dışında aynı. /usr/bin/time ölçümünde CPU 7,21 → 1,44 sn, duvar 8,95 → 1,76 sn.
- PS/2 açılışında ilk on tekrar ve birbirinden farklı üç aygıt/imaj korundu. Son iki masaüstü aynı örnekleri kullanıyor. İkisi de /ev ve boş /ram ile başladı. Dosyalar kapanınca iki deneme dosyası silindi ve boş çerçeve sayısı eski değerine döndü. Belgeler iki düzenleyiciyi, kaydı, HTML, PNG ve bozuk resmi doğruladı.
- Görev belleği kapılarında heap, geri, bolge, sahip, dongu bozmaları ARM ve x86'da üç zorunlu icount sıklığının tamamında kırmızı (30/30). Ayrı bilgi amaçlı ARM KVM denemesinde önce beşi, sonra heap, geri ve bolge yakalandı. Sahip ve dongu bu turda KVM'de tetiklenmedi. KVM'nin zamanlamaya bağlı ek turu mevcut geçme koşuluna dahil değil.
- 01.02–01.16, `make -j3 test_secili TABAN=bcad1bfd` seçilen 25 hedefle geçti. ARM ağ tekrarı 276,64 CPU sn, 369,00 duvar sn, 410 QEMU. Soğuk ilk üç koşum ayrı tutuldu.

## C — Karşılaştırma

- 01.16–02.03, B koşumunda ölçülmeyen 30 kapı ve ek havuzdan beş kapı daha geçti. Bir kapının ilk tamamlanan ölçümünü aldım. Önceki üçlüyle aynı sırada boş önbellekle başlandı. İlk 40'ın 40'ı da rc=0. CPU 6157,758 → 5486,221 sn, azalma %10,91. Duvar toplamı 9025,972 → 8364,197 sn. PS/2 dışındaki 39 kapının QEMU sayısı aynı. ARM ağdaki küçük deneme sayesinde 57 → 56 çekirdek derlemesi. Önbellek sabotajının 10 minik asm derlemesi toplam CPU'ya dahil, konuk çekirdeği sayısından çıkarıldı. Güncel raporlayıcıyla A tablosu bayt bayt aynı.
- Karşılaştırılan aileler arasında önbellek kararları ve bayt eşitliği, kullanıcı ELF boyu ve segmentleri, Süreç OVMF, matris hücreleri, Dalga 42/52/53/56 sonuçları, kilit sayaçları, görev belleği bozmaları, ASan ve MCS tur numaraları var. İlk 40 ve ek örnekler için tabanda 5517 sonuç satırı, sonraki ölçümler ile seçicide 5840 satır. Çokluk karşılaştırmasında eksik sonuç yok. Dinamik zaman, geçici ad, anahtar, bekleme ve bilgi amaçlı KVM farkları ayrıldı. Çizim 12 kare, kare başına 45440 piksel. Eski 39/56 ms ile yeni 27,2/30,5 ms değerleri aynı koşulu sağladı. Fiziksel açılış kayıtları ayrıca sayıldı. Günlüklerin tüm baytları eşit değil.
- 02.03–02.04, `PYTHONPATH=tests/qemu:tools ~/sinirli.sh python3 -B tests/qemu/dalga101_sabotaj.py` geçti. UART yankısı, kayan nokta, yığın, ömür ve kanal sıra/veri/maske bozmaları iki mimaride sınandı.
- 02.05–02.21, `make -j3 test_secili TABAN=bcad1bfd` C doğrulamasında 25 hedef geçti. ARM’de zorunlu bozmalar yine 15/15. Bilgi turunda sahip 3/4, diğerleri 4/4.

## D — Teslim denetimleri

- 02.21–02.23, `~/sinirli.sh make -o selfhost/konak.kem -j3 -k --output-sync=target -f Makefile -f tests/drivers/Makefile.drivers calistir_uretilenler calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari calistir_paylasim_denetimi calistir_editor_gramer calistir_chatgpt_kopru lint` geçti. 910 farklı kapı, 94 gerekçeli istisna. Gramer 4299 kaynakta 2622794 karşılaştırma, sıfır fark. Köprü kart ve 322 testi geçti.
- Son tablolar ek havuzdan ve kapanış birleşiminden sonra ayrı commit'e bırakıldı. Entegrasyon takımları koşulmadı.

## E — Ek havuz

- 01.39–01.52 altı konak kapısı, 02.24–02.49 kalan 45 hedef. Önceki ölçümlerdeki 9 ek hedefle birlikte 60/60 ölçüldü, 59/60 rc=0. 74'te süre kararı çıkmadı. Yalnız yerel QEMU ve 127.0.0.1 ile çalışan kabul provası kullanıldı. Donanıma bağlantı yok. Disk ve sürücü üst hedefleri ayrı, -j1 çağrılarında ölçüldü.
- 02.49–02.50, SMP paralel ve AP için tabandaki iki Makefile tarifi ile tekli ELF döngüsünü build altında yeniden oynattım. Elde edilen karşılaştırma ek taban dosyasında. Geçerli tekli CLI ile aynı sıcak önbellek kullanıldı.
- 02.50–02.51, `~/sinirli.sh python3 -B -X utf8 tools/altin/sonuc.py --derleyici build/codegen --yenile --isci 2` yalnız farkı bastı. Geçici build kopyasında yalnız uyuşmayan kaynak özeti değişince `tests/altin/sonuc_test.py` içindeki 5 üyelik/kaynak ve 7 sonuç bozması yakalandı. Asıl ek kapının hatası korunuyor.
- 02.52, `git fetch origin` ve `git merge --no-edit origin/main` sonucu zaten güncel (d1728817). `origin/entegre/114` uzakta yok. Görev tabanının main'e göre 111 yolu (LOOP.md ve üç stdlib yolu dahil) bu çalışmadan önce gelmişti. Görev dosyasına ve yasak yollara dokunulmadı. 111 yolun dördünde bu dalga da çalıştı (gorev_bellek_kahin.py, surec_elf.py, surec_kahin.py ve bellek.tsv). Kendi kapsam karşılaştırmam `git diff --name-only bcad1bfd HEAD`.
- 02.52–03.11, `make -j3 test_secili TABAN=bcad1bfd` geçti. 25 seçili hedefte ARM beş sabotajın tamamını KVM dahil 4/4, x86 3/3 yakaladı.

## 28 Aralık, kesinti sonrası devam

- 10.37–10.39, `d2adae38` üzerindeki iki belge düzeltmesi ve iki tablo doğrulandı. 45 yerel süre önceki başarılı tarif kayıtlarındaki etkin duvar zamanı medyanıyla eşleşti. Bellek tablosunda 229 kapı ve dokuz değişen satır var. Taban ölçümleri yeniden koşulmadı.
- 10.40–10.48, ARM ağ ve ardından sürücü SSH. Önceki doğrulanmış ARM ürünleriyle `D84_ARM_HAZIR=1` kullanıldı. İlk ağ derlemesinde iki .incbin yüzünden paylaşım devre dışı kaldı. Bu iki veriyi anahtara ekledikten sonra yalnız üreticiyi boş depoyla ayrıca doğruladım. /usr/bin/time ile 26,77 CPU ve 27,16 duvar sn. IR, nesne, ELF ve imajı çalışan ağ kapısının bağımsız derlemesiyle bayt bayt aynıydı. Parite bu doğrulanmış kaydı kullandı. Bu tek seferlik doğrulama dört tarifin süresine katılmadı. Önceki iki D52/D53 çağrısı için geçici depo korundu. D57 ARM öz sınamasında üç örnek ve kontrol 42 geçti.
- 10.42–10.49, x86 boru ve kilit kapıları. Ölçüm komutu A bölümündeki ek makefile ile her çağrıda `-j1 -o selfhost/konak.kem`. Ayrı çağrılar aynı anda en çok üç konuğa izin verecek şekilde başlatıldı. Kilitte mevcut QMP okumasının 160 baytlık sonuçları ayrıca kaydedildi. Boruda ikinci ve üçüncü açılışın yerine iki durum denetimi geldi. Önceki 197 komut ve 78 korpus programı dahil 463 seçili satırın tamamı bulundu. Ek sekiz komut iki kez pwd, ls /ram, sync ve cd /ev. ARM ağ ve SSH 143/143, kilit 3/3. Toplam 609/609. Karşılaştırma çoklukları korudu, süre, heap farkı, kilit bekleme sayısı ve değişen geçici adlar ayrıldı.
- 10.43–10.49, bozuk nesne, yanlış çıkış kodu, RAM kalıntısı ve eksik sayaç denemeleri, 33 ELF reddi ve altı küçük ARM konuğunda yanlış sonuç denetimi geçti. Bozmalar yalnız build altındaki kopyalara uygulandı. [Bulgular](codex114_bulgular.md) her bozmada kırılan savı ve [devam tablosu](codex114_devam.tsv) dört kapının ayrı ölçümünü veriyor. Tam takım, geniş sürücü ve dayanıklılık takımları koşulmadı.
- 10.48, `git fetch origin` ve `git merge --no-edit origin/main` başarılı. Main zaten ata (`d1728817`). Önceki 111 yol farkı değişmedi. 10.48–10.50, üretilenler, kapı kaydı, kapsam, paylaşım, seçici, editör grameri ve lint geçti. 910 kapı, 631 çağrı kalıbı, 1812 sahiplik kaydında sıfır çakışma, 4299 kaynakta 2622809 gramer karşılaştırmasında sıfır fark.
- 10.51, belge bağları ve 136 belgelik envanter geçti. Bellek tablosu 229 kapıyla doğrulandı. Dört kapı için önceki başarılı etkin tarif sürelerine yeni örneği ekleyip medyanı aldım. Boru 660,827, ARM ağ 399,405, kilit 96,202, ARM SSH 87,441 sn. WSL sütunları değişmedi.
