# Dalga 242 · Süreç başlatma ve komut çalıştırma

- Boş süreç için konuk komutu ARM64’te %16,25, x86_64’te %12,44 azaldı.
- 1 MiB ELF için azalma sırasıyla %48,77 ve %80,82.
- Boş sistem çağrısı %5,97 ve %6,70 ucuzladı. Boru turunda %0,95 ve %0,38 artış var.
- 10.000 komut dizisi iki çekirdekte de Python beklentisini sağladı. UART çıktıları bayt bayt aynı.
- Linux’a göre en yüksek oran ARM64 büyük ELF’te kaldı. KEMGU burada 1,27 kat komut yürütüyor.

## Ölçüm

[Taban](codex242_ilk.tsv) f88e6c9c5 ile aynı kaynaklı b5c83d170.
[Son ölçüm](codex242_son.tsv) 3c7930d9b çekirdeğinden.
[Simge dökümü](codex242_dokum.tsv) her pencerenin tamamını, iki özet
ise ilk on çekirdek simgesini ve işlem başına toplamı verir.
Aşağıdaki değerler iş başına konuk komutu, son sütun son ölçüm / Linux.

| Mimari | İş | Önce | Sonra | Linux | Oran |
|---|---|---:|---:|---:|---:|
| ARM64 | Boş süreç | 210111,5 | 175969,5 | 199430,6 | 0,882 |
| ARM64 | 1 MiB | 1705184 | 873556 | 686528,5 | 1,272 |
| ARM64 | Boş çağrı | 615,0 | 578,3 | 728,0 | 0,794 |
| ARM64 | Boru turu | 5034,8 | 5082,8 | 16813,5 | 0,302 |
| ARM64 | Geçiş tahmini | 2517,4 | 2541,4 | 8406,7 | 0,302 |
| x86_64 | Boş süreç | 57215 | 50098,4 | 308911,3 | 0,162 |
| x86_64 | 1 MiB | 1681227,5 | 322467 | 623744,5 | 0,517 |
| x86_64 | Boş çağrı | 224,0 | 209,0 | 244,0 | 0,857 |
| x86_64 | Boru turu | 4939,3 | 4958,2 | 14659,1 | 0,338 |
| x86_64 | Geçiş tahmini | 2469,6 | 2479,1 | 7329,5 | 0,338 |

QEMU 8.2.2 TCG, tek vCPU. Her sütunda üç ayrı açılış arasından o işin
en az komutlu penceresi seçildi. [207 sayacı](../../tests/cekirdek207/say207.c)
çeviri bloğunun ilk adresine yazar. Kesilen bloklar, kesmeler, içe açma
ve x86 REP yinelemeleri sayımı etkiler. Kullanıcı adresleri çocukla
ebeveynde çakıştığı için ikisi birlikte sayıldı. Süre ve fiziksel
makine hızlanması bu veriden çıkarılamaz.

- Bir ısınma sonrası sekiz boş, iki büyük çocuk. Başlatma, yükleme,
  çalışma, çıkış ve bekleme pencerede. Her iki büyük dosya 1048576 bayt.
  240 veri sayfasının her birinde ilk ve son bayt sınanıyor.
- KEMGU’da FAT önbelleği ve özel sayfalar, Linux’ta initramfs ve
  durağan ELF kullanılıyor. Linux clone ile execve öncesinde adres
  alanını paylaşır, ELF sayfalarını talep üzerine yükleyebilir.
  Yerel Linux konukları ARM64 7.0.0-1028-nvidia ve x86_64 6.8.0-139-generic.
  Ayrı kullanıcı çalışma zamanları ve dosya sistemleri de orana dahildir.
- 512 kez tanımsız çağrı 999 için -38 aranıyor. İki boruyla tek bayt
  ısınması ve 64 tek baytlık yankıdan sonra çocuk çıkışı pencere dışında.
  [207](codex207_bulgular.md) gibi turu ikiye bölmek geçiş başına
  IPC maliyetini tahmin eder. Çağrı ve zamanlayıcı da bu sayıya dahildir.

