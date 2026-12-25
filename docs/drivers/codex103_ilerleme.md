# Dalga 103 ilerleme notu

25 Aralık 2026, `codex/dalga103`. H7 ve H6 için kısmi teslim. Ayrıntılar, karşılaştırmanın açık satırları ve en küçük kalıcılık örneği [bulgularda](codex103_bulgular.md).

## Başlangıç ve kapsam

Taban `origin/codex/dalga102` (80b1e5f5). Görev metninin c2824b5b sürümü korunuyor. İlk birleştirme `origin/entegre/100` (b873bb65) ile yapıldı. İki üretilen haritadaki çakışmada dalın sürümü geçici olarak tutuldu. Haritalar ve güvensiz kullanım tablosu sonunda tek başına 714acaf4 kaydında yenilendi.

Kapanışta `git fetch origin` ve `git merge --no-edit` ile `origin/main` (8b06dcb8), dalga102 ve entegre/100 denetlendi. Üçü de dalın geçmişinde. Yeni dal ve rebase yok. Kapsam başlangıcı iki önkoşulun birleştiği 1814b00b. Bu noktadan itibaren görev kapsamı dışına çıkan yol yok. Ana dala göre farkta yalnız önceki dallardan gelen 241 ek yol var. Bunlara kök Makefile, selfhost ve altın tablolar da dahil. Bu dalga bu dosyaları değiştirmedi.

## Bölüm sonuçları

| Bölüm | Sonuç | Açık iş |
| --- | --- | --- |
| A1 | ELF izinleri, ayrı ASID, 4 KiB sayfalar, 1 MiB yığın, koruma, istekle heap ve yüz turda tam iade | Sahiplik kayıtları henüz ayrı |
| A2 | Ortak PID, yuva, uyku, sinyal seçimi ve kesme altında FP/SIMD sınaması | ARM iş tablosu ve zamanlayıcı ayrı, ELF çalışması BSP üzerinde |
| B3 | Ortak dağıtıcı, bozuk adres ve uzunluk deneyleri, dosya akışı ve grafik çağrıları | Ağ, ayar ve aygıt hizmetleri ile tam olumsuz çağrı matrisi eksik |
| B4 | Ortak kullanıcı kaynaklarına değişmeden geçen 2.477 satır, iki mimari için başlangıç ve assembly parçaları | Sembolik bağ desteği olmayan konak sınanmadı |
| C5 | 74 çift derlendi ve başlatıldı. 64 çıktının baytları ve çıkış kodları eşleşti | On farkın adları ve nedenleri bulgularda |
| C6 | EL0 altı uygulama, FAT, görüntüler, görev yöneticisi, on pencere ve yüz tur geçti | Kalıcılık açık. Eski RAMFB işleyicileri korundu |
| C7 | İki ve dört CPU ile ortak 87 komut, 97 satır eşleşti. ELF boru ve yönlendirme geçti | Kabuk ara tamponu 64 KiB |
| D8–9 | İki kısa, bir geniş ve bir uzun deney kaydedildi. Altı bozma beklenen gözlemle yakalandı | Tam takım entegrasyona bırakıldı |

## Koşum kaydı

Süreler bu paylaşımlı makinede saniye cinsindendir. Ana hedefin önkoşulları ve derleme dahildir. Aynı satırdaki hedefler tek make çağrısında seri çalıştı. Ayrı koşumların süreleri toplanarak tam takım süresi tahmin edilmedi.

| Hedef | Saniye | Sonuç |
| --- | ---: | --- |
| calistir_arm_surec103 | 36 | Geçti |
| calistir_arm_masa103 | 63 | İlk kısa koşum geçti. Genişletilmiş dosya ve görev yöneticisi senaryoları aşağıdaki tekrarın içinde |
| calistir_kem_os_arm, calistir_arm_surec103, calistir_arm_masa103, calistir_arm_fd, calistir_arm_smp_surec, calistir_arm_masa_eslik, calistir_arm_yigin102, calistir_arm_sabotaj103 | 268 | Geçti |
| calistir_bm_x86_boru | 461 | Geçti |
| calistir_bm_x86_surec_abi | 3 | Geçti |
| program103_iki_mimari | 704 | 64/74 eşleşme. On bilinen fark raporlandı. Yeni fark yok |
| calistir_bm_arm_gorev_bellek, calistir_bm_arm_es101 | 97 | Geçti |
| calistir_kabuk102, calistir_x86_kabuk100, calistir_x86_pencere100, calistir_x86_masa100 | 214 | Geçti |
| calistir_kapi_butcesi, calistir_kapi_kayit, calistir_uretilenler, calistir_kapi_yuzey, calistir_chatgpt_kopru, lint | 69 | Geçti. 65 üretilen dosya güncel, kart ve 322 köprü testi geçti |

Son seri tekrarlar `make -j1 -k`, ilk tekil koşumlar `make -j2` kullandı. Yeni ARM konukları KVM'de çalıştı. Mevcut çekirdek kapıları kendi TCG ve KVM örneklerini de çalıştırdı. Küçük RAM örneklerinde 1 GiB üst bellek alt deneyi atlandı. QEMU arama yolu boşken dört yeni betiğin başlatıcısı da ATLANDI bildirdi.

İki kısa hedefin son tekrarında KVM konuk süreleri süreçte 8,002 saniye, masaüstünde beş senaryo toplamı 13,802 saniyeydi. Bunlar derleme hariç süreler. Tam takımın süre farkı ölçülmedi. Sınıf ve bellek kayıtları kısa kapılara ait. Altı geçici çekirdekle iade, sinyal, ekran, boru, heap ve çocuk bekleme bozmaları geniş sınıfta. On dakikayı geçen karşılaştırma dayanıklılık sınıfında ve yalnız kendi hedefiyle çalıştırıldı.

İlk denemelerde gömülü SVC 61 dönüşü, boru örneğinin aygıt yolu ve izleyicide satır seçimi düzeltildi. Sonraki tekrarlar geçti. ABI kapısı artık mimari parçaların dışa verdiği işlev adlarını ve eski yolların ortak kaynaklarla aynı baytları okuduğunu da denetliyor.

`python3 -B tools/kapi/kapi_secici.py --taban origin/codex/dalga102` seçimi `test_tumu` oldu. Son paralel koşum talimatı uyarınca bu seçimi yürüten `make test_secili` ve toplu takımlar çalıştırılmadı. Teslim takımını entegrasyon çalıştıracak.
