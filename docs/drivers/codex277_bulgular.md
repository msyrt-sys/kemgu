# Dalga 277 · Derleyicinin kendi maliyeti
37 ayrı girdi için dinamik LLVM komutu %8,18 azaldı.\
Derleyicide %7,80, kabukta %8,35, masaüstünde %8,53 düşüş var.\
34 işi tek dosyada derlerken düşüş %7,36.\
Beş ayrı yavaşlatma aynı çıktıyı verdi ve komut kapısına takıldı.\
İki ek turda en az ilerleyen üç işin hiçbiri dörtlü gruplamayı geçmedi.

## 1. Aynı girdide önce ve sonra

[Taban](codex277_taban.tsv) ve [son ölçüm](codex277_son.tsv) aynı 38
derlemeyi içeriyor. Toplamda birleşik lig satırını dışarıda bıraktım.
Böylece 34 tekil iş birer kez sayılıyor. Lig satırı Dalga 276 ile aynı
birleşik kaynağın maliyetini ayrıca gösteriyor. Her tekil iş kendi
yardımcılarıyla derlendi. İki ayrı işin kullandığı indir ikisine de giriyor.

| Girdi | Önce | Sonra | Azalma |
|---|---:|---:|---:|
| Derleyicinin taban kaynağı | 11.551.259.593 | 10.650.212.228 | %7,80 |
| x86 kabuk | 12.698.755.104 | 11.638.404.643 | %8,35 |
| x86 masaüstü | 6.182.725.792 | 5.655.262.821 | %8,53 |
| Lig tek dosya | 146.560.159 | 135.768.835 | %7,36 |
| 37 ayrı girdi | 30.606.389.455 | 28.101.569.496 | %8,18 |

[Döküm](../../tests/derhiz277/dokum.py) kabuğu UEFI betiğinin çalışma
zamanı sırasıyla birleştiriyor. Aynı yığın bağlama işlemi ve --tahliye
seçeneği uygulanıyor. Masaüstü Dalga 245'in x86 kullanıcı programı.
[Blok sayacı](../../tests/derhiz245/olc.py) eski tohumun ürettiği
LLVM'de her temel bloğun ilk komut sayısını giriş adediyle çarpıyor.
Sayaç kodu, C çalışma zamanı ve son bağlamadaki makine komutları hariç.
Her ölçümde normal ikiliyle IR ve tanılar bayt bayt karşılaştırılıyor.

Evreler sırasıyla giriş ve diğer işler, kaynak okuma, sözcük çözümleme,
ayrıştırma, tip kapısı, modül çözümü ve birleşik üretim. İç evreye girince
dış evrenin sayımı duruyor. Örneğin tip kapısındaki ayrıştırma kendi
sütununda. Dosya yolunun uzunluğu diğer işler ve modül sayımını etkileyebilir.

## 2. İlk on işlev

[Önceki](codex277_on.tsv) ve [sonraki](codex277_son_on.tsv) sıralamalar
hem toplamda hem her girdide ilk on işlevi veriyor. Her komut yalnız
çalıştığı işleve yazılıyor. [Sıralayıcı](../../tests/derhiz277/sirala.py)
evreler ve işlevlerin toplamlarını her girdide karşılaştırıyor.

| Taban sırası | İşlev | Komut |
|---:|---|---:|
| 1 | kdl.al.i32 | 3.459.563.490 |
| 2 | fh_ozet | 1.756.877.477 |
| 3 | kdl.esit | 1.453.077.081 |
| 4 | kb | 1.406.588.694 |
| 5 | kontrol_dugum_ic | 963.607.028 |
| 6 | kdl.al.ptr | 885.269.649 |
| 7 | lex_et | 867.217.207 |
| 8 | kdl.bayt_g | 856.711.238 |
| 9 | kdl.boy | 796.599.070 |
| 10 | kdl.al.i8 | 725.320.544 |

## 3. Beş değişiklik

[Biriken maliyet](codex277_adim.tsv) her satırda aynı girdiyi izliyor.
[Derleyici](../../selfhost/codegen.kem) dışında ürün dosyası değişmedi.
Yeni önbellek yok. Yerel bayt yalnız o konum işlenirken kullanılıyor.

| Adım | 37 girdide izlenen yol | Önce | Sonra |
|---|---|---:|---:|
| a | kb | 1.406.588.694 | 861.318.146 |
| b | kb | 861.318.146 | 526.303.306 |
| c | harf_mi | 234.222.239 | 90.025.130 |
| d | fh_ozet | 1.756.877.477 | 1.363.994.717 |
| e | yaz_str ve yb | 834.092.812 | 563.452.950 |

