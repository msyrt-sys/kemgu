# Dalga 105 ilerleme notu

25 Aralık 2026, 21.09. Dal `codex/dalga105`, taban `origin/codex/dalga104` (7bac118e). Görev 6c353a2d değişmedi. İlk birleşim 052e3d63 ile `origin/h1/kucukler` (ee6c6aaf). Dört çakışan çıktı üreticiyle kuruldu. Kılavuz testinde aynı yalın imaj sözlüğünü kullanan dalga 104 denetimi korundu.

## A — Betik ve programlar

- 21.19–21.21, `make -j2 -k calistir_kem_os_arm calistir_kabuk102 calistir_arm_surec103` geçti. İki ve dört işlemcide kabuk eşliği, 100 çocuk ve 100 aç-kapat sonrası 3.584 çerçeve.
- 21.22–21.23, `make -j1 D84_ARM_HAZIR=1 calistir_betik105` iki mimaride geçti. Önceki komutun sınadığı aynı ARM çekirdeği kullanıldı. Argüman, koşul, kod, bozuk plan, iki eşzamanlı iş, iptal, izleyiciden durdurma, Ctrl+C ve kapalı FAT doğrulandı.
- `python3 -B tools/kapi/kapi_secici.py --taban origin/codex/dalga104` seçimi `test_tumu`. Son koşum kuralı gereği tam ve geniş takımlar çalıştırılmadı. Seçici yürütme kipinde ayrıca sabit -j10 kullanıyor.
- 21.29, `make -j1 D84_ARM_HAZIR=1 program103_iki_mimari` geçti, 74/74. İki önceki derleme SIGTERM ile kesilmişti.
- 21.30–21.31, ARM64 üretim imajıyla `oturum104.py build/codegen` (beş senaryo), `masa103.py build/codegen klavye izle dosya pencere` geçti. Yüz aç-kapatta 2638 → 2638 boş çerçeve.

## B — Soketler

- 21.29–21.31, `calistir_ag104` ve `calistir_ag105` iki mimaride geçti. Dört dinleyici ve 16 eşzamanlı akışa beş SYN daha gönderildi. Dört çocuk beklerken 24 dolu kayıt, süreçler çıkınca sıfır kayıt okundu. Yarıda kapanan akış dışında 15 yanıt ve üç yeniden bağlama doğrulandı. ARM64'te 100 sonlandırma turu yapıldı. Seçici yine `test_tumu` seçti, çalıştırılmadı.
- 21.32–21.34, ikinci pencereyi kapatmadan EL0 olay beklemesini, izleyiciye girmeden her betiğin farklı son çıktı işaretini bekleyen denetimlerle `calistir_betik105`, `calistir_ayar104`, `calistir_arm_masa102` geçti. Öncesinde ARM ikinci girişte Esc ve aynı metni kullanan iki betikte süreç sayısı zaman aşımı görülmüştü.
- 21.33, işleyicileri kaldırdıktan sonra `calistir_kem_os_arm` geçti. Üretim dosyası 6.754 → 5.046 satır. İlk açılış ayarları artık pencere durumu oluşturmuyor.

## C — Süreçler

