# Dalga 71 — paralel geliştirme

Başlangıç 20.12.2026 07.07 TSİ, görev 22941a25, Dalga 70 tabanı 80d88b03.
Seçici tabanı her bölümün öncesindeki son commit. Ara takım kullanıcının son talimatıyla 10. bölümden sonra.

## 1. Envanter
17 izlenen çıktı ve üretici/girdi yolları doğrulandı. Sekiz fikstür boş çalışma dizininde birebir üretildi.
Çift hedef eklenince envanter kontrolü rc=1, geri alınınca rc=0.
Seçici 22941a25, 4 kapı. İlk günlüğün kabuk sarmalayıcısı değiştiği için rc kayboldu.
Aynı commit kısa yollu build/t1 kopyasında yeniden koştu, rc=0 (iki BELGE15 OK).

## 2. Ortak üretim ve tazelik
17 ayrı bayatlatma, 17 kırmızı (rc=2). Geçici depo kopyasında iki yenilemede fark yok.
Kayıt, kapsam, yüzey ve T045 geçti. Kök Makefile tam takım seçtiği için yerel MAKE sarmalayıcısı
yalnız bu tam takım isteğini erteledi. Diğer dosyaların gerçek seçimine kayıt, kapsam, seçici ve yüzey
kapılarını ekledi. Varsayılan seçici politikası değişmedi. Taban eaf978dc, 8 ara kapı rc=0.
İki BELGE15 OK, kart + 308 köprü testi.

## 3. Birleşme
Geçici depoda sol ve sağ dal aynı iki çıktıyı bozdu. Önerilen nitelikler ve yerel sürücüyle
gerçek birleşme tamamlandı, iki çıktı da tabanla birebir aynı. Eski tablonun sonuna eklenen çift
desen ilk denemede gözden kaçtı, düzeltmeden sonra reddedildi. Git örneği soket açmadığından
uzun yol denetimi o örnek için kaldırıldı. Taban 7e9500c3, 3 kapı rc=0.

## 4. Sürücü tarifleri
Tek taşıma commit’i 5ead93e1. 51 parçanın sıralı birleşimi eski dosya ile bayt bayt eşit.
GNU make -pnrR ile boş hedefte adlar, önkoşul sırası, hedef değişkenleri ve tarifler karşılaştırıldı.
Tek başına 858 hedef ve 831 tarif, kökle 1551 hedef ve 1323 tarif. test_tumu 231 önkoşul.
OS=Windows_NT ile 859 ve 1552 hedef, tarif sayıları aynı. Her dört fark kümesi boş.
Dalga 28 tarifine -B eklendiğinde karşılaştırma yalnız calistir_dalga28_kilavuz için kırmızı.
Gerçek mingw32-make kurulu değil. Taban 3045f774, 2 kapı rc=0, kart + 308 test.

## 5. Kapı haritası
18 eski parça ve Dalga 71 kaydı, ardından güncel sürücü türevi. Eski sabit önek byte düzeyinde korundu.
Son parçayı atlayan okuyucu rc=2. Makefile desenini ikinci bir dosyaya eklemek kayıt kapısında rc=2,
birleşme betiğinde rc=1 verdi. İki tanıda da dosya ve satırların ikisi var.
Taban 5ead93e1, 4 kapı rc=0. f6f78871..5ead93e1 aralığında sabit haritada 46, Makefile'da 13,
üretilen sürücü kayıtlarında 7 değişiklik var. İki bütçe dosyasında, kapi_disarida ve kapsam tabanında
sıfır değişiklik var. Bu tablolar bölünmedi.

## 6. Taşınabilir tarifler
52 çok yollu PYTHONPATH ataması kaldırıldı. Konak başlatıcısı yolları depo kökünden kuruyor.
53 dosyalık taramada ayrı ayrı eklenen iki dizinli PYTHONPATH, /dev/fd ve /tmp rc=2.
ARM RAMFB kapısı her iki derleyicide geçti. Dalga 68 --help içe aktarmaları geçti.
Taban ba0b800c, kök Makefile seçimi 2. bölümdeki yöntemle ertelendi, 6 ara kapı rc=0.

