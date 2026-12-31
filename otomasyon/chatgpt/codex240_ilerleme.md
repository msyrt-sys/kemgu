# Dalga 240 · Masaüstü kapıları

30 Aralık 2026, 16.05 (TSİ). Başlangıç `9fcc9054f`, ebeveyn `f88e6c9c5` (h0/k119-onar).
Kapsam denetiminde ilk commit'ten sonraki fark esas alındı. Görev dosyası değişmedi.

- 16.07 · 89 kırmızı. Açık ve kapalı ELF üzerinde yeni denetim geçti. Her ikisinde satır simgesini silme, bölge çağrısı ekleme ve 32 bit yazımı kaldırma kırmızı.
- 16.08 · 100 kırmızı. Dört ayrı çocuk (PID 3–6) aynı fiziksel kökle çalıştı. Boş bit sayısı 36099. Hazır blok ve süreç tablosu denetime eklendi.
- 16.09 · 139 kırmızı. ARM64 üçüncü görüntü özeti geçti. Bütçede terminal 256 piksel, 0 glif. Hücre ve menü yollarına sayaç eklendi.
- 16.13 · Kılavuz, 12 nice işçisiyle 36 komut ve iki imajda geçti. Masa240 yedi birim sınamasında yeşil.

Paralel koşum eki gereği geniş, tam ve dayanıklılık takımları çalıştırılmadı.
`test_secili` için ilk seçim `tests/qemu/dalga43_profil.py` nedeniyle tam takımdı.
Seçiciye çalıştırma izni vermeden önce `python3 -B tools/kapi/kapi_secici.py --taban f88e6c9c5` kullanıldı.

## Yerel kanıtlar

Tüm süreler saniye, `make -j1` (ilk iki x86 taban ölçümünde `-j2`). Tek QEMU.
ARM imajı önce `calistir_kem_os_arm` ile sınandı. Tekrarlarda Dalga 84'ün
`D84_ARM_HAZIR=1` yolu ve `KEMGU_ELF_ONBELLEK=1` kullanıldı. Her oturumun
FAT imajı ve QMP soketi ayrıydı. Derleyici kaynağına ve ürüne yama yok.

| Bölüm | Taban | Üç ardışık geçiş | Denetim |
|---|---|---|---|
| 1 · calistir_x86_akicilik89 | 66, rc 2 | 94 / 79 / 79 | Her turda dört örnek, yalnız 0x30 kesmesi, HLT 50/52, 51/52, 50/52 |
| 2 · calistir_x86_masa100 | 30, rc 2 | 70 / 68 / 66 | Her turda dört Ctrl+C, FAT ve izleyici dahil |
| 3 · calistir_masa139 | 97, rc 2 | 75 / 67 / 60 | Her turda 21 ARM özeti, 22 olay, 100 kayıt turu, 144 GOP karesi ve 68 tek piksel bozması |

139, 231, 178 ve dalga43-kilit için `make -f Makefile -f tests/drivers/Makefile.drivers`
kullanılır. İlk yalın 139 çağrısında tarif yoktu. Taban ölçümü iki makefile ile alındı.
Üçlü tekrarların dokuzunda da rc 0, atlama izi 0.