## Yükleme ve ek turlar

ARM64 önce her 64 KiB için sıfır dolu bir diziye okuyor, oradan
özel sayfalara kopyalıyordu. Şimdi her parçada aynı ad, nesil ve boy
denetimlerinden sonra önbellek isabeti doğrudan sıfırlanmış özel
sayfaya gider. Eksikte izin denetimli eski okuma yolu kullanılır.
Birinci turda büyük pencere 3410368 komuttan 1882120’ye indi.

x86_64 tek çağıran ks_baslat üzerinden ks_elf_plan içinde
elf64_plan ve kxs_segmentler ile doğrular. Hazırlama aynı planı
ikinci kez dolaşmaz. Planın yol, çalışma dizini ve içerik sürümü
koşulları duruyor. Önbellek dolumu ve geri yükleme ayrık alanlar
arasında ks_bayt_kopyala kullanır. Sıcak planda kapasite değişmez.
Büyük pencere 3362455 komuttan 656774’e indi.

İkinci turda Linux oranı en yüksek üç işe dönüldü. ARM64 büyük
parçalarda bitişik çerçeve deniyor, parçalanmada tek sayfaya dönüyor.
İadede sahip tablosunun yalnız tahsis görmüş öneki taranıyor.
Üst sınır ancak havuz tamamen boşalınca sıfırlanıyor. Büyük pencere
1762868, boş süreç 1503338 oldu. x86_64 yerel hizmetlerin üstündeki
numaraları aynı vekile yönlendirince 512 çağrı 114700’den 107020’ye indi.

Üçüncü turda x86_64 yönlendirmesini süre ölçümünün içinde öne almak
103436 komut verdi. Ancak PID okuma yolunda dört ek yazmaç
saklanıyordu. IPC207 PID penceresi 1291031 yerine 1395902 komut
ile 1320000 sınırını aştı. İkinci turun yönlendirmesine dönünce
1291060 komuta indi. Bu nedenle son x86_64 ölçümlerinde ikinci
turun kodu kullanıldı.

ARM64 süreç kaydında hizalı tam satırlar DC ZVA
ile, uçlar sözcüklerle temizleniyor. Tek dolu yuva çalışan sürece
aitse çocuk taraması atlanıyor. 64 KiB’ı tek seferde önbellekten
okuma denemesi diğer değişikliklerle bile %2,49 verdi ve çıkarıldı.
Boru ve geçişte %3 altı farkı kazanç saymadım.

Adres uzayı, sayfa izinleri, her sayfanın sıfırlanması, TLB işlemleri
ve ortak salt okunur sayfaların tam karşılaştırması korundu.

## Kabuk ve eşlik

x86_64 kabuğu komut adını ve ilk boşluğun konumunu yeniden kullanıyor.
Yalın satırda zincir taraması yönlendirme ve genişletme gerekip
gerekmediğini de saptıyor. Takma ad açılırsa satır yeniden inceleniyor.
Komut ararken metin karşılaştırması ilk farklı baytta bitiyor. Boş
ve kurulmamış metnin eşitliği korunuyor. İkame çıktısında tamponun
boyu baştan biliniyor. ASCII doğrudan metne dönüşüyor, diğer baytlar
önceki UTF-8 çözümlemesinden geçiyor.

[Üreteç](../../tests/surec242/kabuk.py) 242 tohumuyla 14 kalıp arasından
seçiyor. Değişken, dizi, aritmetik, alıntı, takma ad, koşul, iç içe
ikame, boş çıktı, boşluklar ve Türkçe metin var. Aynı 40 FAT betiği
iki çekirdekte 250'şer dizi çalıştırdı. Her satır Python beklentisine
uydu. Komut yankısı ve hazır işareti dahil 177858 bayt UART çıktısı
`cmp` ile eşit. SHA-256 değeri
`78d0bc81d5d125cd3bf02e499466194bdfecc21317bb410ee5685ccd53205491`.

