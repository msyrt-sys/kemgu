# Dalga 248 · Masaüstü açılışı ve bellek
Boştaki yığın ARM64'te 285.248, x86_64'te 449.088 bayt küçüldü. Altı açık uygulamada aynı fark korundu.
İlk kareye kadar kullanıcı komutları ARM64'te %6,75, x86_64'te %6,20 azaldı.
Her iki konukta 1.000 aç-kapanın her birinde dolu bellek ve tepe sabit kaldı.
x86_64 üretim ELF'i 4.040 bayt küçüldü. İki mimaride 12'şer altın ekran değişmedi.

## Ne ölçüldü

Taban `0567c4507`. Aynı çekirdek ve disk içeriğiyle önce tabanın, sonra
`302772891` sürümünün masaüstü kaynağını kullandım. Tek vCPU, QEMU TCG,
1280 × 800, %100 ölçek. Tablolarda ok öncesi taban, sonrası yeni sürüm.
Üç eşli tekrarda aynı mantıksal CPU'ya sabitlenmiş en kısa süre ve ortanca
kullanıcı ELF komut sayısı verildi. Azalma sütunu komut sayısına dayanıyor.
%3 altındaki farkları kazanç saymadım. Zamanlar yüklü konakta, sayaç
etkisiyle birlikte ölçüldü. Fiziksel aygıt gecikmesi için kullanılmamalı.

- İlk süre çekirdek ELF girişinden ilk masaüstü ve çubuk sunumuna kadar
  geçer. Firmware ve UEFI yükleme süreleri hariç. Kabuk hazırlığı,
  otomatik oturum açma ve programı başlatma dahil. Zaman kaynağı konakta
  `CLOCK_MONOTONIC`. İşaretler, saat okumasını izleyen ilk kullanıcı
  bloğunda kaydedilir. Komut sayacı konukta çekirdeği ve beklemeyi dışlar.
- İlk kare satırı `kullanici_main` ile başlar. Uygulamalar sırayla birer
  ek pencere açar. Başlangıç terminali ve öncekiler açık kalır. Ölçüm,
  olay döngüsündeki açma isteğinden bir sonraki beklemeye kadar sürer.
  Dosyalar `/ev/is` dizinini, düzenleyici 512 satırlık metni, görüntüleyici
  PNG'yi açar. Odak, yuva sayısı, uygulama içeriği ve sunum doğrulanır.
- Dalga 218'in geçici ELF'inde saat ve panel yükü sabit, animasyon ve
  dönemsel işler kapalı. Dalga 207 sayaçları açılışlar bitince devreden
  çıkar. Üretim ELF'lerinde bu eklemeler yok.
- Dolu bayt, masaüstü sürecinin `kem_bump - kul_heap_alt()` değerinden
  serbest listedeki blokların tamamının çıkarılmasıyla hesaplandı.
  Tepe, çıkarma öncesi değerdir. Hizalama, başlıklar, bölge yedeği ve
  ölçümün 24 ve 32 baytlık iki tamponu dahildir. Çekirdek belleği, RSS
  ve fiziksel ekran belleği bu sayılara girmez. Son ek bayt, yeni sürümde
  bir önceki satıra göre artıştır. Paylaşılan bölge ve yedekler nedeniyle
  açılış sırasına bağlıdır.

## ARM64

Çekirdek girişinden ilk kareye en kısa süre 158,27 → 157,02 ms.

| Olay | ms | Komut | Azalma | Dolu bayt | Son ek bayt |
|---|---:|---:|---:|---:|---:|
| İlk kare | 72,31 → 71,85 | 10838591 → 10107116 | %6,75 | 1211456 → 926208 | — |
| Terminal | 22,67 → 22,83 | 5897761 → 5899327 | — | 1342672 → 1057424 | 131216 |
| Dosyalar | 19,53 → 18,82 | 8808371 → 8024839 | %8,90 | 1605152 → 1254320 | 196896 |
| Belge | 23,28 → 23,21 | 9290821 → 9010053 | %3,02 | 1670784 → 1385536 | 131216 |
| Resim | 15,19 → 15,33 | 7452685 → 7424889 | — | 1867632 → 1582384 | 196848 |
| Ayarlar | 11,78 → 12,20 | 8625712 → 8431680 | — | 1998848 → 1713600 | 131216 |
| İzleyici | 14,01 → 12,67 | 10052211 → 8233024 | %18,10 | 2064480 → 1779232 | 65632 |

## x86_64

Çekirdek girişinden ilk kareye en kısa süre 1168,00 → 1181,13 ms.

| Olay | ms | Komut | Azalma | Dolu bayt | Son ek bayt |
|---|---:|---:|---:|---:|---:|
| İlk kare | 92,63 → 92,36 | 11869784 → 11134183 | %6,20 | 1539136 → 1090048 | — |
| Terminal | 26,95 → 29,67 | 6432647 → 6428740 | — | 1670352 → 1221264 | 131216 |
| Dosyalar | 43,83 → 34,91 | 10266455 → 8803079 | %14,25 | 1932832 → 1418160 | 196896 |
| Belge | 31,29 → 31,99 | 10394197 → 9835950 | %5,37 | 1998464 → 1549376 | 131216 |
| Resim | 26,81 → 26,95 | 8247482 → 8191269 | — | 2195312 → 1746224 | 196848 |
| Ayarlar | 25,36 → 24,63 | 9630831 → 9223984 | %4,22 | 2326528 → 1877440 | 131216 |
| İzleyici | 28,20 → 25,30 | 11184603 → 9000206 | %19,53 | 2392160 → 1943072 | 65632 |

