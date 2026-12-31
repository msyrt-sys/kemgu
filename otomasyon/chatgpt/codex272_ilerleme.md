# Dalga 272 · Kapı güvenilirliği

31 Aralık 2026, İstanbul. Çalışma ağacı `codex/dalga272`, görev commit'i `41ec5819a`. Taban başlangıçta `h0/k121` = `fcaaea2be`. Çalışma sırasında bu başvuru ilerledi. Kapsam ve seçici için ilk değer kullanıldı. Paralel koşum ekine göre yalnız bölüm kapıları ve kapanış denetimleri çalıştırılıyor. Tam, geniş ve dayanıklılık takımları yok. Seçici kararları yalnız önizleme.

## 1 · Taban, 01.21–03.31

- `/home/msyrt/sinirli.sh taskset -c 12-15 make -j1 calistir_kem_os_arm` geçti. Turların hepsinde aynı ARM ürünleri ve `D84_ARM_HAZIR=1` kullanıldı. Dört CPU, dört işçi, her yüklü çağrıda ilk 55 sn veya kapı bitene kadar. Ek yük yokken 40/45, yükte 40/45 geçti. 90 günlükte 0 ATLANDI. ARM şemsiyesi bir kez Süreç 210'da, dokuz kez Açılış 223'te kırıldı.
- Aktarım 213'te model erken biterse üç konuk aynı anda başlatılabiliyor. İlk şemsiye bu alt hedefe ulaşmadan havuz iki işçiyle sınırlandı. İki seride de dört iş ve 120 sn sınırları aynı. İlk şemsiye 210'da durdu. Kalan dokuzunda AKTARIM213 OK.
- Koşucu üç CPU'yu ve tekrarlanan ek hedefi rc=2 ile reddetti. Ölçüm dizisi `build/272/once`. İlk koşucu ile depoya konan sürümün make seçenekleri ve yük komutları aynı. Kalıcı sürüm her deney için yeni dizin açıyor ve kırmızı kapı varsa seri sonunda 1 döndürüyor.