İlk 500 dizi için açılış sonrasındaki `kb_*`, `bm_esit` ve
`kem_nul_ara` simgelerinin toplamı 27935739 komuttan 16301346'ya
indi (%41,65). Bu alt toplam ekran kaydırmayı ve diğer simgeleri
kapsamıyor. Arama testi `bos`, `bos.elf` ve bulunmayan adı ayrıca sınar.

## Kapının duyarlılığı

`calistir_surec242` iki TCG konuğunda sayaçları ve çocukların
sonuçlarını, x86_64'te ayrıca 10000 diziyi denetler. Her pencere için
yalnız kullanıcı, sıfır kullanıcı ve tam tavanda toplam olmak üzere
24 yapay bozmayı reddeder. Eski çekirdeklerde ARM64 büyük ELF
3410368 ile 2200000 sınırını, x86_64 boş süreç 457720 ile 440000
sınırını aştı. Kapı için derlenmiş ARM görüntüsü kullanıldı.

Geçici konuklarda hatalı mimari, kısa başlık ve yalnız X izni
örneklerini geçerli çocukla değiştirmek sırasıyla 2, 3 ve 4 verdi.
Boş çocuğun çıkışını değiştirmek 5, büyük ELF'in son baytını bozmak
6, beklenen -38'i değiştirmek 7, yankının 34. baytını değiştirmek 22
verdi. İlk komutun etiketini yalnız konukta değiştirmek ilk satırda
yakalandı. Dalga 210'un iki mimarideki 2000 turluk sınamaları da
adres alanlarını ve çerçeve iadesini denetledi.

## Tekrarlama

İki derleyici hedefinin build altında hazır olduğu dalda önce
`make -j2 calistir_kem_os_arm`, ardından
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers onbellek197_pc`.
Linux için açılmış ARM Image ve x86 bzImage yerel olarak build/d242
altına konur. Linux konuklarının ağ kartı yoktur. Aynı ölçüm aracını taban ve
son çekirdekle çalıştırırken çıktı öneki sırasıyla ilk ve son olur.
Aşağıdaki komutlarda günlük dizini `build/d242` ve önek `son`.

```sh
s=/home/msyrt/sinirli.sh
p=tests/surec242
d=build/d242
mkdir -p "$d"
for m in arm64 x86_64; do
    "$s" python3 -B "$p/olc242.py" "$m" --tur 3 >"$d/son-$m.log" || exit 1
done
"$s" python3 -B "$p/olc242.py" arm64 --linux "$d/Image" --tur 3 >"$d/linux-arm64.log"
"$s" python3 -B "$p/olc242.py" x86_64 --linux "$d/linux-x86" --tur 3 >"$d/linux-x86_64.log"
python3 -B "$p/rapor.py" "$d" son
# Tabanın ilk-*.log dosyaları da aynı dizindeyse
python3 -B "$p/rapor.py" "$d" dokum
"$s" python3 -B "$p/kabuk.py" --profil --adet 500
"$s" python3 -B "$p/kabuk.py" --kaydet "$d/son.uart"
# Önceden saklanan taban kabuğuyla karşılaştırma
"$s" python3 -B "$p/kabuk.py" --pc "$d/pc0" --kaydet "$d/ilk.uart"
cmp "$d/ilk.uart" "$d/son.uart"
"$s" make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1 calistir_surec242
```

Linux imajlarının SHA-256 değerleri

- ARM64 `d2b9858e329605d11fddc44d06d4707995c888aa7e198962c9a5d051e102908b`
- x86_64 `0066409132868538bc0c9076f60131025775d5bbd8617df074d059f91b584918`

## Kalanlar

ARM64 büyük ELF'in iki çalıştırmasında 929078 komut do_oku içinde.
Okuma önbelleği kapsam dışında. Boru turunda iki mimaride de
zamanlayıcı ve FD yolu maliyeti sürüyor. KVM ve fiziksel donanımda
hız oranı ölçülmedi. Linux araçları kapının parçası değil.

[İlerleme ve kapılar](../../otomasyon/chatgpt/codex242_ilerleme.md) ile
[C242-001](codex242_yamalar/C242-001.md) ayrı kaydedildi.
