# Dalga 272 · Kapı güvenilirliği

31 Aralık 2026, İstanbul. Çalışma ağacı `codex/dalga272`, görev commit'i `41ec5819a`. Taban başlangıçta `h0/k121` = `fcaaea2be`. Çalışma sırasında bu başvuru ilerledi. Kapsam ve seçici için ilk değer kullanıldı. Paralel koşum ekine göre yalnız bölüm kapıları ve kapanış denetimleri çalıştırılıyor. Tam, geniş ve dayanıklılık takımları yok. Seçici kararları yalnız önizleme.

## 1 · Taban, 01.21–03.31

- `/home/msyrt/sinirli.sh taskset -c 12-15 make -j1 calistir_kem_os_arm` geçti. Turların hepsinde aynı ARM ürünleri ve `D84_ARM_HAZIR=1` kullanıldı. Dört CPU, dört işçi, her yüklü çağrıda ilk 55 sn veya kapı bitene kadar. Ek yük yokken 40/45, yükte 40/45 geçti. 90 günlükte 0 ATLANDI. ARM şemsiyesi bir kez Süreç 210'da, dokuz kez Açılış 223'te kırıldı.
- Aktarım 213'te model erken biterse üç konuk aynı anda başlatılabiliyor. İlk şemsiye bu alt hedefe ulaşmadan havuz iki işçiyle sınırlandı. İki seride de dört iş ve 120 sn sınırları aynı. İlk şemsiye 210'da durdu. Kalan dokuzunda AKTARIM213 OK.
- Koşucu üç CPU'yu ve tekrarlanan ek hedefi rc=2 ile reddetti. Ölçüm dizisi `build/272/once`. İlk koşucu ile depoya konan sürümün make seçenekleri ve yük komutları aynı. Kalıcı sürüm her deney için yeni dizin açıyor ve kırmızı kapı varsa seri sonunda 1 döndürüyor.

## 2 · Konuk ilerlemesi, 03.31–03.33

- Sanal saatle ekransız ARM olayı 5 sn'de kesiliyordu, vCPU saatiyle 8. saniyede tamamlandı. ARM 900 ve USB ağ komutu 150 yerine durmuş konukta 15 sn'de kırmızı. Üç taban bozması ve üç düzeltilmiş örnek ölçüldü.
- Süreç 210'da aynı QEMU'da 32 ayrı 16 çocukluk çevrim. Hazır satırı ile durdurulmuş iki boş vCPU arasında 23 kez 65.632 bayt geçici canlı fark, 9 kez sıfır. Bir bayt kalıcı fark bozması kırmızı. Aynı PID, çerçeve, canlı öbek, tepe ve kullanıcı ölçülerini karşılaştıran `calistir_surec210` ARM 3,39 ve PC 14,48 sn geçti. Öbek testi 3/3.
- `olc.py` adı ölçüm modülüyle çakışmasın diye uzun koşucuya `yuk_kos.py` adı verildi. Harita satırları eklenmeden seçici tam takım istedi, başlatılmadı.

## 3 · Ortak kaynaklar, 03.33

- 127.0.0.1'de seçilen ilk portu başka bir yerel dinleyici kapınca taban rc=1. Yeni koşumda 36829 dolu, 43401 hazır. Normal kurulumda tek deneme. Genel hata ve ortak 10 sn tavanı ayrıca sınandı. Sunucu yapılandırmasında yalnız portun verilme yeri değişti.
- İki hata görüntüsü artık benzersiz, bildirilen dosyalar. İki farklı içerik birlikte korundu. Aktarım 213 dört iş/iki yuva, sunucu, görüntü ve öbek sınamaları 8/8. `calistir_takim243` 20/20, imajın özel kopyası ve bozuk damga denetimleri dahil. Şemsiye altındaki 197 ve 212 yazılabilir imajlarını zaten geçici dizinlerde üretiyor. Sabit ARM girdileri yalnız okunuyor. İmaj üretimine değişiklik gerekmedi.

## 4 · Seri akış, 03.34–03.40

- `git grep -l 'SeriAkis(' 41ec5819a -- 'tests/*.py'` 44 dosya. `tests/qemu` içindeki gerçek konuklu kısa kapılardan dosya adı sırasıyla ilk onunu seçtim. Ortak tüketici artık okuduğu baytları ve izlenen süreci bildiriyor. İz yoksa özgün duvar tavanı korunuyor.
- `make -j1 D84_ARM_HAZIR=1 calistir_<ad>`, CPU 12–15, seri. Ad ve saniye değerleri ag104 40, ag105 15, bellek111 20, hizmet111 56, x86_kabuk100 11, kabuk102 28, kabuk_eslik116 52, kapanis111 22, x86_masa100 65, dosya_parca117 15. 10/10, 0 atlama. 152 komut iki mimaride eşit, HTTP 2000 istek, kapanışta 48 kısa ve bir kalıcı bağlantı, sıfır RST.
- Ortak sanal saat sınamaları dahil 18/18 geçti. Eski UART'ta 5 saniyede kesilen yavaş tek yanıt 8, parçalı yanıt 12. saniyede eksiksiz döndü. 900 sn bekleyen durmuş UART 15 sn'de hata verdi.
