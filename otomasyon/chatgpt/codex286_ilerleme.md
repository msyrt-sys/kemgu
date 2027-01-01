# Dalga 286 · Kitaplık hızı

31 Aralık 2026, ARM64 Linux, h0/k121 (f577e24ab), görev 273796ff1.
Başlangıç 03.43. Dal codex/dalga286. Komutları depo kökünde, üretilen
programları /home/msyrt/sinirli.sh altında çalıştırdım.

## 1 · 03.49

`python3 -B tests/kithiz286/olc.py --taban h0/k121 --tur 61`
ile [taban](../../docs/drivers/codex286_taban.tsv) ölçüldü. 20 × 3 girdide
T, K ve C her kipte Python ile aynı çıktıyı verdi. Aynı kaynağı iki
ayrı modül adıyla derleyince 60/60 komut ve ayırma sayısı eşit.
İlk denemede tek çağrı 0 ns ölçüldü. Küçük çağrıları grupladım.
CPU 19, bir dakikalık yük 27,49. `test_secili` ön seçimi h0/k121
için test_tumu verdi. Paralel koşum kuralı gereği başlatılmadı.

## 2 · 03.50

[Beş fark](../../docs/drivers/codex286_neden.md) için Clang -O3 LLVM
çıktısı ve ayırma sayıları incelendi. Seçim yine test_tumu, çalıştırılmadı.

## 3 · 03.53

İlk turda altı giriş değişti. Kısa JSON kaçışlarında 4330 → 7,
çok baytlı sayımda 4 → 2 ayırma. İlk sayım adayı büyükte
27760 → 42753 ns ve uzantı 320 → 464 ns çıktı. Bu iki adayı
tutmadım. Önek boşken ilk bayta geçişi hızlandırdım. Uzantıda
kesit yerine aynı bayt görünümünü kullandım. 60 ölçümde eşlik geçti.
İlk vektör bozması tip uyuşmazlığıyla derlenmedi, kanıt sayılmadı.
Türü belirli sekme sabitini 11 yapınca iki kırpma da yanlış çıktı.
Ayrıca satır sonu, örtüşme, gizli dosya ve konum bozması yakalandı.
Ayrılan yeri sıfırlamak doğru çıktıyla 415074 komuta döndü.
Seçim test_tumu olduğu için çalıştırılmadı.

## 4 · 03.54

`python3 -B tests/kithiz286/sinir.py` ile 445/445. Python JSON
çözümleyicisi tek vekili sakladığı için UTF-8 kodlanabilirliğini de
denetledim. 60 T ölçümü ilk tabandaki komut ve ayırma ile birebir
aynı. Küçük / orta / büyük boyda 5 / 6 / 6 komut düşüşü, 43 eşitlik,
0 artış var. Değişen altı işlevin hiçbir boyunda %3 süre gerilemesi yok.
Seçim test_tumu, çalıştırılmadı. Ara koşum build/d286/ara.log içinde.

## 5 · 03.55

[İlk tur](../../docs/drivers/codex286_tur1.tsv) zamanlayıcıdan ayrı
tek çağrıda /proc/self/status VmHWM ölçüyor. T / K azamileri KiB olarak
küçük 1536 / 1540, orta 1544 / 1548, büyük 1788 / 1792. Büyük JSON
1728 / 1640. Büyük pozisyonlar 1728 / 1736. İlk kapasite tek çağrıda
en fazla 64 KiB, dizi başlığı ayrıca. Küçük sayfa farklarından kazanç
çıkarılmadı. Seçim test_tumu, çalıştırılmadı.

## 6 · 03.55

`make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_kithiz286`
7,97 sn, 60 karşılaştırma, 445 sınır ve 7 kırmızı denetim. Yavaş
pozisyonlar 415074 > 173939. Ara koşum çıkış 0. Tutar266 14,53 sn,
başvuru260 16,95 sn, lig276 1,07 sn, bootstrap 377772 IR satırı ve
754 tanı, köprü kart ve 323 test, stdlib_check geçti. Seçim test_tumu
olduğundan çalıştırılmadı.

## Ek tur 2 · 03.56

İlk turdaki en büyük üç K/C komut oranını [yeniden ölçtüm](../../docs/drivers/codex286_tur2.tsv).
Büyük girdide JSON okuma 2123142 → 1715943, yazma 1042393 → 811901,
harf 417826 → 328534. Üç boyda kazanç. Kapı 9,19 sn, 447 sınır, 8 çıktı
bozması, bir boy bozması (28 farklı bayt), bir tavan bozması. Seçim
test_tumu, çalıştırılmadı.

