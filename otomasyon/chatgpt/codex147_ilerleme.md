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

### Altı bağımsız kapı

Her satır ayrı `make -j1 calistir_bm_x86_…` çağrısı. İki sürümde de
`KEMGU_ELF_ONBELLEK=1`, kullanıcı ELF'leri ve çekirdek sıcak. Her iki
sürümde de 35/35 gerçek QEMU açılışı, sıfır atlama. Hazırlık süresi
make başlangıcından `surec_kahin.py` çağrısına kadar. ELF sütunları bu
aralıkta `surec_elf.py` çağrılarının toplamı. Bütün süreler saniye.

| Kapı son eki | Tur | ELF sayısı önce → sonra | Toplam önce → sonra | Hazırlık önce → sonra | Hazırlık payı önce → sonra | ELF önce → sonra |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cok_surec_cocuk_bolum_1 | 5 | 75 → 2 | 237,692 → 244,106 | 5,228 → 3,827 | %2,20 → %1,57 | 2,780 → 0,932 |
| v1_tam_bolum_1 | 5 | 75 → 6 | 205,421 → 172,325 | 3,425 → 4,633 | %1,67 → %2,69 | 1,695 → 1,945 |
| kaynak_editor_bolum_1 | 5 | 75 → 2 | 146,141 → 174,101 | 5,337 → 5,006 | %3,65 → %2,88 | 2,520 → 1,841 |
| kabuk14_1 | 5 | 75 → 44 | 238,141 → 262,283 | 3,967 → 4,420 | %1,67 → %1,69 | 1,244 → 1,954 |
| kaynak_cocuk_bolum_1 | 5 | 75 → 2 | 188,651 → 209,344 | 3,908 → 3,460 | %2,07 → %1,65 | 1,981 → 0,817 |
| cok_surec_hesap | 10 | 75 → 2 | 173,468 → 289,767 | 3,776 → 5,526 | %2,18 → %1,91 | 2,092 → 1,830 |
| **Toplam** | **35** | **450 → 58** | **1189,514 → 1351,925** | **25,641 → 26,873** | **%2,16 → %1,99** | **12,312 → 9,319** |

Ölçüme girmeyen ilk hesap koşumunda iki aynı toplu iş bir depoyu
dolduruyordu. İşler 44 ve 31 derlemeyi paylaştı. Hesap o koşumda da
geçti (747,228 sn), tabloya 75 isabetli bağımsız tekrarı aldım.
Sıcak ELF işlemi %24,3 kısaldı. Tekil make çağrıları arşivi paylaşamaz.
Hazırlık toplamı 1,232 sn, kapı toplamı 162,411 sn arttı. Konak paylaşımlı,
iki seride de bazı turlar sırasında konak derlemeleri sürdü. Tek örnekli
duvar süresi farkından nedensellik çıkarılamaz. İlk ELF çağrısından ikinci
çağrıya kadar ölçülen ortak bölüm altı kapıda 20,849 sn. Aynı make içinde
bu bölümün bir kez çalışmasının tahmini kazancı 17,374 sn (5/6).

**Soğuk ELF deneyi.** Kapı başına ayrı boş depo, aynı `--toplu` komutu
ve seçilen programlar. Yukarıdaki sırada 6,953 / 20,848 / 9,171 / 502,351 /
5,652 / 5,327 sn. 58 ürünün tamamı referansla aynı. Kabuk14 tek başına
pahalı derleyici ELF'ini de istiyor. Tabanda altı kapının aynı 75 programı
yeniden derleme maliyetini A'daki tek örnekle hesaplarsak 6 × 505,475 =
3032,850 sn. Yeni seçimle ölçülen 550,302 sn, bu soğuk derleme tahmininin
%18,1'i. Bu oran sıcak takıma uygulanamaz.

### Takım hesabı

`tools/kosucu/sureler.tsv` yerel sütunundaki 211 süre toplamı 11534,621 sn.
`tools/kapi/siniflar.py` grafiğindeki 333 kapıdan yeni kapıyı çıkarınca
332 eski kapı kalıyor. `tools/kosucu/takim.py` içindeki yerleşim kuralıyla
eksik 121 kapıya pozitif sürelerin medyanı 19,485 sn verildi. Taban iş
toplamı **13892,306 sn**. Altı satırın geçmişi sırasıyla 151,329 / 171,887 /
109,765 / 183,535 / 145,539 / 133,730 sn. Kalan kapıları sabit tutup
bu altı süreyi kendi son/ilk oranlarıyla çarptım. Yeni test için 41,267 sn
ekleyince **14055,190 sn (+%1,17)** çıktı. Yalnız hazırlık değişimini
uygulamak için çarpanı `1 + (yeni hazırlık − eski hazırlık) / eski toplam`
alırsak **13934,796 sn (+%0,31)**. Ortak arşiv kazancı iki modelde de
düşülmedi. Kırmızı boru kapısının geçmişine dokunulmadı.

Bunlar seri iş tahminleri. Tam takımın paralel duvar süresi ölçülmedi.
**Yarı süre hedefi doğrulanmadı.** Sıcak kapılarda ağırlık konuk
çalışmasında. Deneyleri ve tur sayılarını korudum.

## D · Teslim

29.12.2026 04.54 TSİ, başlangıçtan yaklaşık 84 dakika sonra. Aşağıdaki
hedefler yerelde tek iş ile çalıştı. Hepsinin son çıkış kodu 0.

| Hedef | Sonuç |
| --- | --- |
| `calistir_kullanici_onbellek147` | 11/11 geçti |
| `calistir_kapi_kayit` | 950 farklı kapı, 94 gerekçeli istisna |
| `calistir_kapi_kapsam` | 631 çağrı kalıbı ve 631 giriş |
| `calistir_kapi_butcesi` | 333 kapı sınıflandı. 58 birim testinden 57 geçti, 1 atlandı |
| `calistir_uretilenler` | 65/65 güncel, denetimde 0 yenileme |
| `calistir_chatgpt_kopru` | Kart ve 322 test geçti |
| `lint` | Uyarı yok |

Bütçe kapısında `tests/kosucu/kurulum_test.py:57` sistemde ShellCheck
bulamadığı için kendi ShellCheck testini atladı. Üretim denetiminde ilk
fark iki haritaydı. Sonda bir kez `uretilenler_yenile` çalıştırdım.
Yalnız `belgeler/KAPI_YUZEY_HARITASI.md` ve `tools/kapi/surucu_kapilari.tsv`
değişti. Bunlar son ve ayrı commit'te.

**Açık kalan iki QEMU hatası** tabanda ve son sürümde tekrarlandı.
Boru için C147-001 yukarıda. `calistir_bm_x86_belge15` bağımsız tekrarda
da `belge15_kahin.py:33` pencere görünürlüğünde zaman aşımı verdi
(15 sn sınırı, konak 55,018 sn, etkin 12,470 sn). İki tanı dizinindeki
53'er ELF'in adları ve içerikleri birebir aynı. Kâhinleri ve derleyiciyi
değiştirmedim. Yerel günlükler `build/d147/`, başarısız koşumların
çalışma dizinleri `build/d147/tani/` altında.

D seçim önizlemesi de `test_tumu` döndürdü. Paralel koşum talimatı
uyarınca tam, geniş ve dayanıklılık takımlarını çalıştırmadım.
`git diff --name-only e2b6748a` çıktısındaki dokuz dosyanın tamamı
görev kapsamındadır. `git diff --check` temiz. Dal yerelde kaldı.