## 7. Yük raporu
Taban 3bb207a1, 3 kapı rc=0. 54 koşucu testi, bir atlama. Hatalı ölçümü medyana katan
mutasyon rc=1. Gece yarısında yıl geçişi, boşluklu dizin, ters süre ve 4/5 sütun sınandı.
İlk -j10 örneği 8 hedef ve ARM önkoşulu, 116,49 sn. Kilit alınmayan ara ölçümde bekleme bilinmiyor.
Kapatma kapısı 116,45 sn (yerel referans 12,54), ARM OS 24,91 sn (16,48), PAT 14,70 sn (9,40).
Kapatma kapısı ara koşuda kullanıcı ELF önbelleği kapalıyken iki derleyicide belleğe alınmadan derleniyor.
Bu örnek tek başına QEMU çekişme maliyetini vermez.

## Ek envanter doğrulaması
İlk 17 dosyaya temiz dizinde üretimi birebir doğrulanan 42 hedef eklendi. 59 hedefin her biri
ayrı ayrı bozuldu, make calistir_uretilenler 59/59 rc=2. İki yenilemede fark yok. Birbirine
bağlı iki hedef birlikte bozulunca tek yenileme ikisini de düzeltti. Taban 84416d04, 3 kapı rc=0.
Dalga 42–44'ün eski tek dosya okuması lint'te kırmızıydı. Okuyucular düzeltildi, lint rc=0.
6ee325d4 için geçmiş seçici eksik belge kapısı bildirdi. Eşleme düzeltildi, aynı denetimde
0 eksik kapı kaldı. Düzeltme tabanı 6ee325d4, 3 kapı rc=0. İki dal deneyi yeni TSV dizini ve
59 çıktıyla da geçti, çift desen 00-cekirdek.tsv:6 ve 99-deneme.tsv:1 konumlarıyla reddedildi.

## 8. QEMU yuva deneyi

Taban e21b0d21, 2 kapı rc=0. Altı koşumun her birinde aynı dokuz kapı geçti.
Üç yuva medyanı 134,46 sn, doğal paralellik medyanı 129,32 sn. Sınırı kaldırma
deneyi 5,14 sn daha kısa sürdü. Kalıcı değişiklik yapılmadı. Koşum sırası ve
sınırlar [bulgularda](codex71_bulgular.md) kayıtlı.

## 9. HDA açılışı

Q35 üzerinde PCI seri çıkışı, intel-hda ve hda-duplex ile eski çekirdekte
aynı BDF için erken halka hatası ve üç keşif görüldü. Açılışta tek bağlamanın
ardından SOL ve ESP aynı satırları kullanıyor. QMP'den aygıt adresi okundu.
Konakta ESP ve ikinci FAT raporları bayt bayt karşılaştırıldı. İki derleyicide
kodek varken tek bağlı satırı, yokken gerçek hata görüldü. İkinci keşif
eklenince kâhin rc=1 verdi. İlk test-dalga71 koşumu eksik QEMU bellek satırını
yakaladı. Tek 256 MiB konuk kaydı eklenince test-dalga71 rc=0. Lint ve
paylaşım denetimi geçti, 1.792 kayıtta çakışma yok.
Dalga 63 WAV ve Dalga 55 cAVS iki derleyicide de geçti. Taban 3174b876,
Makefile'ın tam takım isteği 2. bölümdeki yöntemle ertelendi, 12 ara kapı rc=0.

## 10. Teslim hazırlığı

İlk birleşme denetiminde origin/main 7da72351. Görev dosyası 22941a25 korundu.
Kapsam denetiminde hem görev tabanı hem PR farkı incelendi. Yasak alanlarda
değişiklik yok. Belge ve komut örnekleri için [birleşme adımları](dalga71_birlesim.md).

## Ek havuz

Entegrasyon betiğine eklenecek çağrı, durma koşulları, çakışma sonrası denetim
ve isteğe bağlı nitelikler belgelendi. Entegrasyon betiği değiştirilmedi.

Taban 4b99c27e, 2 belge kapısı rc=0. Birleşme betiği 59 güncel çıktı ve
0 değişiklik bildirdi. Kapı kaydı 288 üye ve gerekçeli 32 istisna doğruladı.
Görev tabanına göre 103, Dalga 70 dahil origin/main farkında 157 dosya var.

