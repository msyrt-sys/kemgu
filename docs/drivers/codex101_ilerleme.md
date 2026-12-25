# Dalga 101 · İlerleme

- A · Taban a49e41cb doğrulandı. İki IR üretildi, AP denetimi 110 işlev, 0 bulgu. 514 ad tarandı. [Envanter ve sınırlar](codex101_bulgular.md).
- Makinede iki QEMU, LLVM ve derleyici hazırdı. Kök bootstrap hedefi yok. Başlangıç nesneleri -j2 ile kuruldu. Paralel koşum eki gereği tam takım yok. test_secili içte -j10 kullandığından bölüm kapıları doğrudan çağrılıyor.

- B · `python3 -B tests/qemu/dalga101.py` ve `python3 -B tests/qemu/dalga101_sabotaj.py` geçti. Sırasıyla ARM64 / x86_64, 16/16 kesme, 0/0 fark, iç içe IRQ ve sistem çağrısı girişinde 1504/1328 bayt. İki ardışık görevde boyama 848/760 bayt. Alt sınır ezildiğinde iki konuk da beklenen panikte durdu. Geri yükleme bozulunca 4/33 sözcük farklı. Sınır denetimi bozulunca her iki konuk da üçüncü görevi paniksiz tamamladı.

- C · Çekirdek kanalında 8 × 100.000 ileti ve dolu/boş, kapalı uç kontrolleri geçti. Doğrudan dil kanalı 1/1 geçti, çok uçlarda C101-001 açık. Değeri çift sayıya yuvarlayan sabotaj 50.000 kayıp ve 50.000 yineleme verdi.
- C · 100.000 görev turu, ARM64 200.020 tık, x86 200.021 tık. Isınma sonrası ve sonda iki canlı blok, sıfır dil görevi ve bir ana yuva. Yuva aramasını bozunca iki mimaride YENIDEN HATA alındı. İki eski görev belleği kapısı geçti. Beşer sabotaj tüm icount koşularında yakalandı. ARM KVM bilgi turlarında bölge ve sahiplik sabotajları birer kez sessiz kaldı.
- C · ARM64 KVM ve TCG, 2 ve 4 CPU. Her işçi 100.000 turu bitirdi. Kilit ve semafor toplamları 200.000 ve 400.000. KVM bilet toplamları 200.123 ve 427.935, TCG 200.007 ve 414.377.
- Maskeyi kaldırma sabotajı her iki mimaride 2/2 kanalını 12.000 kesmede durdurdu. C101-001 küçük örneği ARM64 IR olarak derlendi.
- C · Ortak işçi gövdesiyle x86_64 TCG 2 ve 4 CPU da geçti. 200.669 ve 425.426 bilet. ARM64 KVM tekrarı 211.651 ve 423.912 bilet.

- D · Tek işlemciye bağlı QEMU ve yükle altı kapıda iki tur, 12/12 geçti. G50, G56, G76, G90 ve HTTP belirtileri tekrarlanmadı. [Kapı başına süre ve gözlemler](codex101_bulgular.md#d--yük-altında-kapılar). OVMF kabuğunda gerçek yankı, sahte sokette eksik ve parçalı yankı, UART akışında iki parçaya bölünen işaret sınandı.
- B ve C · Son ölçümde ARM64 ABI için D8–D15 saklandı. SVC önünde 1568/1328, ana yığının desen taramasında 1744/1472 bayt görüldü. İşçi başına derinlik BSP ve AP için ARM64 1072/1056, x86 1304/504 bayt. İki tüketicinin birleşik sırasını bozan negatif deney iki mimaride de PANIK üretti. Her sayısal görevden sonra bölge, ilk blok, yığın ve kayıt serbest listede bulundu.
- E · `make -j2 calistir_bm_arm_es101 calistir_bm_x86_es101` 41 saniyede geçti. `python3 -B tests/qemu/dalga101_sabotaj.py` iki mimaride altışar kasıtlı bozmayı ve UART kontrollerini doğruladı.
- Ek · Dört çekirdekli ARM64 KVM geçti. Sanal kesme gecikmesi p50/p99/en çok, 512 örnekte ARM64 1824/1824/1824 ns, x86 1676/1676/1676 ns. Sekiz saatlik hedef kaydedildi. Paralel çalışma talimatı gereği uzun deney ve tam takım çalıştırılmadı.

### Teslim denetimi

- `git fetch origin` sonrası `git merge --no-edit origin/main` günceldi. `git merge --no-edit origin/entegre/97` ile 02f89725 alındı. Görev dosyasının içeriği 57f12e3f ile aynı. Dalga tabanına göre onun dışında 43 yol var. Hepsi izinli. main ile 204 yolun 122'si kapsam dışında ve tamamı entegrasyon tabanında mevcut.
- `make -j2 calistir_chatgpt_kopru` kart ve 321 testi geçti. `make -j2 calistir_kem_os_x86 calistir_belge_kapisi` geçti. Değişen 21 Python dosyası derlendi, tuş çağrılarının parametreleri sahte QMP ile denetlendi. Her menü senaryosu ayrı bir QEMU'da koşulmadı.
- `make -j2 uretilenler_yenile` iki haritayı yeniledi. `make -j2 calistir_kapi_kayit calistir_kapi_butcesi calistir_uretilenler` geçti. 844 kapı, 284 sınıflandırılmış hedef, 185 QEMU kaydı ve 65 güncel türev. Koşucu birimlerinde 58 testten biri shellcheck bulunmadığı için atlandı.
- `make -j2 -f Makefile -f tests/drivers/Makefile.drivers lint` uyarısız geçti. `git diff --check` hem main hem dalga tabanı için temiz.
