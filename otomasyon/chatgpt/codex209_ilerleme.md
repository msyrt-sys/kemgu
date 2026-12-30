# Dalga 209 · yerel çalışma

Taban h0/k118-onar (b382eecd6), görev 39b62c256. Başlangıç 03.49 TSİ.
Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımları çalıştırılmadı.
Seçici tam takıma dönerse yalnız ilgili kapılar çalıştırılır.

1. 03.51 · Sekiz söz satırı. calistir_kem_os_arm 42 işaret, onbellek197_pc derlemesi ve UEFI_IMAJ OK. Tabanın imajları build/d209 altında. make -j1 test_secili TABAN=h0/k118-onar iki belge kapısı seçti, henüz üretim kodu değişmeden KAPI_YUZEY_HARITASI bayat (rc 2). Yenileme yalnız kapanışta.

2. 03.55 · KVM, PC TCG ve Linux vfat için 7/7 yük, her biri 1000 küçük dosya ve 64 MiB. ARM ve Linux ölçümü bağımsız 67.108.864 bayt denetimiyle tekrarlandı. PC ilk koşuda yalnız çıkışlar ve QMP, içerik denetimi son sürümde. Seçici test_tumu seçti, paralel ek gereği yürütülmedi.

3. 03.55 · TCG simge sayaçları, QMP ve kaynak okuması. Rastgele yazmada 985.142.106 komut, 2276 boşaltma. Dizin öneki ve tekrar kurulan veri kopyaları ayrıştırıldı. Seçim yine tam takım, çalıştırılmadı.