## Ek tur 3 · 03.59

[Üçüncü deneme](../../docs/drivers/codex286_tur3.tsv) beş iş, önceki
ve yeni üçlünün birleşimi. Ek değişikliklerin beşini de geri aldım.
Düz boşluklar için tek karşılaştırma yolunu korudum. İki ek tavan
bozması çalıştı. [Son ölçüm](../../docs/drivers/codex286_son.tsv) 60
satır, 23 komut düşüşü, 37 eşitlik. Kapı 7,51 sn. 447 sınır, 127 iç
boy, 8 çıktı, 1 boy ve 3 komut bozması. İlk seçim ve f577e24ab
ile yinelenen seçim test_tumu, çalıştırılmadı.

Ön denetimde harita 1448 canlı satır, 1089 kapı. Kapi178 10 test ve
4 bozma, kapsam 631 kalıp, taşınabilirlik 252 dosya. Yüzey haritası
ve sabotaj envanteri bayattı, bu nedenle lint önkoşulu da kırmızı.
Paylaşılan h0/k121 3cb2b1db4'e ilerledi. İki taban arasında stdlib
farkı yok. Kapsamda ilk taban f577e24ab, kendi farkımda görev
commit'i 273796ff1 esas alındı.

## Kapanış · 04.00.51–04.03.22

`python3 -B tools/sabotaj/denetle.py --yaz` iki dolaylı aday ekledi.
`make -j2 -f Makefile -f tests/drivers/Makefile.drivers uretilenler_yenile`
yalnız yüzey haritasındaki kapı sayısını 510’dan 511’e güncelledi.
İki üretilen dosya son ayrı commit’te. Yeni kök veya belgeler altı
el yazımı belge olmadığından codex286_belgeler.tsv yalnız başlıklı.

`/home/msyrt/sinirli.sh make -j2 -k --output-sync=target -f Makefile -f tests/drivers/Makefile.drivers`
ile aşağıdaki 15 hedef birlikte 151 saniyede çıkış 0 verdi. Altın
sonuçtaki x86_64 QEMU çağrılarını bu ağacın build dizininde flock
ile seri çalıştırdım. build/d286/son.log içinde atlama işareti yok.

| Kapı | Sonuç |
|---|---|
| calistir_kithiz286 | 8,80 / 60 sn, 60 eşlik ve tavan, 447 sınır, 127 boy, 12 kırmızı denetim |
| calistir_tutar266 | 16,96 sn |
| calistir_basvuru260 | 17,54 sn |
| calistir_lig276 | 1,27 sn |
| calistir_codegen_bootstrap | 377772 IR satırı aynı, 754 dosyada aynı tanı |
| calistir_altin_sonuc | 4092 satır, 5 üyelik/kaynak ve 7 sonuç bozması |
| calistir_chatgpt_kopru | kart ve 323 test |
| calistir_kapi_kayit | 1448 canlı satır, 1089 farklı kapı, 94 gerekçeli istisna |
| calistir_kapi178 | 10 test, 4 bozma |
| calistir_kapi_kapsam | 631 çağrı kalıbı, 631 giriş |
| calistir_uretilenler | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 164 belge, 58 tarihsel/dış ad, 40 kısa ad |
| calistir_tarif_tasinabilir | 252 dosya |
| calistir_sabotaj158 | 1248 kayıt, 519 çözülemedi, 0 hata |
| lint | boşluk ve envanter kontrolleri geçti |

Geniş koşum kaydı yok. Yerleşim, yaş ve kaynak farkı doğrulanamadı.
Tam, geniş ve dayanıklılık takımları başlatılmadı. Harita denetiminde
geçen takım adları kayıt sayımıdır. Ek yerel sınamada 420 metin/desen
çifti için indeks, son_indeks, say ve bul_tum bayt konumları Python
ile -O0 ve -O3’te eşleşti. Süre farkı çıkan aynı komutlu üç satırın
dokuz çift tekrarı [bulgularda](../../docs/drivers/codex286_bulgular.md).

Dört modülde 127 genel bildirim aynı. Görev commit’inden sonraki 27
dosya kapsam içinde. Yeni C286 kusuru, dal değişikliği, birleştirme,
rebase, push veya PR yok. Toplam süre yaklaşık 21 dakika.
