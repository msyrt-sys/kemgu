# Dalga 117 ilerleme notu

28 Aralık 2026, İstanbul. Başlangıç 13.25, taban `412f6eee`. Paralel koşum eki gereği tam takım, geniş takım ve dayanıklılık takımı yürütülmedi. Seçici alt make'i doğrudan `-j10` ile çağırdığı için yerel `MAKE` sarmalayıcısı bunu `-j2` ile sınırladı ve yasak takım adlarını başlatmadan reddetti. Geçici imajlar bu çalışma ağacının build dizininde.

## A. Masaüstü

- Taban `make -j2 calistir_masa109` geçti. 4 dk 03 sn, ARM64 1 ve 4 vCPU için 39 kare ve 156 bölge GOP ile eşit.
- [Envanter](codex117_uygulama.tsv) 24 satır. Önceki karma akışlar yalnız fare kanıtı sayılmadı. Yeni `masa117.py` aynı altı uygulamayı her mimaride klavye ve fareyle ayrı açıp kapatıyor. İş akışında PSF, bağımsız RGB ve kapalı disk okunuyor. İkinci açılış aynı diski kullanıyor.
- İlk denemede son pencere arkasındaki duvarı düz renk sayan kâhin hata verdi. Satıra göre renk üretildi. 18 yuva açılınca görev çubuğundaki ikinci düğme 225 yerine 136 pikselde sınandı.
- Süreç yöneticisinin SONLANDIR isteğinden sonra x86 terminali de kapandı, ARM64 terminali kaldı. Ekran dökümü boş masaüstünü doğruladı. Sinyal 15 artık çökme sayılmıyor. Ön planda Ctrl+C ve çekirdek kapanış yolu değişmedi.
- `masa117.py --sabotaj` deney ELF'lerinde ikinci pencerenin başlığı çizilmedi. 2 mimari × 2 girdi × 6 ayrı uygulama kırmızı, ayrıca her dizinin sonunda yeniden açılan terminal de kırmızı. Odaksız ilk pencere ile boş ikinci başlık doğrulandı. ARM64 69,13 sn, x86 90,16 sn.
- 13.42 · `make -k -j2 test_secili TABAN=412f6eee` 5 dk 29 sn, altı seçili kapıdan beşi geçti. Masa eşliği ARM64 70,40 sn ve x86 49,80 sn, köprü 322 test. `calistir_kapi_secici` önkoşulu iki bayat harita bildirdi, kapanışa bırakıldı. ARM çekirdeğinin küçük RAM açılışlarında [24] üst bellek için beş koşullu atlama satırı var. Masa senaryosunda atlama yok.
