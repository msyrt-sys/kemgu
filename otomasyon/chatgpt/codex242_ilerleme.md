# Dalga 242 ilerleme

30 Aralık 2026, 16.05 TSİ. Taban f88e6c9c5, görev b5c83d170.
Tek QEMU, make en çok -j2. Seçiciyi önce çalıştırmadan sorguladım.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. 16.10 · ARM64 eski 210 ölçümü 210099 komut. KEMGU ve Linux için
   iki mimaride üçer TCG açılışı, dört pencere ve yarım boru turu.
   Üç bozuk ELF reddedildi. Çocuk çıkışını pencere dışına aldım.
   Seçici yeni dosyaları eşleyemedi ve test_tumu seçti. Koşulmadı.
2. 16.10 · Pencere başına ilk on simge codex242_ilk.tsv içinde.
   Büyük ELF Linux oranı ARM64 2,48 ve x86 2,70. En büyük iki
   kalem ael_parca ve memcpy. Seçim yine test_tumu, koşulmadı.
3. 16.11 · calistir_kem_os_arm ve iki yükleyici penceresi yeşil.
   Büyük ELF pencere toplamları ARM64 3410368 → 1882120, PC
   3362455 → 656774. X izni tek başına, ters mimari ve kısa başlık
   reddedildi. Seçim test_tumu, koşulmadı.
4. 16.14 · İlk 250 dizinin ham UART çıktısı cmp ile eşit, 4206 bayt.
   kb_* + bm_esit + kem_nul_ara toplamı 13858513 → 8120571.
   PC süreç penceresi 401016, boru ve boş çağrı sınandı. Seçici
   test_tumu istedi, koşulmadı.
5. 16.15 · 40 FAT betiği × 250 rastgele dizi. f88e6c9c5 ve yeni
   çekirdek, Python beklentileri ve ham UART cmp eşit, 177858 bayt.
   Açılış dahil 23,23 ve 19,12 sn. Seçim test_tumu, koşulmadı.
6. 16.17 · calistir_surec242 yeşil, hazır ARM görüntüsüyle 26,65 sn.
   Sayaç boş, yalnız kullanıcı ve tavan sınırı için 24 kırmızı.
   Gerçek ARM konuğunda geçersiz örnekleri geçerli çocukla değiştirme
   2/3/4, büyük ELF son bayt bozması 6 verdi. Taban görüntüleri
   ARM büyük 3410368 ve PC süreç 457720 ile kırmızı. Yalnız konuk
   betiğinde D0000 → F0000 ilk satırda yakalandı. Seçim test_tumu.

Ek havuz, ikinci tur · 16.19. İlk turdan sonra Linux'a göre en yüksek
üç oran ARM büyük, ARM boş süreç ve x86 boş çağrı. Toplu çerçeve
ayırma ve sahip tablosuna üst sınırla 1882120 → 1762868 ve
1670986 → 1503338. x86 üst çağrı aralığını vekile doğrudan
göndermek 114700 → 107020. ARM 42 işaret ve iki mimari yeşil.
Harita çakışması ayrıştırıldı. x86 süreç dosyasının ana kuralı
yok, seçici test_tumu döndürüyor.

Ek havuz, üçüncü tur · 16.21. Süreç kaydındaki tam satırlar DC ZVA,
uçlar sözcüklerle. Tek dolu yuvada çocuksuz tur. x86 üst aralık
süre sayacının içinde vekile gider. ARM 64 KiB tek okumada
1762868 → 1719048 (%2,49, diğer değişikliklerle birlikte), geri alındı.
Son durumda ARM OS ve üçer TCG açılışı geçti. PC ad, uzantı ve
bulunmayan komut da sınandı. Seçim test_tumu, koşulmadı.

## Kapanış ölçümü ve düzeltme

16.27 · IPC207 için C242-001 önerisiyle deneme yapınca üçüncü
turun x86_64 PID maliyeti 1395902 çıktı. Taban aynı ölçümde
1291031, sınır 1320000. `llvm-objdump` dört ek yazmaç saklandığını
gösterdi. Vekil seçimini ikinci turdaki yerine aldım. PID 1291060,
512 boş çağrı 107020 komut. Zaman ve bekleme kaydı korunuyor.

