# Dalga 217 ilerleme

Yerel dal codex/dalga217, görev b8b5622eb (ebeveyn e19e1e199).
30 Aralık 2026, TSİ. Tüm üretilen programlar sinirli.sh kapsamında.
Son paralel koşum eki nedeniyle seçici test_tumu önerdiğinde yalnız
önizleme ve kendi kapıları kullanıldı. Tam, geniş ve dayanıklılık takımı yok.

## 1. İşler

08.55–09.03 · 34 iş, üç boy. build/kemgu --check ve --llvm, Clang -O3
ve Python kâhiniyle 102 tam çıktı eşleşti. İlk denemede bayt girdisini
array('i', bytes) dört baytlık sözcüklere ayırdı. iter ile düzeltildi.
LZ4'te 319 baytlık dizinin kâhini 315'te kesiliyordu. Tekrar üst sınırı
22 oldu. İlk seçim test_tumu. perf erişimi kapalı (paranoid=4).

## 2. Üç dil

09.05 · sinirli.sh python3 -B tests/lig217/lig.py ile 34 × 3 × 4
eşleşti. C11, C++20, C11 -march=native, KEMGU. Tümünde -O3 ve
-ffp-contract=off. Seçim test_tumu. C ve C++ ortak gövdeyi kendi
dizi türleriyle derliyor. C++ öbek, kopyalama ve sıkıştırma sınırı
için standart kitaplığı kullanıyor.

## 3. Ölçüm

09.06 · sinirli.sh python3 -B tests/lig217/olc.py. CPU 19, yük 19,19.
102 satır, dört kol, bir ısınma ve 11 sayaçsız tekrar, ayrı blok sayımı.
Çıktı her tekrarda doğrulandı. Üç büyük süre oranı seyrek 2,61,
fark 2,58, fft 1,59. Seçim test_tumu.

## 4. Kök ve IR deneyleri

09.11 · olc.py çıktısından profil.py ile K ve C komut dökümleri çıkarıldı.
deney.py aynı üç boyda önce 9 değişkeni (11 tekrar), sonra 10 değişkeni
(15 tekrar) ve 17 iş için 8 ek değişkeni (31 tekrar) sınadı. Her koşumda
K yeniden ölçüldü. İlk ek koşumda nonnull yanlışlıkla store üzerinde de
üretildi. Clang reddetti. Parametreyle sınırlandırıp baştan koştum.
tablo.py 102 taban, 102+102+51 deney ve 102 profil satırını doğruladı.
Her değişkenin her tekrarı ve ayrı sayaçlı kopyası tam çıktıyı denetledi.
Seçim test_tumu. Ürüne dönüşüm uygulanmadı.

## Ek havuz

09.14 · Büyük K/C sırasıyla seyrek, fark ve FFT. İkinci turda sekiz
IR kopyası ve K, üçüncüde K, ön denetimli kopya ve C. Üç boy, 41 tekrar.
Ön denetim dahil büyük boy hızlanmaları sırasıyla 2,12×, 2,54×, 1,54×.
İlk sayaç deseni sekiz yuvayı eşlediği için üretim durdu. Geri kenar ve
hedef yükü ile sınırlandırınca yalnız beş sayaç kaldı. LLVM yerleşim
uyarısından sonra aynı hedefin Clang yerleşimiyle koşum yenilendi.
koruma_sina.c temiz 0, geçersiz sütun, taşan sayaç ve ikinin kuvveti
olmayan boyu kabul eden üç bozma 2, 6, 9. tablo.py yeşil. Seçim test_tumu.

## 6. Kısa kapı

09.16 · make -j2 -f Makefile -f tests/drivers/Makefile.drivers calistir_lig217
13,09 sn. 408 eşlik, 48 ret, 34 LLVM ve 34 ARM64 tavanı. Küçük boyda
olay bozması ilk 256 kaynağın yeniden çıkmasını beklemediğinden sessiz
kaldı. Bozmalar orta boya taşındı. 34 yerel bozma dönütü kod 3.
Sayaç adının gölgelenmesi düzeltildi. CRC'ye fazladan bayt denetimi
eklemek çıktıyı korudu, ARM64 14394 > 10180 ve LLVM 47255 > 32782.
Üç koruma ve sıfır süre ile birlikte 40 kırmızı denetim.
ASan ve UBSan ile iki yerel karşılığın 204 çıktı ve 24 ret örneği geçti.
Haritadan önce seçici test_tumu önerdi.

## 5. Bulgular ve ek doğrulama

09.24 · 11 küçük örnek --check ile geçti, kemgu ve codegen aynı IR'ı
üretti. 10 iş 61 tekrar ve 3 boyla yeniden ölçüldü. Sırt çantasında
STY → STYB iki koşumda da 1,18×. B-ağacı ve satranç için 61 tekrarlı
çıkış deneyi eklendi. Satrançta J ilk ölçümde 1,025×, ikinci ölçümde
1,07×. Eşik altında kalan ölçüm kazanç sayılmadı. Belgeler envanteri
yalnız kök ve belgeler altını kapsadığı için yeni satır gerekmiyor.

Harita commit'inden sonra test_secili TABAN=b8b5622eb sekiz hedef seçti.
Kayıt geçti, 1068 canlı satır ve 1024 kapı. Köprü kart ve 323 test geçti.
İlk koşumda üretilen yüzey haritası ve ayrı sabotaj158 koşumunda envanter
güncel değildi. Altın 4585 satırda 0 fark, kapi178, kapsam 631/631 ve
taşınabilirlik 187 dosya geçti.