## Ara tam takım 10

20.12.2026, 3d1f2582, `make -j10 --output-sync=target test_tumu_olcum`,
rc=0. Saat 07.48.17'de sıraya girdi, 08.54.25'te kilidi aldı (3.968 sn).
Ölçülen süre 1.377,44 sn (22 dk 57 sn), paralellik verimi %92,4. Ölçümde
269 kapı (133 x86 QEMU, 25 ARM QEMU, 68 derleyici, 43 diğer), sıfır hata
ve sıfır yeni geçici dizin. 18 ATLANDI satırının 12'si artımlı derleme
sayaçları, beşi konuk üst bellek koşulu, biri Lean açıklaması.

Yerel medyanlara göre en büyük uzamalar x86 boru +206,18 sn, çekirdek
önbelleği +49,43 sn ve ARM ağ +18,99 sn. Bu üç kapı süre bütçesi uyarısı
verdi. Tavanlar değiştirilmedi. Kilit günlüğü tek başına diğer dallardaki
ara iş yükünü göstermiyor.

## Teslim birleşmesi

Ara koşumdan sonra `git merge origin/main` ile 43c2d0c7 (Dalga 66) alındı.
Çakışan kaynaklarda Dalga 70'in aynı birleşmesindeki 406d09db ile içerik
eşitliği doğrulandı. Dalga 66 için özgün tarif bloğu ve altı ek desen ayrı
dosyalara taşındı. Özel vektör kuralı genel desenden önce kalıyor.
Birleşme betiği 59 çıktıda sıfır fark bildirdi. Seçici ve kayıt geçti.

## Son tam takım

20.12.2026, 5c8bd270, `make -j10 --output-sync=target test_tumu_olcum`,
rc=0. Saat 09.19.10'da sıraya girdi, 10.13.03'te kilidi aldı (3.233 sn).
Ölçülen süre 2.520,53 sn (42 dk 01 sn), paralellik verimi %70,2.
268 kapı (133 x86 QEMU, 25 ARM QEMU, 67 derleyici, 43 diğer), sıfır hata,
sıfır yeni geçici dizin. 18 ATLANDI satırı ara koşumdaki dağılımla aynı.
İki kayıt kümesinin tek farkı, `build/kernel.elf` yapımının çağırdığı
`calistir_uart_merhaba_bare_metal` hedefi. Ayrıca tek başına koşuldu, rc=0.

`yuk_raporu.py --taban` ile ara koşuma göre süre farkları aşağıda.

| Kapı | Ara (sn) | Son (sn) | Fark (sn) |
|---|---:|---:|---:|
| calistir_arm_smp | 18,08 | 1.198,43 | +1.180,34 |
| calistir_bm_x86_acilis_suresi | 40,11 | 1.196,50 | +1.156,39 |
| calistir_arm_smp_paralel | 28,72 | 645,43 | +616,71 |
| calistir_bm_x86_boru | 334,97 | 406,29 | +71,32 |
| calistir_codegen_bootstrap_bolum_lexer | 115,93 | 156,32 | +40,40 |

Açılış kapısı en çok 15 başka QEMU gördü. Yeniden ölçüm öncesinde 1.116 sn
bekledi. Sessiz ölçüm geçti. ARM canlılık denetimlerinde de çekişme kaydedildi.
Süreler örtüşüyor. Yedi bütçe uyarısı ve on geçmiş medyan uyarısı var.
Bütçeler ve bellek tavanları değişmedi. Yeni HDA kapısı 25,54 sn sürdü.
Son birleşmenin ardından lint, yüzey ve 55 dosyalık tarif taraması geçti.

Takım sıraya alındıktan sonra main'e derleyici değişikliği ve Dalga 69 girdi.
Ölçülen ağaç 43c2d0c7 birleşmesini içeriyor. 5c54a821 ile PR ortak atası
43c2d0c7, 146 yol kapsam içinde. Dalga 69'un ortak dosyalarındaki tek
seferlik çakışma görev gereği entegrasyonda çözülecek. Bu dalda üçüncü
tam takım çalıştırılmadı.
