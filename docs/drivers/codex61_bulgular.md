# Dalga 61 bulguları

## Görev ve taban

Görev dosyasında 12 ana madde ve üç ek var. Kullanıcının istediği
17 bölüm için son iki teslim maddesinin denetimlerini ayırdım.
T2 zaten style gövdelerini topluyor ve yer imleri için iki tarayıcının
ortak bir dosya yolu var. Bu iki yolu temel aldım.

## Karma içerik uyarısı

İlk C QEMU denemesinde GET ve POST doğru ulaştı. Uyarı açıldıktan sonra
Esc ile iptal denetimi 15 saniyede zaman aşımına uğradı. Masaüstünün
genel Esc dalı, girdi ve panel kapalıyken uygulama tuşuna gelmeden
çıkıyordu. Bekleyen HTTP onayını bu koşula ekledim. Kâhin iptalden
sonra sunucuda hiç istek olmamasını ve ayrı bir onaydan sonra tam bir
istek gelmesini denetliyor.

## Ölçekleme denetimi

3 → 5 genişliğinde x*3/5 ve x*3/6 tam bölmeleri aynı diziyi verir.
İlk mutasyon sessiz kaldı. 3 → 6 genişliğinde x=2 için doğru indis 1,
payda bir artınca 0. Bu ikinci örnek aynı bozmayı çıkış 5 ile yakaladı.

## Yük taraması

Spark, 1ebe0e07, CPU 0 ve 1, iki TCG yük konuğu, 11.32–11.49 TSİ.
`python3 -B tests/qemu/dalga61_yuk.py`. Her satırda make 0, ölçülen
doluluk %100 ve tüm başarı satırları tam.

| Kapı | Saniye |
|---|---:|
| dalga61-stil | 1,13 |
| dalga61-dis | 2,51 |
| dalga61-bulanik | 10,69 |
| dalga61-form | 0,94 |
| dalga61-gonder | 1,85 |
| dalga61-alan | 3,79 |
| dalga61-resim | 2,52 |
| dalga61-resim-bulanik | 1,1 |
| dalga61-cerez | 1,53 |
| dalga61-gezin | 4,03 |
| dalga61-butce | 2,62 |
| dalga61-envanter | 2,02 |
| dalga61-qemu | 412,5 |
| dalga60-kutu | 2,32 |
| dalga60-yerlesim | 27,03 |
| dalga60-ag | 2,95 |
| dalga60-envanter | 1,69 |
| dalga60-ekran | 39,14 |
| dalga60-getir | 178,89 |
| dalga60-masa | 151,5 |
| dalga43-tarayici | 146,78 |
| dalga59-html | 3,99 |
| dalga59-css | 11,1 |
| dalga59-ek | 3,86 |

## Eklerden sonra yük taraması

Spark, 220c229a, CPU 0 ve 1, iki TCG yük konuğu, 12.32–12.53 TSİ.
`python3 -B tests/qemu/dalga61_yuk.py`. 26 farklı kapı, her birinde
make 0 ve doluluk %100. İki yük konuğu da çalışır durumda kaldı.
Başarı sayıları eksiksiz. İki derleyicideki altı ana ve dört ek
QEMU senaryosu ayrı hedeflerde ölçüldü.

| Kapı | Saniye |
|---|---:|
| dalga61-stil | 1,13 |
| dalga61-dis | 2,52 |
| dalga61-bulanik | 10,62 |
| dalga61-form | 0,93 |
| dalga61-gonder | 1,86 |
| dalga61-alan | 3,83 |
| dalga61-resim | 2,52 |
| dalga61-resim-bulanik | 1,1 |
| dalga61-cerez | 1,53 |
| dalga61-gezin | 4,07 |
| dalga61-butce | 2,6 |
| dalga61-genis | 3,84 |
| dalga61-envanter | 2,12 |
| dalga61-qemu | 449,57 |
| dalga61-ek | 217,49 |
| dalga60-kutu | 2,34 |
| dalga60-yerlesim | 27,19 |
| dalga60-ag | 2,94 |
| dalga60-envanter | 1,79 |
| dalga60-ekran | 39,76 |
| dalga60-getir | 177,65 |
| dalga60-masa | 151,65 |
| dalga43-tarayici | 146,75 |
| dalga59-html | 3,99 |
| dalga59-css | 11,15 |
| dalga59-ek | 3,85 |

## Tam takım uyarıları

Beş yerel takımda ARM ağ, x86 boru ve çekirdek önbelleği süreleri
bütçeyi aştı. APIC ve çok süreçli çocuk kapılarında toplam süre
uyarısı da görüldü. İlk ara takımda x86 v1 tam kapısında ayrıca
toplam süre uyarısı vardı. Tavanlar değiştirilmedi.

| Kapı | Bütçe (sn) | Teslim 1 (sn) | Teslim 2 (sn) |
|---|---:|---:|---:|
| calistir_kem_os_arm_ag | 60 | 424,687 | 421,143 |
| calistir_bm_x86_boru | 179 | 353,010 | 354,452 |
| calistir_cekirdek_onbellek | 138 | 162,262 | 160,981 |
| calistir_bm_x86_apic (toplam) | 412 | 561,331 | 548,720 |
| calistir_bm_x86_cok_surec_cocuk (toplam) | 408 | 589,246 | 585,407 |

Her teslim günlüğündeki 18 büyük harfli ATLANDI satırının 12 tanesi
artımlı derleme sonuçları, beşi RAM ≤ 1 GiB konuklarda üst bellek
denetimleri, biri Lean açıklamasıdır. Ayrıca eşdeğerlik ve parite
özetlerinde mimari ve kapsam atlamaları ile C denetiminden geçmeyen
VirtIO örnekleri raporlandı. İki teslimde de T3 atlaması yok.
