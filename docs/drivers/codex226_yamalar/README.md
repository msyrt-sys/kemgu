# Dalga 226 için en küçük örnekler

Üç dosya da depo kökünde aşağıdaki yolla derlendi. Üçünde de normal
çıkış 0. İlk iki bulgu hız sınırı, üçüncüsü bellek ömrüyle ilgilidir.

```sh
build/kemgu --llvm docs/drivers/codex226_yamalar/C226-002.kem.in > build/kova226.ll
clang -O3 -Wno-override-module build/kova226.ll build/kdl_runtime.o -o build/kova226
/home/msyrt/sinirli.sh build/kova226
```

## C226-001 · Genel tekilleştirmede yalnız eşitlik

[C226-001.kem.in](C226-001.kem.in) iki işlevde ilk görülme sırasını
denetler. Genel gövde yalnız eşitliği kullanabilir. Farklı n öğe için
n(n−1)/2 karşılaştırma gerekebilir. Tam32 için derleyici türü
somutlaştırdıktan sonra, değişmeyen giriş ve yeni çıktı koşullarında,
aralık genişliğini tam64 ile hesaplayan bir yolu seçebilir. Genişlik
n'yi aşarsa eski gövde kalmalı. İlk görülme sırası ve boş dizi korunmalı.
Metin, NaN ve işaretli sıfır için bu dönüşümü uygulamamak gerekir.

Aynı dağılımda erişilebilir süreyi `tests/lig226/olc.py --gruplu`
ölçüyor. 32 KiB'de yaklaşık 11,8 µs, genel yol 100–130 µs. Bu bir
uygulama karşılaştırması. C'nin 6,7 µs süresine kadar kalan farkın
tamamını derleyiciye yüklemek mümkün değil.

## C226-002 · Pozitif kapasitede normalleştirilmiş kalan

[C226-002.kem.in](C226-002.kem.in) için LLVM çıktısı `srem i32`.
Tabloda da k çalışma zamanında biliniyor. Kaynakta yalnız k pozitif
ve ikinin kuvvetiyken maske kullanmak 64 B ve 2 KiB'de 1,07×, 32 KiB'de
kurmada 1,20×, büyütmede 1,45× verdi. Ancak hiz180 normalleştirme
yolunda tam bir kalan sayıyor. O kapıyı değiştirmedim. Öneri,
normalleştirilmiş kalan kalıbını eniyileme aşamasında saptamak,
değişmeyen pozitif k için güç sınamasını döngünün dışına almak ve
yalnız o dalda x & (k−1) uygulamak. Ham işaretli kalan için eşdeğerlik
yok. Sıfırda panik ve negatif k için eski yol korunmalı. Ölçülen
oranlar tüm tablo maliyetine aittir, C'nin çarpımsal karması ve tek
baytlık işaretleri farklıdır.

## C226-003 · Satır işçisi katıldıktan sonra kalan bölge

[C226-003.kem.in](C226-003.kem.in) için son görev çağrısının bayrağı
2. `python3 -B tests/paralel216/bellek.py` ile tahliye ve sızıntı
denetiminde 8193 satır için üç adet 56 bayt kalıyor. Çıktıyı işçide
ayırıp döndürme denemesi yardımcıyla da doğrudan kapanışta da
196848 bayt bıraktı. Çağıranda ayırma 196680 baytı önledi. İşçinin
geri çağrısı kendisi tahsis yaparsa kalan miktar artabilir.

[C216 örnekleri](../codex216_yamalar/README.md) de bu tabanda denendi.

- C216-001 hâlâ SIGABRT veriyor, katılma yazısı çıkmıyor. Panik sözleşmesi
  korunuyor. Kurtarılabilen hatalar için işçiden değer döndürüp katılma
  sonrasında incelemek mümkün. Panik sonrasında üç açık işçiye kadar
  katılma garantisi, çalışma zamanı tarafından hata iletimi ve kanalda
  bekleyenlerin uyandırılmasını gerektirir. Süre kazancı ölçülmedi.
- C216-002 hâlâ DRF008. Sahiplik denetimi, son katılmaya kadar hiçbir
  takma addan yazılamayacağını kanıtlayabilirse 1024² tam32 matriste
  üç ek kopyadan 12 MiB, 131072 satırda üç çeyreklik başvuru kopyasından
  768 KiB tasarruf edilebilir. Metin içeriği zaten paylaşılır.
- C216-003 için kapsanan işlerdeki dolaylı çağrının ve onun çağırdığı
  işlevlerin kaçış özetini izle. Çıktı dizisinin kapasitesi yetiyorsa,
  işçi yalnız tam32 yazıyorsa ve başka bir yol bölgeyi dışarı vermiyorsa
  birleştirmede bölge serbest kalabilir. Kanallarda da bütün uçların son
  kullanımı ve son katılma kanıtlanmalı. Eşlemede üst sınır bu örnekte
  1064 bayt, satır örneğinde 168 bayt. Genel bir bayrak değişikliği
  kaçabilen dizilerde erken serbest bırakmaya yol açar.
- C216-004 için iki kayıt bu dalda eklendi. Modül kümesi 44/44.

## C226-004 · Belge üreticisinin eski tablo beklentisi

`python3 -B tools/belge/denetle154.py` komutu bu dalın tabanındaki
`tools/belge/dil_uret.py` satır 53'te IndexError veriyor.
`ayrilmis_yerlesik_mi` içinde `Dizi<metin> = [` artık bulunmuyor.
Aşağıdaki iki satır aynı uyumsuzluğu gösterir.

```python
alan = 'ver metin_esit(ad, "bir");'
alan.split("Dizi<metin> = [")[1]
```

Üretici için öneri, ilgili işlevin gövdesindeki ad karşılaştırmalarını
çözümleyip mevcut anlam tablosu ile tam küme eşitliğini korumaktır.
Eski biçime geri dönülürse her sorguda geçici dizi kurulabilir.
Ayrıca `belgeler/README.md` içindeki Programcı bölümüne şu satır
eklenmelidir. İki dosya da bu dalganın kapsamı dışındadır.

```md
- [Paralel programlama](paralel_programlama.md)
```

Sayfanın kendi denetimi `belge_hatalari` ile sıfır hata, dört kabul.
`dizin_hatalari` yeni sayfa için sıfır kayıt bildirdi.

## C226-005 · Kılavuzda Sol/Sağ işleyicisi

`python3 -B tests/drivers/kilavuz137/belge.py` satır 153'te
`ValueError: İşleyici eksik Sol/Sağ` veriyor. 4d7084565 tabanında da
`KOD` tablosundan yalnız bu iz eksik. `resim_tus` altı tuşu kabul ediyor.

```python
iz = "kod!=331 ve kod!=333 { ver; }"
koşul = "kod!=331 ve kod!=333 ve kod!=327 ve kod!=335 ve kod!=329 ve kod!=337 { ver; }"
assert iz in koşul
```

Önerilen tek satırlık düzeltme, aynı dosyanın 76. satırında
`('sol sag', 'Sol/Sağ')` değerini yukarıdaki altı tuşlu koşulla
güncellemek. Yalnız bellekte bu değerle `belge.main()` çalıştırılınca
14 sayfa ve 34 tuş doğrulandı, 12 bozma yakalandı. Denetleyici ve
masaüstü kaynağı bu dalganın kapsamı dışında kaldı.
