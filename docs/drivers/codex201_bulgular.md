# Dalga 201 · Kapanış alan dizi döngüleri

8 KiB'de 14 işlevden 13'ü Lig 198 eşiğini geçti. `indirgeme` 1380 ns'den
124 ns'ye, `harita` 4592 ns'den 174 ns'ye indi. İkincisi ligin değişken
tekrar sayısıyla C hızının %54,3'ünde kaldı. Eşit tekrarlı beş deneyde
%95,5–107,2 ölçüldü. Küçük dizilerde sabit gider hâlâ önemli.

## 1. Döngüler ve çağrı maliyeti

ARM64 Linux, CPU 19, Clang 18 -O3. [Ölçücü](../../tests/kapanis201/olc.py)
Lig 198'in gerçek kaynaklarını, C karşılıklarını ve sonuç denetimini
kullanır. Her sütunda üç koşumun ortancası var. Her koşumda iş
parçacığı CPU süresinin beş turdaki ortancası alınır. Birim ns/çağrı.
`C %` son koşumdaki C süresinin yeni süreye oranının yüzdesidir.
Yuvarlama oran hesabından sonra yapıldı.

| İşlev | Taban | alwaysinline | Yalnız iç kopya | Yeni | C | C % | Yeni hızlı döngüden -O3 IR parçası |
|---|---:|---:|---:|---:|---:|---:|---|
| ilk_uygun | 1378 | 1088 | 1068 | 551 | 548 | 99,4 | `icmp eq i32 %o.i, 99` |
| son_uygun | 1365 | 1096 | 1088 | 642 | 771 | 120,2 | `icmp eq i32 %o.i.fr, 99`, `select i1` |
| indirgeme_tam | 1363 | 1077 | 1098 | 120 | 116 | 96,6 | `add <4 x i32> %wide.load, %vec.phi` |
| indirgeme | 1380 | 1089 | 1093 | 124 | 116 | 93,1 | `add <4 x i32> %wide.load, %vec.phi` |
| katla_sag | 1631 | 1085 | 1095 | 135 | 116 | 85,7 | `add <4 x i32> %reverse, %vec.phi` |
| say | 1170 | 1093 | 1099 | 128 | 122 | 95,7 | `icmp sgt <4 x i32> %4, <i32 5, i32 5, i32 5, i32 5>` |
| say_tam | 1365 | 1098 | 1100 | 128 | 123 | 95,7 | `icmp sgt <4 x i32> %4, <i32 5, i32 5, i32 5, i32 5>` |
| bir_mu | 1634 | 1103 | 1106 | 552 | 553 | 100,1 | `icmp slt i32 %o.i.i, 0` |
| bir_mu_tam | 1181 | 1085 | 1107 | 551 | 763 | 138,5 | `icmp slt i32 %o.i.i, 0` |
| tum_mu | 1354 | 1072 | 1098 | 561 | 771 | 137,3 | `icmp sgt i32 %o.i.i, 0` |
| tum_mu_tam | 1620 | 1088 | 1108 | 559 | 757 | 135,6 | `icmp sgt i32 %o.i.i, 0` |
| harita_yerinde_tam | 1280 | 1280 | 1264 | 272 | 256 | 94,1 | `add <4 x i32> %wide.load, <i32 1, i32 1, i32 1, i32 1>` |
| harita | 4592 | 3532 | 4854 | 174 | 95 | 54,3 | `store <4 x i32> %13, ptr %gep` |
| filtre | 2165 | 2119 | 2112 | 840 | 1056 | 125,8 | `icmp sgt i32 %o.i.i, 5` ve büyüme dalı |

Tabandaki ilk 11 satırda sarmalayıcı, kapanışı alan işlevi çağırıyor.
İçeride her turda üç çağrı biçiminden biri seçiliyor. Örneğin
`indirgeme_tam` içinde `tail call i32 %a2.fca.0.extract` kalıyor.
Son üçünde LLVM çağrıyı zaten açıyor. On dört döngüde de göze genişliği,
boy ve veri adresi okumaları, yavaş kol ve geçici sonuç yuvası var.
`llvm.stackrestore` belleği değiştirebilir. Tek başına çağrıyı açınca da
okumalar döngüde kalıyor. Bölge açma ve kapama sarmalayıcı başına birer
kez, ölçüme dahil. Bu çağrılar ve bölge kanıtları değişmedi.