1. Dizi boyu negatif olamaz. İşaretsiz karşılaştırmada negatif indis de
   sınırın dışında kalır. İşaretli tam8 okunduktan sonra alt sekiz bit
   eski 0…255 değerini verir.
2. Boşluk ve yorum ayrımında, sonra belirteç başında aynı bayt kullanılır.
   Döngü sonuna erişildiğinde önce dosya sonu dönülür. Yalnız CR ile
   CRLF ayrımı korunur. Satır sonu yordamı da ilk baytı bir kez okur.
3. ASCII büyük ve küçük harflerin 0x20 biti birleştirilir. İşaretsiz
   farkın 26'dan küçük olması iki harf aralığını verir. Türkçe iki
   baytlı dizilerin ilk baytı en az 195. İkinci bayta ancak bu durumda
   ve girdi bitmediyse bakılır. Kabul edilen çiftler değişmedi.
4. Ad özeti her baytı aynı sırada, aynı işaretle ve 131 çarpanıyla
   işler. Dörderli gruptan artan 0…3 bayt eski döngüden geçer.
   Kısa adlarda ek sınama pahalı. Birleşik ligde bu işlev 2.504.204 →
   2.735.043 komuta yükseldi. Uzun adların yoğun olduğu kabukta
   812.512.952 → 611.405.257 komuta düştü. Tek başına d adımı
   birleşik lig dahil 38 girdinin 27’sinde komut sayısını artırdı.
   37 tekil girdinin toplamında 392.882.760 komut azaldığı için kaldı.
5. Ham metin yazımında aynı gruplama uygulanır. Her bayt doğrudan
   yaz_bayt ile gönderilir. Yeni satır veya UTF-8 dönüşümü eklenmez.
   Birleşik ligde yaz_str ve yb 8.985.906 → 6.198.191 komut.
   Tablodaki de sütunu bu son adımı da içeriyor. 38 girdinin
   her birinde de toplamı başlangıç değerinin altında.

## 4. Süre ve tepe bellek

[Maliyetler](codex277_maliyet.tsv) ARM64 Linux, Clang 18, -O2 ve LTO
ile CPU 18'de alındı. [Ölçüm](../../tests/derhiz277/maliyet.py) önce
iki ikilinin çıktısını karşılaştırıyor. Ardından sekiz dönüşümlü çiftin
en kısa duvar süresini ve ayrı altı sürecin en yüksek RSS değerini alıyor.
Süreye süreç başlatma dahil. Çıktı süre ölçümünde /dev/null'a gidiyor.

| Girdi | Önce ms | Sonra ms | Değişim | Önce KiB | Sonra KiB |
|---|---:|---:|---:|---:|---:|
| Derleyici | 446,696 | 431,222 | −%3,46 | 102.980 | 102.816 |
| Kabuk | 530,227 | 541,943 | +%2,21 | 126.808 | 126.796 |
| Masaüstü | 255,085 | 259,510 | +%1,73 | 65.680 | 65.668 |
| Birleşik lig | 6,583 | 6,955 | +%5,65 | 8.004 | 7.736 |

Kabuğun tepe belleği en yüksek. Büyük üç girdide bellek farkı %3 altında.
İkili boyu 3.541.168 → 3.278.416 bayt. GNU size metin alanı 3.362.707 →
3.130.415 bayt. Bağlamadan sonra gömme kararları da değişiyor.
Konak perf sayacına erişim kapalıydı. LLVM sayımından ARM64 makine
komutu veya süre farkı çıkarmıyorum.

## 5. Düzenleyici gecikmesi

20 satırlık aritmetik örnekte --check için 100 çiftin en düşük
süresi 380.165 → 368.965 ns. %2,95 farkı kazanç saymadım.
Tepe RSS 3.140 → 3.064 KiB. CPU 19'da [üç ek seri](codex277_kisa.tsv)
yüz çiftten oluşuyor. En kısa süreler 367 → 377, 392 → 385 ve
386 → 379 µs. Aynı serilerde birleşik ligin LLVM üretimi 6,623 →
6,653, 6,553 → 6,851 ve 6,713 → 6,676 ms sürdü. İlk serideki
yavaşlama her denemede görülmedi. Lig için süre kazancı gösterilemedi.

## 6. Kısa kapı ve bozma