Her iki mimaride de çekirdekten ilk kareye sürenin değişimi %3'ün altında
kaldı. Toplam açılışın hızlandığı sonucuna varılamaz. x86_64 terminalin
en kısa süresi arttı. Komut sayısı hemen hemen aynı kaldı.

## Kaynak değişiklikleri ve kalanlar

1. Esnek terminal geçmişi ilk tuş veya komut için ayrılıyor. Boş masaüstünde
   iki mimaride de 121.408 bayt daha az yer ayrıldı. Sabit terminalin halkası
   ve doğrudan komutla başlayan oturumların hazırlığı korundu.
2. Tüm uygulamalar aynı sunum şeridini kullanıyor. 64 yerine 32 satır,
   8 satırlık izlere, 24 satırlık görev çubuğuna ve 26+6 satırlık menüye
   yetti. 4 bayt/piksel ve 1280/2560 azami genişlikte 163.840/327.680
   bayt daha az yer ayrıldı. Altı uygulamadaki brüt tepe 2.130.112 →
   1.844.864 ve 2.457.792 → 2.008.704 bayt oldu.
3. [C248-001](codex248_yamalar/C248-001.md) kapsamında çocuk çıkınca kapalı
   yuvanın oturum ve düzenleme bölgeleri bırakılıyor. Altı pencereyi ters
   sırayla Alt+F4 ile kapatınca ARM64'te 1.188.544, x86_64'te 1.352.384
   bayt dolu kaldı. Sonra ikinci yuvada altı uygulama sırayla açılıp
   kapandı. Sıfırıncı örnek dahil 1.001 noktada hem dolu bayt hem tepe
   aynıydı. Yuva ve ızgaraların yeniden kullanım için tuttuğu 262.336
   bayt ilk açılışta yoktur. Derleyici kusuru gözlenmedi.
4. İkinci turda en yüksek komut sayıları ilk kare, izleyici ve belgedeydi.
   PSF eşlemesini tek ters geçişte kurdum. Aynı kod için ilk glif kazanıyor.
   İzleyici grafiğinde henüz örneği olmayan sol aralığı tek renkle çizdim.
   Belge ve diğer konsol hücrelerinde tam, hizalı sekiz piksel için dört
   yazım kullandım. Kırpma ve farklı ölçekte genel yol korundu.
5. Izgarayı doğrudan son ölçüde ayırma deneyi altı açık uygulamanın toplamını
   düşürmedi. Üçüncü turda ilk kare, belge ve ayarlar için simge satırlarını
   birleştirme, hücre satır adresini paylaşma ve benzer tuş dallarını
   toplama denendi. En iyi fark %0,4'ün altında kaldı, PC ELF değişmedi.
   Bu denemeler çıkarıldı. İlk karedeki genel çizim ve metin düzeni hâlâ
   maliyetli. Geçmiş için ayrılan belleğin maliyeti ilk tuşa taşındı.

Üretim ELF boyutu ARM64'te 1.352.408 → 1.352.496 (+88), x86_64'te
1.551.784 → 1.547.744 (−4.040) bayt. x86_64 sınırı 1.572.864,
kalan pay 25.120 bayt.

## Tekrar ve denetimler

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_masa248
make -j1 -f Makefile -f tests/drivers/Makefile.drivers masa248_pc
mkdir -p build/d248
git show 0567c4507:test/kullanici/masaustu.kem >build/d248/taban.kem
export KEMGU_ELF_ONBELLEK=1
for tur in 1 2 3; do
    for kaynak in build/d248/taban.kem test/kullanici/masaustu.kem; do
        /home/msyrt/sinirli.sh taskset -c 15 python3 -B tests/masa248/olc248.py --kaynak "$kaynak"
        /home/msyrt/sinirli.sh taskset -c 15 python3 -B tests/masa248/olc248.py --kaynak "$kaynak" --x86
    done
done
```

İki kapı da yedi olayda komut, dolu bayt ve tepeyi ayrı sınar.
Üç zaman ve sıra bozması, 21 eşik aşımı ve üç kapanış dizisi bozması
beklenen nedenle reddedildi. Kısa ARM64 kapısının süre sınırı 60 sn.
PC kapısı seri QMP zincirindedir. Dalga 231'de iki mimaride 12'şer
RGB özeti ve tam çizim, ARM64'te 10.000 olay doğrulandı. Tek bit
değişikliği son pikselde yakalandı. Altın dosyalar değiştirilmedi.
Komutlar ve kapanış sonuçları [ilerleme notunda](../../otomasyon/chatgpt/codex248_ilerleme.md).
