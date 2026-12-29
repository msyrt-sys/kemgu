# Dalga 150 sözdizimi bulguları

Taban `c8d933c8`. Her kısa örneği bir dosyaya koyup
`build/codegen --checkdump dosya.kem` ile ölçmek mümkün. Çıkış kodu
tanı varken de sıfır. Aşağıda konumlar yerine tanı kodları verildi.
`tani.md` içindeki P kodları, DT-SOZ ile ilişkili L kodları ve iki
kez yazılan niteleyicinin RT006 kodu ayrıştırıcı reddi sayıldı.
Örneğin `işlev f(){a;}` için T002, `işlev f()->tam32{ver doğru;}`
için T020 sözdizimi kabulüdür. `işlev f(){ver 1}` için P090 rettir.

## Belgeden derleyiciye

İlk türetimde 64 üretim, 373 dal ve 196 ayrı kaynak vardı. 25 ret
aşağıdaki ilk iki satıra indi. Ek sınır denemelerinde aynı üretimlerin
birlikte kullanılmasından doğan koşullar da denetlendi.

| Bulgu | En küçük ayırt edici biçimler | Kök ve işlem |
|---|---|---|
| C150-001 | `işlev f(){satıriçi_asm{}}` P266 ve P267, yalnız `mimari:x` P267, yalnız `şablon:"x"` P266 | Belge sıfır maddeye izin veriyordu. On reddin ortak nedeni eksik zorunlu madde. İki sıralama da yazıldı. Son şablon `""` ise yine P267. |
| C150-002 | `işlev f(){0x;}` L013, aynı yerde `0o`, `0b`, büyük harfleri, `0x_`, `0o_`, `0b_`, `1e`, `1.e`, `1E`, `1e+`, `1e-`, `1e_` | Belgedeki yineleme hiç rakam üretmeyebiliyordu. On beş ret DT-SOZ-002 ile uyumlu. Her tabanda ve üste en az bir rakam zorunlu kılındı. |
| C150-003 | `işlev f(){delege(1,);}` ve `geri_al(1,)` P010, `f(1,)` sözdizimi kabulü | Belge sıradan çağrının son virgülünü iki özel çağrıya da taşıyordu. Bunların argüman listesi ayrıldı. |
| C150-004 | `işlev f(){x olarak T < a;}` P319, `x olarak T::<A>()` P124 | Adla başlayan tip önce kendi yolunu ve tip argümanlarını okuyor. Karşılaştırma veya çağrı için dönüşümü paranteze alma kuralı açıklandı. |
| C150-005 | `işlev f(){eşleş x{_()=>{}}}` P220, `işlev f(x:Dizi<A,B>){}` P318b | Joker ve niteliksiz Dizi sıradan ad yerinde özel anlam kazanıyor. Bağlam koşulları belirtildi. |

## Dal kapsaması

`python3 -B -X utf8 tests/belge/gramer150.py --tablo > build/dal150.tsv`
her satırda üretim ve alt düğüm yoluyla seçenek numarasını, tam
kaynağı ve sonucu verir. [Saklanan tablo](../../tests/belge/gramer150.tsv)
ile karşılaştırma, belgeden silinen bir dalı da yakalar. Kökte tek seçenek de sayılır. Köşeli ve küme ayraçları
için boş ve dolu durum ayrı seçenektir. Aynı kaynağa ulaşan yollar
bir kez derlenir. Bu ölçü tüm olası dal birleşimlerini kapsamaz.

| Türetim | Üretim | Hedeflenen dal | Ayrı program | Sözdizimi kabulü |
|---|---:|---:|---:|---:|
| Taban | 64 | 373 | 196 | 171 |
| A sonu | 68 | 404 | 208 | 208 |
| B sonu | 68 | 406 | 209 | 209 |

## Derleyiciden belgeye