`harita_yerinde_tam` hem okuyan hem yazan indeks sınırına takılıyor.
`harita` önceden yer ayırsa da `dizi_ekle` her adımda büyüyebilir.
`filtre` sıfır kapasiteyle başladığı için bütün turlara yetecek yer
sorusu tek başına yararsız. Sonuç kapasitesi `dizi_kapasite` ile
gözlenebildiğinden onu giriş boyuna yuvarlamadım.

## 2. Seçim ve boy

İlk iki deneyde yalnız geçici IR değiştirildi. `size` ilk sütunu
131034 bayttan iki deneyde de 133594'e, son uygulamada 133618'e çıktı.
İç kopya, kanıtı gelen çağrıya ayırır. Asıl simge bilinmeyen kapanışa
açık kalır. Genel `alwaysinline` eklenmedi.

Lig gövdeleri 13–36 AST düğümü. Tavan 40, kapanış için 24 düğüm.
Bir çağrı yeri ve gövde içinde tek kapanış çağrısı gerekiyor.
En basit çağrıda -O3 nesnesi 2304 → 2896 bayt. İki çağrıda 2624,
özyinelemede 2120, büyük gövdede ve büyük ifadede 2304'er bayt,
tabanla birebir aynı. İkinci kısa adın başka modüle ait olması da
kopyayı engelleyebilir. Bu eşikler evrensel optimum iddiası taşımaz.

## 3. Kanıt ve yavaş yol

- Yalnız konak üçlüsü, tek döngü ve son parametreye doğrudan verilen
  yakalamasız tamsayı kapanışı. İfade tamsayı veya mantıksal sabit,
  kendi parametresi ya da bunların ikili işlemi olabilir. Çağrı, blok,
  atama, gölgeleme ve kapanışı başka bir ada taşıma kanıt dışında.
  İşlev parametresinin tek kullanımı döngü içinde çağrı başı olmalı.
- Kopyada aynı argüman sırası ve bölgeyle doğrudan çağrı var. Yuva
  gerektirmeyen turda mevcut yığın kuralı geri almayı zaten atlıyor.
  D-1601 ve D-1605 başlık ve indeks kapıları ile D-1604 yer kapısı
  yeniden kullanılıyor. Başarısız kapıda denetimli döngü çalışıyor.
- Koşullu tek eklemede, başka dizi erişimi olmayan gövdede iki başlık
  farklıysa çıktı büyüse de giriş taşınmıyor. Boy yazmaçta tutuluyor.
  Çıktı dolduğunda boy önce başlığa yazılıyor, aynı öğe olağan büyüme
  yoluna veriliyor. Sonraki yazma güncel veri adresine gidiyor.
  Ortak başlıkta bu yol kapalı. Erken dönüş toplu eklemeye giremiyor.
- Yedi satırda SIMD yükü doğrulandı. Erken çıkışlar, son eşleşmenin
  seçimi ve koşullu ekleme skaler kaldı. Sağdan katlama deneyi
  toplama kullanır. Sıra kanıtı ayrıca değişme özelliği olmayan
  `a * 31 + x` ile sınanıyor.

## 4. Eşlik ve kapsam

[Deney](../../tests/kapanis201/deney.kem.in) ile
[C kâhini](../../tests/kapanis201/eslik.c) 201 tohumlu 100000 girdide
iki yönü, 32 bit sarmayı, sıfır ve dolu çıktıyı, kapasiteyi, aynı
başlığı, büyümeyi, adres değişimini, çağrı sayısı ve izini sınar.
Dar gözeler ayrıca 1 ve 2 baytla denendi. İlk boy sabit kalırken
kapanış sıradaki değeri değiştirir. Kısaltma ve adres değişimi C
ABI'si üzerinden uygulanır. Üç panikte SIGABRT ve tam iki çıktı
akışı denetlendi. Yazdıran kapanış `820` izinde durdu. Kısaltmada
`dizi sınır ihlali (i=1, boyut=1)` geldi.