- 21.36–21.38, önce ortak yuva ayırma/iade, sonra kuyruktan çıkarma ve sahiplenme. Her değişimden sonra `calistir_arm_surec103` ve `calistir_bm_x86_surec_abi` geçti. İkinci geçişte `calistir_bm_arm_es101` ve `calistir_bm_x86_smp_surec_hesap` da geçti.
- 21.39–21.44, yeni dilim yolunun ilk koşusunda EL1 hizalama istisnası görüldü. Geçici başlangıç nesnesinde ELR ve FAR, son ikilide objdump ile karşılaştırıldı. Yaprak işlevdeki satıriçi `bl` geri dönüş adresini ezmişti. Çağrı çevresinde x29/x30 açıkça saklanıp geri yüklendi.
- 21.44–21.46, `calistir_arm_smp105`, `calistir_arm_surec103` ve `calistir_arm_kabuk_tahliye` geçti. 25 × 8 iş, her turda dört gerçek istisna kaynağı, sekiz farklı ASID, 8 açık veri FD'si ve kapanışta 0, 3.584 boş çerçeve. Seçici `test_tumu` seçti, son ek gereği çalıştırılmadı.
- 21.46–21.50, `calistir_arm_masa103`, `calistir_arm_oturum104`, `calistir_arm_masa102`, `calistir_bm_arm_es101` geçti. Görev belleği kâhini h1 birleşiminden sonra tahliye yordamlarını iki defa katıyordu. Tek ekleme ile `calistir_bm_arm_gorev_bellek` geçti, döngü sabotajı dört koşuda da kırmızı.

## D — Tek açılışta masaüstü

- 21.52, iki mimaride kısa QMP doğrulaması geçti. ARM64 ilk ekranı çizerken yutulan tuşlar için olay aralığı eklendi. x86_64 ölçüm kopyasında FD tablosunun adresi iyileştirici tarafından silinmesin diye adres satıriçi asm girdisi oldu. Deneme sırasında alınan AS002 tanısı, işaretçi ifadesi önce yerel değişkene alınarak çözüldü.
- 21.52.26 ARM64 ve 21.52.49 x86_64 başlangıcı. `tests/qemu/omur105.py build/codegen MİMARİ --sure 7200`. Başlangıç zamanı oturum içi on ısınma turundan sonra alınır. Aylak durumda sayfa tabloları, serbest blok listeleri, FD ve çerçeve sayıları okunur. Saatlik gecikmeler menüyü açıp ikinci terminali başlatma, kapatma ve birinci terminal odağını geri alma süresidir.
- 21.58, `--girdi seri --sure 5 --aralik 0.5` x86_64 üzerinde geçti. QEMU giriş paneli ile ilk açılış ekranı yerel klavyeden sonra yerini seri yöneticiye bıraktı. Altı uygulama, gerçek indirme, kilit ve yedi ölçüm turu. 37.084 boş çerçeve ve sıfır veri FD'si. Kısa deneme eğim onayı sayılmadı. Seçici `test_tumu` önerdi, çalıştırılmadı.

## E — Kurulum

- Temiz kurulumun ilk denemesinde ARM64 veri bölümündeki eksik masaüstü ELF'i, ikincisinde yalıtılmış Python yolundaki eksik disk/ağ modülleri bulundu. 21.50–21.56, üçüncü `make -j1 kurulum_komutlari` temiz yerel klonda geçti (354 sn). Linux tohumdan 42, 21 ve LSP, ARM64 GPT ve 1280×800 ELF masaüstü, x86_64 USB ve sanal PXE, README'de 78 ve komutlar kılavuzunda 178 komut, iki masaüstü ve S5. Kurulu sistem paketleri yeniden kullanılmaktadır. Fiziksel diske kurulum yapılmadı.
- 22.05, `calistir_surum105` 11 maddede gerçek make tariflerini buldu. Bölüm seçiminde yine `test_tumu` çıktı. Genel takım çalıştırılmadı.

## F — Kapılar ve karşı örnekler

