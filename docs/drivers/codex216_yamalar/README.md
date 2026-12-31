# Çalışma zamanı ve sahiplik sınırları

## C216-001 · Panikte katılma

C216-001.kem.in için `build/kemgu --llvm` çıktısını clang ve
`build/kdl_runtime.o` ile bağlayıp sınırlı süreçte çalıştırdım.
Standart hata `C216-001` ve `PANIK: sifira bolme`, dönüş SIGABRT (-6).
Bir işçinin birleştirmesi tamamlanamadı, `katildi` çıkmadı. DT-ES-001 ile
uyumlu. Bu bir derleyici kusuru değildir. Dört koşucunun üçünün de
başlatıldığı çağrıda süreç durmadan önce üç katılmayı garanti etmek için
çalışma zamanında görev hatasının üst göreve iletilmesi ve bekleyen kanal
uçlarının uyandırılması gerekir. Bugün geri kazanılabilir hataları değer
olarak dönüp katılmadan sonra işleyin. Başlatma reddi ayrıca sınanıyor.

## C216-002 · Salt okunan girdi

`build/kemgu --check docs/drivers/codex216_yamalar/C216-002.kem.in`
DRF008 ile 1 verir. G614'teki L002'nin başvurulu biçimidir. Dondurma
başvuruyu göreve taşınabilir yapmıyor. Derleyicide bütün takma adlardan
yazmayı son katılmaya kadar dışlayan bir sahiplik kanıtı gerekir. Şimdiki
çözüm ayrı depoya kopyalamaktır. 1024 × 1024 tam32 sağ matriste dört
koşucunun üç ek kopyası 3 × 1024² × 4 = 12 MiB tutar. Bu, olası veri
hareketi kazancıdır. Süre kazancı ölçülmedi.

## C216-003 · Birleştirmeden sonra kalan bellek

`python3 -B tests/paralel216/bellek.py` her şekli ayrı süreçte,
`--tahliye`, ASan ve sızıntı denetimi açık çalıştırır. Kalan tahsiste
1 verir. C216-003.kem.in örneğinde 8192 öğe ve dört koşucu için
1064 bayt bildirildi. İki kanal 2 × 176 bayt, iki kuyruk 36 × 8 ve
32 × 8 bayt, üç görev bölgesi 3 × 56 bayt. Çağrılan işlev kendisi
bellek ayırırsa daha fazlası kalabilir. Sık çağrılarda payı 1 tutmak
işçi ve kanal tahsisini önler.

Üretilen IR'da `kdl_gorev_basla_kapanis` bayrağı 2. Kapanış çevresi
bırakılıyor, işçi bölgesinin bırakılabileceği kanıtlanmıyor. İki kanal
yardımcı işlev üzerinden görevlerin eline geçiyor ve serbest bırakma
çağrısı üretilmiyor. Önerilen düzeltme, kaçış özetinin sahipliği yalnızca
gelen dizinin geri gönderildiği bu yolda izlemesi, tüm tutamaçların
birleştirildiği ve sonuç kanalının boşaltıldığı noktada iki kanalı da
bırakmasıdır. Kaçış kanıtı olmadan bölge bayrağını açmak güvenli olmaz.
Bu değişiklik derleyici kapsamındadır.

## C216-004 · Kâhin kayıtları

`tests/stdlib/kahin.py` sonunda bütün .kem modülleri ile sabit kayıt
kümesini karşılaştırıyor. İki yeni modülün kaydı eksik. Bu dosya kapsam
dışında. Aşağıdaki iki girdiyi `DENEY` sözlüğüne ekleme önerisi geçici
bellek içi sözlükte sınandı. Her modül için 2004 girdi hem düz hem de
ASan ve tahliye açık geçti. Depodaki ayrı `kahin90` hedefine bu kayıtlar
eklenmeden modül kümesi eşitliği sağlanmaz.

```python
    "paralel": (
        """değişken xs = esle(d, |x: tam32| x*2, 4);
        bildir(indirge(xs, 0, |x: tam32, y: tam32| x+y, 4));
        bildir(sirala(xs, 4)[0]);""",
        lambda a, b, d: [2*sum(d), 2*min(d)],
    ),
    "gruplu": (
        """değişken t = grup_olustur(5);
        grup_koy(t, a, b);
        sec(grup_bul(t, a));
        bildir(dizi_boyut(grup_benzersiz(d)));""",
        lambda a, b, d: [b, len(set(d))],
    ),
```