- 16.17 · Masa240 bozma deneyi. Bellekte yüklenen Python modüllerinde bölge ve yazma denetimlerini kaldırma, hazır bloğu saymama, bitmiş çocuğu kabul etme, ikinci turdaki sızıntıyı kabul etme, tarama satırını 17 yapma ve menüde artışı sıfırlama. Yedi değişikliğin her birinde ilgili birim sınaması kırmızı. İlk sızıntı deneyinde örnek veri tükendi. Dört tura tamamlayıp yedi deneyi yeniden koştum. Kaynaklar değişmeden 7/7 yeşil.
- 16.17 · Köprü 102 sn, dil kartı ve 323 test. Kayıt 1218 satır ve 1048 kapı. Kapsam 631/631, taşınabilirlik 211 dosya. Kapi178 yeşil.
- 16.18 · Belge envanteri yalnız kök ve belgeler/ altını kapsıyor. Dalga notları için eklediğim iki satırı çıkardım. Genel belge değişmediği için TSV yalnız başlıktan oluşuyor. 160 belge geçti. Genis189 birimleri (11), senaryo167 ve yerlesim164 geçti.
- 16.28 · Dört HP kapısı 12 nice +19 işçisiyle rc 0. Kılavuzun ilk bölümünden sonra 1,8 çekirdek süreç kotasında işçileri taskset ile CPU 0'a topladım. İlk tur sarmalayıcısının çalışan dosyasını güncellediğim için son komuttan sonra kabuk 127 verdi. Dört make dönüşü, son işaretleri ve işçilerin kapanması ayrı doğrulandı. Ek turda aynı sarmalayıcıyı değişiklik yapmadan kullandım.
- 16.39 · 89, 100 ve 139 üçer kez geçti. İlk ölçümde en uzun üç kapı 184, kılavuz, 127. Ek havuz sırası buna göre belirlendi.
- 16.46 · İkinci / üçüncü yük turları 184 için 84 / 84, kılavuz için 70 / 70, 127 için 61 / 56 sn. İki sarmalayıcı da rc 0. Her iki mimarinin 14 akış işareti, 36 kılavuz komutu ve iki ayrı 30 iş / 806 olay çıktısı her turda görüldü.
- 16.47 · `calistir_masa231` 30 sn, 12 ekran, 36 bozma ve 10000 ekran dizisi. `dalga43-kilit` 61 sn, 3131 konuk tiki. İkisi de geçti.
- 16.49 · Ek denetim olarak `masa231_pc` 25 sn, 12 ekran ve 36 bozma. `ORNEK89=20 make calistir_x86_akicilik89` 89 sn, p95 belge 43,9416 ms (<200 ms), 52/52 HLT. `masa102.py terminal` ARM64 EL0 geçmiş, pano, Ctrl+C ve üç betik geçti.

İlk yük turunda 184, 117 ve 127 önkoşulunda onar atlama metni var. Beşi 1 GiB veya altı RAM'de üst bellek sınaması, beşi 34. konuk sınamasının veri sayacı. Görev kapılarında atlama yok. Çalışma günlükleri yerel `build/d240/` altında.

## Kapanış

- 16.50 · İlk denetimde bayat görünen sabotaj envanterini `python3 -B tools/sabotaj/denetle.py --yaz`, iki haritayı `make -j1 uretilenler_yenile` ile yeniledim. Sabotaj158 yalnız cizim135.py için değişti. 1101 kayıt 1103 oldu. Çözülemeyen 374 kayıt sayısı değişmedi, hata yok. Geniş takım ölçümünün yaşı bu koşumda bilinmiyor.
- 16.52 · Kısa kapı ardışık üç kez 7/7 geçti. Dört Python dosyasının derleme denetimi uyarısız. Seçicide masa100.py için eklediğim ilk birebir desen eski desenle çakıştı. `+tests/qemu/masa100.*` ile hem 100 hem 240 seçildi. Kapi178 ve üretilenler tekrar geçti.
- 16.53 · Son seçim önizlemesinde 15 hedef var. Paralel koşum eki gereği `test_secili` çalıştırılmadı. Görev kapılarını tek tek çalıştırdım. Son denetimde seçici, yüzey, kayıt, sabotaj158, kapsam, masa240, belge bağları, taşınabilir tarifler ve lint geçti. 65 üretilen dosya güncel. Köprü dahil görevdeki tüm kapanış kapıları geçti.
- Yaklaşık 48 dakika. `git diff --check 9fcc9054f` temiz. `git diff --name-only 9fcc9054f` içindeki 14 yol kapsamda. `f88e6c9c5` ile karşılaştırınca eklenen tek başka yol ilk commit'teki görev dosyası. Üç üretilen dosya son ayrı commit için ayrıldı.
