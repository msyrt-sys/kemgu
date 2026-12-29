# Dalga 147 · Kullanıcı ELF hazırlığı

Yerel dal `codex/dalga147`, taban `e2b6748a`. Başlangıç 29.12.2026 03.30
(TSİ). ARM64 konakta x86_64 QEMU ve OVMF. Tek konuk, make en çok iki iş.
Kurulu araçlar ve bu dalın hazır derleyicisi kullanıldı. Konak dosyasını
yeniden üretmemek için yerel make çağrılarında `-o selfhost/konak.kem` verildi.
Teslim takımını entegrasyon koşacak.

## A · Ölçüm

Taban, bağımsız `make -j1 calistir_bm_x86_boru`. Bu yolda ELF önbelleği
kapalı. `test_tumu` ve `tools/kosucu/takim.py` ise tabanda da
`KEMGU_TAM_TAKIM=1` ile önbelleği açıyor. İki yolun kazancı ayrı değerlendirilmeli.

| Aşama | Saniye | Ölçüm sınırı |
| --- | ---: | --- |
| Kullanıcı programları | 505,475 | `surec_elf.py --toplu`, 75 ELF |
| Kâhinin ek derlemeleri | 242,595 | `derle` içinde kilitle, kemgu ve ir |
| Çekirdek ve EFI | 76,079 | `bm_x86_uefi_harness.sh`, soğuk |
| İmajlar | 3,181 | 5 kez `imajlar` |
| QEMU açılışı | 45,520 | 6 kez `boot` çağrısından konsol kurulumu sonuna |
| Deney ve kalan işler | 110,048 | Komutlar, ABI, disk denetimleri, kapanış, make gideri |
| Hata anına kadar | **982,897** | make çıkış kodu 2 |

Kabukta `BASH_ENV` ile çağrı sınırları, Python'da yalnız bu ölçüme ait
`sitecustomize` ile kâhin işlevlerinin giriş ve dönüş zamanları kaydedildi.
Açılışta `KABUK_HAZIR` satırı ayrıca sayıldı. Saniyeler ayrı yuvarlandı.
Kullanıcı derlemeleri bu sürenin %76,1'ini aldı. İkinci `kemgu.elf` tek
başına 234,760 sn sürdü ve ilk derlemeyle bayt bayt aynı çıktı.

### C147-001 · Tabanda Dalga 54 kaynak okuma hatası

`dolu, zincir, yon, abi, betik, metin` geçti. Ardından
`tests/qemu/dalga54_elf.py` içindeki ilk komut
`/ev/bin/kemgu.elf --llvm /ev/veri/kat.kem > /ev/kat.ll` beklenen
`KABUK_HAZIR` yerine `kemgu: kaynak okunamadi (sinir 1 MiB)` üretti.
Bu yüzden toplam, başarılı tam kapı süresi değildir. Taban imajının GPT'deki
ikinci bölümünü bağımsız FAT okuyucusuyla açtım. `VERI/kat.kem` (91 bayt),
`BIN/kemgu.elf` ve `BIN/ir.elf` konaktaki girdilerle birebir aynı.
Kaynağın SHA-256 özeti `24c4fabfc5ac974b4473fe7e170f69b89f57bd708eb22dcf361d070bad04bea3`.

```kem
işlev kat(x: tam32) -> tam32 { ver x * 3 + 1; }
işlev main() -> tam32 { ver kat(14)-1; }
```

Konakta `build/codegen --llvm --mimari x86_64-none` bu dosyayı derledi.
Sorunun derleyiciye mi yoksa konuk çalışma zamanına mı ait olduğu henüz
ayrışmadı. Kâhinin beklentisi ve derleyici kaynakları korundu.

A için `make test_secili TABAN=e2b6748a` iki kapı seçti. Belge 9/9 ve
üretim 65/65 geçti. `belge15_kahin.py:33` pencere denetimi tabanda
15,010 etkin saniyede zaman aşımına uğradı (make 2). Atlama yok.

## B · Derleme ve hazırlık

Mevcut önbelleğin anahtarına mimari, etkin bayraklar, clang ve ld.lld sürüm
çıktıları, araç programının içe aktarmaları eklendi. Araç ikilileri her
toplu çağrıda bir kez okunuyor. Her ELF ve anahtara bağlı özeti geçici
dosyadan ayrı ayrı atomik yayımlanıyor. Okuma, yayın ve budama kısa depo
kilidi altında. Aynı anahtar için derleme de kilitli. Tamamlanmayan veya
özeti tutmayan çift ıskalama sayılıyor. İsabette ELF denetimleri sürüyor.
Çekirdekteki gibi son kullanılan 64 kayıt korunuyor, ayrıca 64 MiB ELF
sınırı var. İki dizin karşılaştırmasında da önbelleksiz 75 referans ELF'in
tamamı birebir eşleşti (taban ve yeni kod, `diff -qr` 0). Taslak kodun
yalıtılmış deposunda son durumda 64 ELF kaldı.