[Tarama](../../tests/kapanis201/kapsam.py) aynı kaynakları taban
ve yeni derleyiciye verir. Konakta 5710 dosyanın 3426'sı kabul,
2284'ü ret. Tek IR farkı yeni `cg_kapanis201_dongu.kem` içinde
çağrılan simgenin eki, iç kopya ve gereken iç dizi yardımcıları.
ARM64 ve x86_64 çıplak çıktıları birebir. Yeni örnek iki ikilide
de 42 döndü. Ölçüm başka programlar için biçimsel kanıt değildir.

## 5. Ölçüm sınırları ve bulgular

**C201-001.** Lig 198 tekrar sayısını ilk çağrının süresinden her
kol için ayrı seçiyor. `harita` her çağrıda yeni çıktı ayırıyor.
Aynı 8 KiB, aynı iki gövde ve aynı sonuç denetimiyle
[eşit tekrar deneyi](../../tests/kapanis201/harita201.py) yapıldı.
On bir koşumun ortancaları aşağıdadır. Lig ölçücüsü değiştirilmedi.

| Çağrı/kol | C ns | KEMGU ns | C % |
|---:|---:|---:|---:|
| 4 | 148,00 | 152,00 | 97,4 |
| 16 | 103,00 | 107,00 | 96,3 |
| 64 | 94,75 | 97,00 | 97,7 |
| 256 | 111,94 | 117,25 | 95,5 |
| 1024 | 168,05 | 156,72 | 107,2 |

1 MiB'de tüm eşikler geçti. En düşük oran filtrede %67.
64 baytta üç katlama ve iki sayım %37–40 arasında. Sabit bölge
gideri dahil. Bu beşinde küçük girdi hedefi açık.

**C201-002.** `tests/lig198/konak.py` dört yabancı yürütme satırı
bekliyor. Tabanda `cg_asm_bayrak.kem` ile beş var. Araç değişmedi.
Geçici karşılaştırmada iki derleyicide de aynı beş satır korundu.
4055 konak ölçümü ve 16 çekirdek birimi doğrulandı. Beş x86 asm
programının yürütmesi QEMU gerektiriyor, bu koşumda doğrulanmadı.

## 6. Özderleme

Eski tohumla kurulumdan sonra iki neslin 342910 IR satırı aynı.
Bootstrap kapısındaki 754 tanı karşılaştırması da geçti. Tüm 5710
dosyada `--checkdump` birebir aynı. Çıplak ARM64'te 3426,
x86_64'te 3412 kaynak kabul edildi. İki hedefte de kabul, ret,
standart çıktı ve hata akışında fark yok.

[Boy ve süre deneyi](../../tests/kapanis201/boy201.py) her iki ikiliyi
kendi kaynağıyla birer kez ısıtıyor. CPU 19'da başlangıç sırası dönüşümlü
20 çiftin ortanca CPU süresi `--llvm --tahliye` için 396,612 → 397,664 ms
(+%0,265). Clang bağlama süresi bu sayıya dahil değil. İkili 3203976 →
3204376 bayt (+400 bayt, %0,0125). İki artış da %1 sınırının altında.

## 7. Tekrar üretme

Aşağıdaki komutlar depo kökünden, taban ikilisi ve kaynağı saklandıktan
sonra çalışır. Son dizin dört tam -O3 IR çıktısını alır. Ölçüm girdileri
ve denetimler için [kısa kapı](../../tests/kapanis201/denetle201.py)
kullanılır. ASan gölge belleği için adres alanı sınırı yerine RSS sınırı
kullanılır.

```bash
make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_kapanis201
python3 -B tests/kapanis201/olc.py build/d201/eski build/kemgu build/d201
python3 -B tests/kapanis201/harita201.py
python3 -B tests/kapanis201/eslik.py build/kemgu --asan
python3 -B tests/kapanis201/boz201.py
python3 -B tests/kapanis201/kapsam.py build/d201/eski build/kemgu
python3 -B tests/kapanis201/boy201.py build/d201/eski build/d201/eski.kem
```