[Kapı](../../tests/derhiz277/kapi.py) ilk ölçümün %3 üstünü aşağı
yuvarlayarak altı tavanı sabitliyor. Geçerli lig dosyası ve 128 uzun
adlı işlevde sayaçlı IR asıl ikiliyle karşılaştırılıyor. CRLF ve yalın
CR içeren hatalı dosyada tek T002, satır 3, bayt sütunu 30 bekleniyor.
[Dışarıda çalışan bozmalar](../../tests/derhiz277/boz.py) eski
tohumla kuruldu. Beşi de aynı çıktıyı üretti ve komut sınırına takıldı.

| Bozma | Ölçülen yol | Tavan | Bozuk |
|---|---|---:|---:|
| İşaretli bayta dallanarak 256 ekle | kb | 1.676.522 | 2.230.272 |
| Boşlukta ikinci kez oku | lex | 14.323.614 | 15.268.230 |
| ASCII için iki ayrı aralık sına | harf_mi | 294.559 | 774.984 |
| Ad özetinde dörtlü grubu kapat | uzun adlar | 224.384 | 329.035 |
| Yazımda dörtlü grubu kapat | yaz_str ve yb | 6.384.136 | 7.689.342 |

Altıncı sınır birleşik ligde 139.846.334 komut. Tüm tavanlara tam
eşit ölçüm geçiyor. Her birini tek başına bir komut aşmak reddediliyor.

## Ek havuz

37 ayrı girdiyi ilk turun sonunda kalan komut oranına göre sıraladım.
En düşük düşüşler Sobel %6,87, kümeleme %7,31 ve Sudoku %7,50.
[Deney](../../tests/derhiz277/tur.py) her turu taze kopyada kurdu.
[Sonuçlarda](codex277_tur.tsv) her hücre aynı turun aynı uzunluktaki
geçici yollarını kullanıyor. İkili ve sekizli gruplar üç işte de
daha çok komut çalıştırdı. İkisini de eledim.

| İş | İlk tur, 4 | İkinci tur, 2 | Üçüncü tur, 8 |
|---|---:|---:|---:|
| Sobel | 6.643.934 | 6.676.297 | 6.668.245 |
| Kümeleme | 8.628.857 | 8.668.825 | 8.670.376 |
| Sudoku | 10.147.046 | 10.182.395 | 10.177.811 |

## Eşlik ve yineleme

[Karşılaştırıcı](../../tests/derhiz277/esit.py) 256 bayt değerini
tanımlayıcı başı, devamı ve dosya sonunda deniyor. İzlenen 5.789
kaynakta --check çıktısı, tanılar ve çıkış kodu aynı. 3.503 kabul
ve 2.286 ret var. Üç hedefin --llvm sayıları [ilerleme
notunda](../../otomasyon/chatgpt/codex277_ilerleme.md). İki kuşakta
377.772 satır IR ve 754 örnekte tanı aynı. Yeni bir doğruluk
kusuru bulunmadı.

Aşağıdaki örnekte taban ikilisi ve taban IR'ı eski tohumdan, izlenen
dosyalara dokunmadan kuruluyor. Ara adımlar için taban kaynağı sabit
kalır. Derleyici sürümleri sırasıyla ea5a9a936, a86136f52, d8465589e ve
ad8853627. Yalnız d için son sürümde yaz_str gövdesini c sürümünden
alın. de iki dörtlü döngünün de etkin olduğu son sürümdür.

```bash
set -eu
s=/home/msyrt/sinirli.sh
"$s" make -j2 build/kemgu build/codegen
d=$(mktemp -d build/d277-XXXXXXXX)
git show 261344753:selfhost/codegen.kem > "$d/taban.kem"
"$s" build/kurucu --llvm --tahliye "$d/taban.kem" > "$d/taban.ll"
"$s" clang -O2 -flto -x ir "$d/taban.ll" -x none build/kdl_runtime_lto.o -o "$d/taban"
for kol in taban son
do
    ir="$d/taban.ll"
    if [ "$kol" = son ]; then ir=build/codegen.ll; fi
    "$s" python3 -IB tests/derhiz277/dokum.py "$ir" "$d/taban.kem" "$d/$kol.json" > "$d/$kol.tsv"
    python3 -IB tests/derhiz277/sirala.py "$d/$kol.tsv" "$d/$kol.json" > "$d/$kol-on.tsv"
done
"$s" taskset -c 18 python3 -IB tests/derhiz277/maliyet.py "$d/taban" build/kemgu "$d/taban.kem"
"$s" taskset -c 19 python3 -IB tests/derhiz277/maliyet.py "$d/taban" build/kemgu
"$s" python3 -IB tests/derhiz277/esit.py "$d/taban"
"$s" python3 -IB tests/derhiz277/boz.py
"$s" python3 -IB tests/derhiz277/tur.py
"$s" make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_derhiz277
```
