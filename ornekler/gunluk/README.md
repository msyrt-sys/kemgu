# Tek girdili günlük araçlar

Her dosyayı aynı dizindeki ortak modülle derle. Depo kökünde örneğin

```sh
make -j2 build/kemgu build/kdl_runtime.o
build/kemgu --llvm ornekler/gunluk/paylar.kem > build/paylar.ll
clang build/paylar.ll build/kdl_runtime.o -pthread -lm -o build/paylar
build/paylar 2,4,1,2
```

Son satır `eşit` yazdırır. Geçersiz girdide araçlar `geçersiz` yazıp 1 ile
çıkar. Geçerli girdi için çıkış 0. Liste biçiminde her sayı 1–9 ASCII
rakamından oluşur. Boş alan, işaret ve boşluk kabul edilmez.

| Araç | Tek argüman | Çıktının anlamı |
|---|---|---|
| paket | 12,18 | Artıksız en büyük paket boyu |
| periyot | 12,18 | İki döngünün ortak periyodu. Her değer en çok 46340, sıfırda sonuç 0 |
| ortanca | 6,1,2,9 | Ortadaki değer veya iki ortanın aşağı yuvarlanmış ortalaması |
| ortalama | 6,1,2,9 | Aşağı yuvarlanmış aritmetik ortalama |
| sik | 6,1,2,9 | En sık değer, eşitlikte ilk görülen |
| cesit | 4,4,8 | Farklı ürün sayısı |
| aciklik | 8,3,7 | En büyük ile en küçük ölçümün farkı |
| esik | 60,61,30 | 0–100 aralığındaki notlardan en az 60 olanların sayısı |
| oran | 6,9 | Sadeleştirilmiş pay/payda |
| paylar | 2,4,1,2 | İki pay/payda çiftinin sayısal eşitliği |
| hafta | 2024,2,29 | Yıl, ay, gün için pazartesi 0 ile başlayarak gün indisi |
| yilgun | 2024,2,29 | 1 Ocak 1 ile başlayarak yılın kaçıncı günü |
| mola | 23:50 | 15 dakika sonraki saat |
| hazirlik | 00:10 | 30 dakika önceki saat |
| etiket | ç | İki ucu kırpılmış, soldan sıfırla en az altı karaktere tamamlanmış kod |
| uzanti | ş.tar.gz | Dosya adının son noktadan sonraki bölümü |
| ayna | ayışığı | Kod noktası sırasını ters çeviren metin |
| uzunluk | gün | Unicode kod noktası sayısı |
| alan | a;;b | Noktalı virgülle ayrılan alan sayısı, boş alanlar dahil |
| liste | a, b,ç | Boşluktan arındırılmış öğeler, aralarında orta nokta |

`ortak.kem` içindeki sayilar ve dakika geçersiz girdide hiç döndürür.
saat dakika sayısını 24 saate sarar. denk_mi sadeleştirilmemiş iki
kesri tam64 çapraz çarpımlarla karşılaştırır, geçersiz kesirde yanlış
döndürür. Bu yordamlar yalnız örnek modülünden içe aktarılır.