- 21.58–22.00, `calistir_arm_sabotaj105` geçti. IS kapsamı kaldırılan TLB ikilisi yüklenmeden yakalandı. Diğer bozulmalar sekiz işte tek CPU, 25'inci soket, ilk argümanda eksik yol, koşul sonucunda yanlış sıfır ve tur başına 1.024 baytlık eğim verdi.
- 22.01, `sftp105.py build/codegen --yerel` ısınma + 20 SFTP aktarımı geçti. Paramiko istemcisi ve Dalga 37 sunucusu konakta, TCP bağlantılarının kabulü ve bayt taşıması ARM64 konuğunda. 4.355 baytlık her dosya tam karşılaştırıldı, çekirdek canlı yığını 2.274.720 bayt, eğim 0. İlk deneme, dosya bittikten sonra karşı ucun kapatma bildirimini hata saydığı için durmuştu.
- 22.01–22.07, `calistir_arm_sabotaj104` geçti. Dört kesinti, dört ayar, iki ağ ve iki giriş karşı örneği. `calistir_arm_sabotaj103` ilk dört bozmayı yakaladıktan sonra taşınan sayfa büyütme satırını bulamadı. `olcum104_iki_mimari` yedinci örnekten sonra ilk pencere başlığını görür görmez yollanan Esc'yi kaçırdı. Süre ölçümü kapandıktan sonra EL0 olay çağrısı bekleniyor.
- 22.05–22.06, ilk `make -j1 -k calistir_surum105 calistir_kapi_kayit calistir_kapi_butcesi calistir_chatgpt_kopru lint` geçti. 874 kapı, 203 bellek satırı, köprüde 322 test.
- 22.07–22.09, `make -j1 -k calistir_kem_os_arm calistir_betik105 calistir_kabuk102` geçti. İşlev içinde yerel değişken ve dönüş, `cd /ev/bin` ardından `calistir iki.ks &`, aynı pencerede `echo serbest`, Ctrl+C ve izleyiciyle durdurma iki mimaride doğrulandı. Dört sanal işlemcide 87 komut ve 97 satır eşleşti.
- 22.09, ELF değiştiğinden ilk iki uzun koşu 16. dakika kayıtları korunarak kesildi. Her iki konukta 65 tur, sıfır veri FD'si. Bu kayıtlar iki saatlik kabulde kullanılmadı. Yeni ölçümde ARM64 ELF 1.214.288 bayt, x86_64 ELF 1.364.216 bayt.
- 22.09–22.11, `calistir_sftp105` iki konukta iki kez geçti. İkinci koşuda her `accept` sırasında yalnız iki FD ve iki dinleyici, çıkışta sıfır soket. x86_64 `ssh kopyala` her aktarımda 4.355 bayt gönderdi. ARM64 çekirdek eğimi −98,69 ± 775,53 bayt/oturum (bir standart hata).
- 22.11–22.14, `calistir_arm_sabotaj103` yeniden geçti. Altı karşı örnek doğru nedenle reddedildi. `olcum104_iki_mimari` ilk yeniden denemede 0 numaralı yuvayı okumaya çalışıyordu. Önceki echo sürecinden sonra PID döndüğünden etkin yuvayı tablodan seçmek gerekiyor.
- 22.12–22.15, `calistir_arm_sabotaj105` son betik yürütücüsünde geçti. `olcum104_iki_mimari` düzeltilmiş yuva seçimiyle 20+20 açılışta geçti. İlk pencere ortancası ARM64 103,76 ms, x86_64 463,72 ms.
- 22.16, yeni dört kısa hedef birlikte 50 sn. `calistir_ag105 calistir_betik105 calistir_arm_smp105 calistir_surum105`, tek işçi, daha önce üretilmiş çekirdek ve ELF önbelleği. Soğuk derleme süresi bu sayıya dahil değil.
- 22.17–22.22, `calistir_arm_masa103 calistir_arm_oturum104 calistir_ag104 calistir_arm_surec103 calistir_arm_kabuk_tahliye calistir_bm_arm_es101 calistir_bm_arm_gorev_bellek` geçti. ARM64 betik ikinci giriş ve UTC düzenleyicisinde eksik tuş görüldü. Pencere 100 turda 2637 → 2637, tahliye 120 × 10 ikinci yarı 0 bayt.
- 22.22–22.32, `calistir_x86_masa100 calistir_x86_klavye100 calistir_x86_pencere100 calistir_x86_ayar100 calistir_x86_kabuk100 calistir_x86_masaustu_pxe calistir_bm_x86_surec_abi calistir_bm_x86_smp_surec_hesap` geçti.
- 22.35, QEMU yokluğu denemesi. İlk denemede bütün araç yollarını gizlemek make'in kendi uname ve metin işlemlerini de engelledi. Başarısız denemenin sıfır baytlık geçici dosyası build'e alındı. İkinci denemede yalnız kâhin sürecinde QEMU gizlendi. Yedi hedefin 11 çağrısı beklenen `ATLANDI` satırlarıyla temiz çıktı.
- 22.32–22.41, `calistir_arm_masa_eslik calistir_kem_os_arm_ag calistir_arm_yigin102 calistir_kurulum_qemu` geçti. 543 sn. USB, PXE ve iki ARM işlemci sayısında yığın deneyi.
- 22.41–22.46, `program103_iki_mimari` 74/74 geçti. 22.46–22.51, eski 102 kabuk bozması yalnız iş kaydını değiştiriyor, gerçek durdurulmuş ELF durumu kaydı geri getiriyordu. 104 denemesinde bir kez olağan `ekranden` hazır iletisi gelmedi. Donanım sayacıyla kurulan 60 ms bekleme altı kesme varsayımı yerine aynı milisaniye ölçüsüyle denetleniyor. Önceki koşudaki çıkış kodu kaydedilmediğinden kök neden kesinleşmedi.
- 22.51–22.52, x86_64 seri girdi ile 15 tur, ortanca 387,30 ms, %99 765,25 ms. Tek ARM64 konuğunda 20 SFTP oturumu boyunca taşıma süreci 69.792 bayt, çekirdek eğimi 1.282,35 ± 818,98 bayt/oturum. ARM64 65 saniyelik kısa QMP denemesi de geçti.
- 22.52–22.58, `make -j1 calistir_kurulum` temiz klonda 360 sn geçti. Kılavuzdaki TCG örnekleri ve KVM, 78 + 178 komut, iki mimaride grafik oturumu ve kapanış. CI paket listesi eşit.
- 22.58–23.01, `make -j1 -k D84_ARM_HAZIR=1 calistir_arm_masa100 calistir_ayar104 calistir_betik105 calistir_arm_masa_eslik olcum104_iki_mimari` 184 sn geçti. İki açılış, iki mimaride aynı sistem.cfg, ELF iş durdurma ve eski piksel karşılaştırmaları. İlk pencere için 20'şer ölçümde ortanca ARM64 127,29 ms, x86_64 769,30 ms.
- 23.01–23.10, `calistir_arm_sabotaj102 calistir_arm_sabotaj104` 512 sn geçti. 102'de 22 hedef, 104'te dört kesinti, ayar, ağ, Meta, tablet ve otomatik açılış. Değişmemiş tablet konumu çıkış 0, bozuk konum çıkış 5.
- 23.10–23.11, `calistir_ag105 calistir_arm_smp105 calistir_betik105 calistir_surum105` tek işçiyle 58 sn geçti. Seçici `test_tumu` döndürdü, koşulmadı. `ekranden` ARM64'te 20 ayrı açılışta 0, 10 ms'ye düşürülmüş bekleme ile çıkış 2.
- 23.11–23.18, `program103_iki_mimari` ekran değişikliğinden sonra 74/74. `calistir_arm_sabotaj105` yedi karşı örneği yakaladı.
- 23.24–23.29, `calistir_arm_kabul89 calistir_arm_girdi89 calistir_bm_x86_arac16` geçti. `calistir_bm_x86_ag_arac` eski UDP 9000 kaydını göremedi. Kök make 42 ve 51 hedeflerini tanımadı.
- 23.29–23.33, x86_64 için 48 ve 49 çekirdek kayıtları korununca `calistir_bm_x86_ag_arac calistir_ag105 calistir_ag104` 90 sn geçti. `make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 _dalga42-arm _dalga51-arm` 97 sn geçti.
- 23.33–23.37, `program103_iki_mimari` güncel ag.elf ile 292 sn, 74/74. 23.38–23.40, `calistir_bm_x86_ag_saglamlik_cerceve` 100 tablo turu, 500 TCP ve 100 HTTP adımında yığın ve çerçeve sayıları değişmedi.
- 23.38–23.44, `calistir_ag105` tekrarında x86_64'te dördüncü bağlantı yanıtsız kaldı. Son istemcinin bağlantısı ilk 15 yanıt alındıktan sonra kuruluyor. İlk 15'i açık kalıyor. Üç başarılı tekrardan sonra ARM64'te son seri okumada iade ve istem birlikte geldiği için satır sonu beklemesi düştü. İki satırı eksiksiz ve birlikte arayan son biçim iki mimaride art arda beş kez geçti (18, 14, 13, 14, 16 sn). `calistir_arm_sabotaj105` ek kayıtla birlikte sekiz karşı örneği yakaladı.

