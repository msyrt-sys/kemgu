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