| Bulgu | Derleyicinin fazladan kabulü | Öneri ve gerekçe |
|---|---|---|
| C150-006 | `yapı K<T,>{}` → OK | Belgeye girdi, çünkü `test/check_korpus/tc79_32_param_sondaki_virgul.kem` bu biçimi D-802'den beri geçerli sayıyor. |
| C150-007 | `işlev f<>(){}` → OK | Derleyici reddetsin, çünkü bildirimde boş liste tip parametresi tanımlamıyor ve uygulamada boş liste zaten P318 veriyor. |
| C150-008 | `çeşit C{A B}` → OK | Derleyici reddetsin, çünkü aradaki virgülün eksikliği yanlışlıkla ikinci bir varyant tanımlayabiliyor. |
| C150-009 | `işlev f(){eşleş x{hiç::V=>{}}}` → T002, aynı sonuç `değer`, `tamam`, `hata` ile | Derleyici reddetsin, çünkü yapıcı anahtar sözcükleri modül yolu başlatmıyor. |
| C150-010 | `işlev f(){satıriçi_asm{mimari:x şablon:"x" çevrim:(1)}}` → G002 ve AS001 | Belgeye girdi, çünkü parantezler ayrıştırılmış tamsayı düğümünü değiştirmiyor. |

C150-007…009 karar önerisidir. Bunlar için tanıyıcı ret, derleyici
sözdizimi kabulü vermeli. Bir karar değiştiğinde örnekler yeniden
değerlendirilmeli. Derleyici kodunda değişiklik yapılmadı.

### Ölçümün sınırı

`--checkdump` komşu modüllerin tanılarını da veriyor. Örneğin
`docs/drivers/codex123/T123_1_ara.kem` P010 ve T040 bildiriyor.
Aynı baytlar tek başına ölçüldüğünde P010 kayboluyor. T040 ile
sözdizimi tanısı birlikte gelirse giriş geçici dizinde yeniden sınanır.
19 giriş bu şekilde ayrıldı. Hatalı modüller kendi yollarıyla ayrıca
ölçüldü. Tanıyıcı dosyanın tamamını tüketmek zorunda.

### Tek simge değişiklikleri

Tohum 150. Sayılar derleyicinin sözdizimi kararıdır. Beş ayrışmanın
her birinde tek virgül eklemek tanıyıcının kararını da kabule çevirdi.

| İşlem | Kabul | Ret | C150-008 |
|---|---:|---:|---:|
| Silme | 20 | 730 | 0 |
| Ekleme | 8 | 742 | 1 |
| Komşu çiftin yerini değiştirme | 2 | 748 | 2 |
| Yineleme | 8 | 742 | 2 |

### Ağaç denetimi

`--parse` çıktısındaki derinlik ve düğüm değerleriyle EBNF tanıyıcısının
tükettiği simge aralıkları ayrı ayrı denetlenir. Gruplamalar
`(a-b)-c`, `(değil a)==b`, `-(a olarak T)`, `(a<b)>(c)` şeklindedir.
`a >> b` tek kaydırma, `A<B<C>>` iki tip kapanışıdır.
Bağımsız blok ve koşul sonuna eklenen `;` P010 verir.

## Çalıştırma ve kararların izlenmesi

Kısa kapı sürücü alt yapımında kayıtlıdır. Kök takım onu konak
şemsiyesinin altında çağırır. İkinci ve üçüncü komutlar elle çalıştırılır.

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_gramer150
python3 -B -X utf8 tests/belge/gramer150.py --uzun
python3 -B -X utf8 tests/belge/bozma150.py
```

Kısa koşumda 200 değişik ve sekiz dosya, uzun koşumda 3.000
değişik ve bütün izlenen kaynaklar vardır. Tanı sınaması ve bütün
üretim dalları her iki koşumda da çalışır. Bir kural bilinçli olarak
değiştiğinde önce TSV farkını ve karşı örnekleri inceleyin. Yeni
bir dil kararı alınmadan açık farkları kabul listesine eklemeyin.

### C150-011 · Tabanın kapı kaydı

`make -j1 calistir_kapi_kayit` hem temiz `c8d933c8` arşivinde hem
bu dalda `Haritada takım dışı kapılar: ['calistir_tampon144']` ile
2 döndü. Seçici tablosu hedefi içeriyor. Kök Makefile ise Dalga 144
tarifini yüklemiyor. Tarifi ayrıca yükleyen aşağıdaki tanı deneyi
955 farklı kapı ve 94 gerekçeli istisnayla geçiyor.

```sh
MAKEFILES=tests/drivers/mk/144-tampon.mk make -j1 calistir_kapi_kayit
```

Bu yalnız kayıt grafiğini okur. Takım çalıştırmaz. Kök bağlantısı
entegrasyonda ele alınmalı. Standart kapıda hata sürüyor.
