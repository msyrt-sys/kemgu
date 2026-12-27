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