## Kapanış

- 23.45, `git fetch origin` ve `git merge --no-edit origin/main` (476258f3). Görev belleği kâhininde aynı düzeltmenin ana daldaki D-1070 biçimi korundu. `origin/codex/dalga104` ve `origin/h1/kucukler` zaten birleşikti. `calistir_bm_arm_gorev_bellek calistir_bm_arm_es101` 103 sn geçti.
- 23.47–23.51, ilk teslim denetimi üç kısa kapının geniş takımın da önkoşulu olduğunu yakaladı. `arm100.py` aynı EL0 senaryolarını doğrudan çalıştırıyor. `calistir_arm_masa100` ve kayıt denetimi geçti. Yüzey haritasındaki ilgili tek satır üreticiyle güncellendi. İki harita ve iki kılavuz çıktısı tek ayrı commit'te (ca82bc88).
- 23.51–23.53, `make -j1 -k calistir_kapi_butcesi calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru lint calistir_kilavuz` geçti. 203 bellek kaydı, 874 kapı, 65 güncel çıktı, kart ve 322 test, 35 komut ve çıktı eşliği. Lint temiz.
- 26 Aralık 00.10–00.11, `make -j1 D84_ARM_HAZIR=1 calistir_sftp105` iki konukta 69 sn geçti. Isınma ve 20 ardışık aktarım, her dosya 4.355 bayt. ARM64 taşıma işi 20 × 69.792 bayt, eğim 0. Çekirdek eğimi −394,78 ± 553,05 bayt/oturum. SSH protokolünü konaktaki Dalga 37 sunucusu sonlandırıyor. B5'in yerel ARM64 sunucusu kısmı açık olduğundan 1–12 tamamlanma koşulu sağlanmadı, ek havuza geçilmedi.
- 25 Aralık 22.09–26 Aralık 00.10 ARM64 ve 22.11–00.13 x86_64, `tests/qemu/omur105.py build/codegen MİMARİ --sure 7200` iki ayrı tek açılışta geçti. 7.200,56 ve 7.201,17 sn, 120'şer dakika ve 481'er tur. Saatlik tablo ve eğimler [bulgularda](codex105_bulgular.md). Koşular sırasında düzeltilen x86_64 bağlantı listelemesi uzun oturum ikilisinde yoktu. Bu yol ayrıca ağ kapıları ve 74 program karşılaştırmasıyla sınandı.
- 00.13, son `git fetch origin` ve üç birleşim güncel. `git diff --check origin/main` temiz. 88 yoldan 85'i görev kapsamında. Ana dalda henüz bulunmayan `docs/drivers/codex104_bulgular.md`, `docs/drivers/codex104_ilerleme.md`, `test/kapi_haritasi.d/104-masa.tsv` tabandan kalıtıldı. Üçü de `origin/codex/dalga104` ile bayt bayt aynı. Görev 6c353a2d ile aynı. Tam, geniş ve dayanıklılık takımları koşulmadı.
