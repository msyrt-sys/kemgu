# Dalga 174 ilerleme

Taban `07125dffd`, yerel dal `codex/dalga174`. 29 Aralık, başlangıç 18.04 TSİ.
Paralel koşum eki gereği seçiciyi önce `python3 -B tools/kapi/kapi_secici.py --taban 07125dffd` ile denetliyorum. Tam takıma genişlediğinde yalnız ilgili kapıları çalıştırıyorum.

- 1 · 18.07 · NVMe/AHCI/USB hazır olma anı 40 µs senaryosunda 1000/1000/125 → 56/56/56 µs. Sabit 1000 geri konunca 1000/1000/1000, çıkış 3. Toplam vade ve COMRESET denetimleri geçti. Qtest önce ve sonra 6/6. Seçim 1 tam takım.
- 1 ek · 16 sürücü testi, x86 NVMe ve AHCI 20/20 açılış, x86 blok ve ARM bölüm kapıları geçti.
- 2 · 18.10 · 67 sektör 67 → 3 bildirim. Tek sektör geri dönüşü kırmızı. Boy, kesim, kısa yanıt ve kısmi hata denetimi, ARM bölüm ve FAT32 TCG/KVM yeşil. Seçim 2 tam takım.
- 3 · 18.16 · 32 × 16 KiB için 25280 → 1534 FAT bağlantı okuması. İmleç kaldırılınca çıkış 6, nesil denetimi kaldırılınca 11. ARM fd, fd yalıtımı, FAT32 TCG/KVM ve 17 FAT32 birim testi geçti. Seçim 3 tam takım.
- 4 · 18.18 · 64 KiB DMA için 8192 → 1 bariyer. Döngüye geri eklenince 8193 ve çıkış 1. Faz okuma sırası ayrıca ölçüldü. ARM NVMe iki BAR yerleşimi ve aygıtsız açılış geçti. Seçim 4 tam takım.
- 5 · 18.22 · Kirli 3594 sayfanın tümü ve iki bekçi QEMU TCG ile doğru. Eski memset geri konunca 14721024 > 1840128, kapı kırmızı. İlk deneyde alt bekçi BIOS bölgesine denk geldi (çıkış 5), tamponu RAM'e taşıyıp iki sürümü yeniden ölçtüm. x86 süreç matrisi ve hesap 10'ar açılış yeşil. Seçim 5 tam takım.
- 6 · 18.25 · 256 ayırmada 98432 → 256 bit okuması. İpucu yoksa 8320, sözcük atlama yoksa 512, ikisinde de çıkış 5. 4096 adımlık model, iki birim, ARM ve x86 SMP bellek yeşil. 50 süreç sonunda QMP 44784 boş çerçeve, öbek artışı sıfır. Seçim 6 tam takım.
- 7 · 18.29 · 131072 → 256 karşılaştırma, 17 → 3 sıralı istek. Eski modül çıkış 4, önden okuma kapalı çıkış 5. Ek model 1/2/3/7/16/65 yuvada toplam 9000 işlemde en eski kaydı doğruladı. x86 blok, ARM fd ve FAT32 yeşil. kesinti93 11, 12, 13 için kesme, tekrar açılış ve fsck geçti. Seçim 7 tam takım.
- 8 · 18.35 · 8 vCPU modelinde 71400 → 11400 µs sabit x86 beklemesi, ARM sayaç modelinde 2107 → 313 adım, PIT ve HPET modelinde 68020 → 48020 µs. Eski üç işlevle sırasıyla çıkış 2, 2 ve 1. ARM SMP 12/12, x86 APIC son koşum 10/10, x86 AP 2/4/8 ve kabuk 4 geçti. Seçim 8 tam takım.
- Ek sınamalar · ARM TCG ve KVM'de 67 sektörün her baytı ve konak imajı doğrulandı. Gerçek used.idx artışı 67 → 3. Ortak mutasyon yolunda nesil artırımı kaldırılınca açık dosya sınaması çıkış 16 verdi. Görevde ayrı bir ek iş listesi yok.