16.29 · Son x86_64 çekirdeğinde üç TCG açılışını ve UART
karşılaştırmasını tekrarladım. 10000 dizide 177858 bayt aynı.
500 dizide seçili kabuk simgeleri 27935739 → 16301346.
Yirmi ölçüm satırını üçer günlükten yeniden hesapladım. Tam
dökümde 170 mimari ve simge çifti var. Kullanıcı, toplam ve ilk
on simge eşleşti. Ek bozmalarda boş çocuk 5, yanlış çağrı
beklentisi 7, bozuk yankı 22 ile durdu.

## Kapılar

Komutlar `/home/msyrt/sinirli.sh make -j1 HEDEF` ile çalıştı.
Sürücü hedeflerinde `-f Makefile -f tests/drivers/Makefile.drivers`
eklendi. Süreç kapıları ve ARM tahliyesinde daha önce sınanmış
görüntü için `D84_ARM_HAZIR=1` kullanıldı. Süreler tam saniyeye
yuvarlanmış duvar süresidir.

| Hedef | Sonuç | Kanıt |
|---|---|---|
| calistir_kem_os_arm | geçti | -j2 ile 42 işaret, Faz-A TAM |
| calistir_surec242 | geçti | 24 sn, 2 mimari, 24 sayaç bozması, 10000 dizi |
| calistir_surec210 | geçti | 17 sn, iki mimaride 2000 tur, ayrı kök ve RW, ortak RX |
| calistir_ipc207 | **kaldı** | T002, u.kem satır 2478, make dönüşü 2 |
| calistir_cekirdek207 | hedef yok | kök ve sürücü tariflerinde bulunamadı |
| calistir_arm_kabuk_tahliye | geçti | 80 sn, 120 × 10, ikinci yarıda artış 0 bayt, 19 tahliye |
| calistir_sabotaj158 | geçti | 1101 kayıt, 374 çözülemeyen, 0 hata |
| calistir_kapi_kayit | geçti | 1215 canlı satır, 1048 kapı |
| calistir_kapi178 | geçti | 10 test ve 4 bozma |
| calistir_kapi_kapsam | geçti | 631 kalıp, 631 giriş |
| calistir_uretilenler | geçti | 65 güncel dosya |
| calistir_belge_baglari | geçti | 160 belge |
| calistir_tarif_tasinabilir | geçti | 211 dosya |
| lint | geçti | harita yenilendikten sonra 8 sn |
| calistir_chatgpt_kopru | geçti | 57 sn, kart ve 323 test |
| calistir_bm_x86_kabuk_tahliye | geçti | 153 sn, 150 tekrar, 44766 boş çerçeve, süreç ve kabuk artışı 0 bayt |

[C242-001](../../docs/drivers/codex242_yamalar/C242-001.md) tabanda da
bulunan eksik yardımcı tanımı. Derleyici tanısı doğru. Yama önerisini
yalnız build altında bir üretici kopyasında denedim. Değişmeyen
kapi207.py ile 20 pencere, 2 ve 4 vCPU, 4 bozma geçti. Taban 39,62 sn,
son çekirdek 40,44 sn. Asıl kapının sonucu yukarıda ayrı tutuldu.

İlk üretilenler ve lint çağrıları güncel olmayan yüzey haritasını
yakaladı. `make -j1 uretilenler_yenile` yalnız
`belgeler/KAPI_YUZEY_HARITASI.md` içindeki kapı sayısını 469'dan
470'e çıkardı. Üretilenler, kayıt, belge ve lint yeniden geçti.
Belge envanteri yalnız kök ve belgeler altındaki Markdown dosyalarını
sayar. Yeni belge o kapsamda olmadığı için codex242_belgeler.tsv
yalnız başlık içeriyor.

Kaynaklar kaydedildikten sonra harita ve seçici denetlendi.
`python3 -B tools/kapi/kapi_secici.py --taban f88e6c9c5` komutu
x86_64 süreç kaynağında yalnız ek kurallar buluyor ve test_tumu
seçiyor. Paralel koşum eki gereği `make test_secili` bu sonuçla
çalıştırılmadı. Dalga 207 ve 210'un var olan eşlemeleri ortak
kaynakları aynı şemsiyeye bağlıyor. Yeni kapı da
`calistir_dalga35_arm_parite` altında. Tam, geniş ve dayanıklılık
takımları çalıştırılmadı. Dal ve görev dosyası korundu.
