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

## Kapanış

09.24 · Envanter için python3 -B tools/sabotaj/denetle.py --yaz,
üretilenler için make -j2 uretilenler_yenile kullanıldı. 65 dosyadan
birinde yüzey sayısı 446'dan 447'ye çıktı. Envanter aracı üç yeni
adayın yanında lig680'deki iki eski satır konumunu da yeniledi.
Bu iki çıktı son ayrı commit için ayrıldı.

İkinci make -j2 test_secili TABAN=b8b5622eb dokuz hedef seçti.
Kayıt 1024 kapı ve 94 gerekçeli istisnayla geçti. Üretilen 65 dosya
güncel, yenilenen 0. Belge kapısı 9/9. Geniş koşum kaydı bulunmadığı
için yerleşim doğrulanmadı uyarısı var. Geniş takım çalıştırılmadı.

### Seçili koşumda tabanda da görülen hata

calistir_surucu_konak içindeki calistir_hiz185, tests/hiz185/kapi.py
satır 128'de durdu. Tekrarlama komutu aşağıda.

```sh
/home/msyrt/sinirli.sh python3 -B tests/hiz185/kapi.py sirala
```

b8b5622eb sürümünden alınan kapi.py, sayac.c ve sirala.kem.in ile
dalın kopyasını aynı derleyici ve çalışma zamanıyla ayrı dizinlerde
sınadım. İki koşumda da 263246 sonuç doğru, sakla 83, beklenen 81.
Geçici LLVM kopyasında her vektör yazımına ayrı sayaç koyunca
sirala_tam için 81 adet `store <4 x i32>`, hizli_sirala için iki ayrı
`store <2 x i64>` birer kez çalıştı. Kapı tüm vektör enlerini topluyor.
Bu, ölçüm kapsamı farkı. Görev kapsamı dışındaki kapı ve sayaç değişmedi.

### Son doğrulama

09.29 · test_secili dönüşü 2. Sıralama kapısı dışındaki devam eden
yerel x86 QEMU işi tamamlandı. BELGE15 sekiz kaynak ve 178 komut,
kılavuz 30 konu, pencere ve klavye geçti. Senaryo167 de 374 betik ve
228 senaryoyla geçti.

09.30 · Bağımsız calistir_lig217 12,94 sn, 408 eşlik, 48 ret,
34 LLVM ve 34 ARM64 tavanı, 40 kırmızı denetim. calistir_sabotaj158
966 kayıt, 239 statik olarak çözülemeyen kayıt ve 0 hata. Yeni üç
adayın etkisi kısa kapıda doğrudan sınandı. calistir_belge_baglari
150 belge, 58 tarihsel veya dış ad, 40 açıklanmış kısa ad. lint
12 sn, çıkış 0, uyarı yok. calistir_kapi_secici ayrı koşumda 318
bağlantıyı ve calistir_uretilenler 65 dosyayı doğruladı.
calistir_kapi_kayit tekrar geçti. Görevde sayılan on kapanış kapısı
ve calistir_chatgpt_kopru geçti. Seçili takımın hatası açık kaldı.

tablo.py, 22 yerel belge bağlantısı ve git diff --check geçti.
Görev commit'ine göre 37 yol, ebeveynine göre görev dosyasıyla 38 yol
izinli kapsamda. Görev dosyası ve derleyici kaynakları değişmedi.
Üretilen iki dosya ayrı tutuldu. Dış ağ, G6 ve AMT kullanılmadı.