## Kapanış

- `make -j1 calistir_hiz174` 18.39.47–18.39.54 TSİ, 7 saniye. 32 bit HPET sarımı, 210 ms gecikme ve değişen VirtIO yapılandırma nesli dahil. Kayıt için yalnız `110-mk-takim.mk` içine bir include satırı eklendi. Ayrı QEMU sınıfı kapsam dışı bellek tablosuna kayıt gerektirdiğinden kirli sayfa deneyi x86 süreç kapısına önkoşul oldu.
- `calistir_chatgpt_kopru` iki kez geçti, son koşumda kart ve 322 test. `calistir_sabotaj158`, `calistir_kapi_kayit`, `calistir_kapi_kapsam`, `calistir_kapi_butcesi`, `calistir_uretilenler`, `calistir_belge_baglari`, `calistir_tarif_tasinabilir` geçti. `make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_belge154 lint` geçti.
- İlk kayıt denetiminde yinelenen VFS deseni düzeltildi. Belge denetimi yalnız kök ve `belgeler/` için tekil satır kabul ediyor. Bu kümeye belge eklenmediği için `codex174_belgeler.tsv` yalnız başlık içeriyor. İki yerel belge `docs/drivers/codex174_yerel.tsv` içinde kayıtlı.
- Sabotaj aracının ilk koşumunda bayat envanter bulundu. Kapanışta `python3 -B tools/sabotaj/denetle.py --yaz` ve `make -j1 uretilenler_yenile` ile üç tablo yenilendi. Yeniden denetimde 65 türev güncel. Sabotaj taraması 822 kayıt, 98 çözülemeyen aday, sıfır hata bildirdi. Bunların dördü bu dalganın ölçüm sırasında kaynak metne sayaç veya çağrı ekleyen satırları. Geniş koşum kaydı olmadığı için yerleşim doğrulanmadı.
- Koşucu birimlerinde shellcheck kurulu olmadığından 58 testin biri atlandı. Küçük RAM'li ARM konuklarındaki üst bellek yoklaması da koşul gereği atlandı. Ağdan araç indirilmedi.
- Her bölümde ve kapanışta seçici `test_tumu` döndürdü. Paralel koşum eki uyarınca `make test_secili`, tam, geniş veya dayanıklılık takımları çalıştırılmadı. Teslim takımı entegrasyona bırakıldı. Derleyici kusuru saptanmadı.

## Ek kapılar

- `make -j1 hiz174_sifir_qemu` son kodla 1840128 yazma, 3594 sayfa ve iki bekçi. Bağımsız konuk geçti.
- `calistir_x86_ortak_disk` NVMe ve SATA, 12 bozuk durum ve masaüstü geçti. `calistir_x86_bolum_kesinti` NBD 22 FLUSH, 11 grup. Tohum 80 ve 81 için 10'ar kesinti, yayın öncesi/sonrası dağılımları 3/7 ve 4/6. `kesinti93` son kodla da 11, 12, 13 geçti.
- `calistir_kem_os_arm`, `calistir_arm_h5_bolum` (12 ret, yaz/sil/dolu), `calistir_dosya_parca117`, `calistir_arm_fat_kabuk`, `calistir_arm_kesme111` geçti. x86 dosya kapısında aynı sürümde 1 MiB için bayt/blok ortancaları 112,98/42,00 ms. Bu karşılaştırma dalganın hız kazancını ölçmez.
- `calistir_bm_x86_acilis_suresi` TCG altında 650 ms eşiğinde 473,5 ms konak ve 371,6 ms konuk ortancasıyla geçti. `calistir_x86_akicilik89` geçti. 60,789 saniye boşta 99,97 Hz. Son ek kapı 18.47.53 TSİ'de tamamlandı.
- Taban farkı ve boşluk denetimi temiz. Kök Makefile, görev metni ve derleyici kaynakları değişmedi. Teslim yalnız yerel commit'lerden oluşuyor.