`bm_x86_surec_harness.sh` artık tekil çağrılarda da önbelleği açıyor.
`KEMGU_ELF_ONBELLEK=0` eski derleme listesini ve doğrudan derlemeyi
koruyor. Senaryoların program kümeleri birleştiriliyor. Örneğin çocuk ve
düzenleyici ikişer ELF, V1 altı ELF, boru ilk aşamada 12 ELF istiyor.
İmajı kendi kuran, ELF kullanmayan kâhinlerde derleme yok. Bilinmeyen
senaryo ve dağıtım imajı tam liste alıyor. Kâhinler, tur sayıları, süre
sınırları ve denetimler değişmedi.

`147-onbellek.mk` dosyası kökte zaten okunan `110-mk-takim.mk` üzerinden
bağlandı. GNU make'in tek ara arşivi EFI, çekirdek ve merhaba ELF'ini
taşıyor. Her deney kendi diskini, OVMF durumunu ve diğer ELF'leri kuruyor.
Kuru koşumda çok süreç, V1, kaynak ve kabuk14 için **1 hazırlık, 13
harness çağrısı** sayıldı. İki önbellekten biri kapalıysa hazırlık ayrı.

## C · Kanıt

`make calistir_kullanici_onbellek147` 10/10 geçti (39,244 sn). İki gerçek
süreç aynı soğuk anahtara başvurduğunda bir derleme ve bir isabet gözlendi.
Kod baytı bozuk, 32 bayta kesilmiş, boş ve özet dosyası eksik kayıtlar
yeniden derlendi. Kapalı kip dolu depoda da derleyiciyi çağırdı.

Yalıtılmış kopyada her seferinde tek koruma kaldırıldı. Kaynak, iki düzeyli
modül, derleyici, bayrak, bağlayıcı ve kayıt özeti sabotajlarının her biri
`['isabet'] != ['derlendi']` ile kırmızı. Araç sürümünü dışlama eşit özet,
kapalı kipi yok sayma `['derlendi'] != []`, budamada sınırı bir artırma
`True is not false` verdi. Dokuzunun her birinde test çıkışı 1. Kopya
geri alındı, depodaki kodla olumlu testler tekrar geçti.

B ve C seçim önizlemesinde yeni `test/*onbellek*` dosyaları eşlenmediği
için `test_tumu` seçildi. Paralel koşum kuralı gereği bu seçimi çalıştırmadım.

### Yardım listesi düzeltmesi

İlk daraltmada kabuk14 için yalnız merhaba ve kedi seçmiştim. Gerçek QEMU
ilk `yardim` çıktısında eksik komutları yakaladı. Kabuk, kılavuz konularını
diskteki ELF'lere göre süzüyor. İki dosyalı seçimi yeni birim testi de
reddetti. `yardim_kayit.program_konulari()` ile 44 kaynak seçilince özgün
kâhin 5/5 geçti. Yeni kapının son sonucu **11/11**, 41,267 sn. Ayrı bir
make denemesinde iki tüketici aynı arşiv özetini aldı, tek hazırlık
çalıştı ve make arşivi sildi.

### C147-001 ek doğrulama

Yeni `boru` koşumu aynı altı deneyden sonra aynı komutta durdu (make 2).
Taban ve son koşumda `k.elf`, `kemgu.elf`, `ir.elf` ve Dalga 54'ün
`surec.fat` dosyaları `cmp` ile özdeş. İki bağımsız OVMF açılışında,
aynı derleyici ve örnekle şu ayrımı gözledim.

| Konuk işlemi | Sonuç |
| --- | --- |
| `cat /ev/veri/kat.kem` ve fiziksel bölüm yoluyla okuma | İkisi de 91 bayt birebir |
| `baslat kemgu --token /ev/veri/kat.kem` | Sözcük dökümü |
| `baslat kemgu --check /ev/veri/kat.kem` | OK, çıkış 0 |
| `/ev/bin/kemgu.elf --check /ev/veri/kat.kem > /ev/kat.txt` | Dosyada `OK` ve satır sonu |
| `baslat kemgu --llvm /ev/veri/kat.kem` | Kaynak okunamadı, çıkış 1 |
| Yönlendirilmiş `--llvm` | Aynı hata |

Hata yönlendirmeden bağımsız, konukta LLVM üretim yoluna özgü görünüyor.
Dalga 54 sonrası deneyler bu yüzden ölçülemedi. Aynı noktaya kadarki süre
207,935 sn. İlk 12 ELF 6,576 sn, üç ek derleme çağrısı 6,341 sn,
çekirdek 3,825 sn, imaj 4,158 sn, açılış 58,239 sn, kalan işler 128,797 sn.
Burada 15 ELF'in 12'si ve çekirdek isabetti. İlk ölçüm soğuktu.
