# H0 · P130_01 doğrulaması

## C6 · Çıktı ve bellek

Tek yama olduğu için tekil ve birleşik deney aynı kopyadır.
Geçici kopya, tabandaki `build/codegen --llvm --tahliye` ile derlendi.
İlk IR ve adayın aynı girdiden ürettiği ikinci IR hem -O0 hem LTO bağlantısında `cmp` ile eşleşti.
İlk IR ile oluşturulan iki ikili (-O0 ve -O2 -flto) ayrı ayrı tabanla
karşılaştırıldı. Tablo her ikili için geçerlidir. Toplam 29124 karşılaştırma yapıldı.

| Kip | Girdi | Fark | Çıkış 0 | Çıkış 1 |
|---|---:|---:|---:|---:|
| --checkdump | 4854 | 0 | 4854 | 0 |
| --llvm | 4854 | 0 | 2904 | 1950 |
| --checkdump --arayuz-dizini | 4854 | 0 | 4854 | 0 |

Ölçülen üç değer dönüş kodu, standart çıktı ve standart hata baytları.
Hata beklenen örnekler de korpusta. `--checkdump` tanı varken de 0 döner.
Arayüz dizini için `test/moduller` kaynaklarından 366 arayüz çift
derleyiciyle üretildi. `--bagimliliklar` çıktısında `zincir.kem` için
arayüz kullanıldığı denetlendi. Bütün girdilerin bir arayüzü yoktur.

16 B126 örneğinde `--check` ile dosya, konum ve tanı sırası da
karşılaştırıldı. Ayrıca aynı dizin kovasına düşen adları olan
16 modülden dört nitelikli çağrı sınandı. Doğru iki çağrıda OK ve
yanlış iki çağrıda T020 ayrıca arandı. Artımlı deneyde yalnız yaprak değişti. Gövde 1'den 2'ye
geçince tam LLVM çıktısı değişti, arayüz ve alıcı birimi sabit kaldı.
Dönüş tipi mantıksala çevrilince T020 satır 2, bayt 26 çıktı. İlk
içeriğe dönünce dört çıktı da eski değerini aldı.

ASan için 1945 IR tanımına `sanitize_address` eklendi. Nesnede hem yükleme
hem yazma kancaları `nm` ile arandı. Çalışma zamanı da ASan ile
derlendi. Artımlı deney, altı grafik N=50 için iki kip ve 368 modül
için üç kip temiz geçti. Ayrıca kabuk ve tahliye eşiği sıfırken
30 modüllü sekiz grafik temiz geçti. İzlenen tüm dosyalarda ASan
çalıştırılmadı.

### C130-001 · Derinlik ve yığın

İlk hız kazanan arşiv kopyasında ARM64, 8 MiB yığın ve 400 modüllü
elmas `--checkdump` ile sinyal 11 verdi. Aynı girdi tabanda OK.
Zincir ve çağrılı zincir bu yığında iki ikiliyi de düşürdü.
64 MiB'de yedi grafik tamamlandı. Zincir tabandaki C126-001 ile
aynı belirtiyi veriyor. Elmastaki ek gerileme adayın kusuru.

Son kopya B126_02'nin iki açık iş yığınını uyarlıyor. Denetimde
çocuklar sonraki kardeşlerden önce, kendi bildirim sırasıyla
ele alınıyor. Kaynak birleştirmede çıkış kaydı üst modülü çocuklardan
sonra yayıyor. Bu çözüm dosya kenarlarında büyük `Ayr` kayıtlarının
çağrı yığınında birlikte kalmasını önlüyor. İç içe ifade veya tip
derinliği için genel bir yığın sınırı sağlamıyor.

`dogrula130.py yığın` önce tabanı 64 MiB yığınla çalıştırır.
Aynı girdiyi 8 MiB ile adaya verir. Altı grafik ve çağrılı zincirde
N=400, `--checkdump` ile `--llvm` kiplerinde dönüş kodu ve iki
çıktı akışı hem -O0 hem LTO için eşleşti. Derin yıldız açılımı ve her türlü modül
çevrimi için aynı sınır ayrıca kanıtlanmadı.

## C7 · Sayım kapısı

`calistir_modulhiz130` geçici bir kopyaya yamayı uygular. Kaynakta
zaten varsa ters uygulamanın mümkün olduğunu sınar. Yeni IR'a yalnız
kopyada sayaç eklenir. Sekiz grafik N=16 ve 64 için hem denetimde hem LLVM üretiminde sınanır.
Denetimde okuma, sözcükleme ve ayrıştırma dosya sayısına, imza hazırlığı modül
sayısına eşit olmalı. Aktarım en çok dosya sayısının iki katı,
yükleme en çok kenar sayısının iki katı olabilir. Adaşlar ve hatalı
dönüş ayrı sınanır. Geçme kararı süreye bağlı değildir.

LLVM üretiminde tabanla tam IR eşitliği, dosya başına bir okuma
ve birleşik metin için birer ek sözcükleme ve ayrıştırma beklenir.

Her bozma, ayrı kopyada yeniden derlenip olumlu kapıyla aynı sınamalara
girdi. Yanlış örnekte düşme, derlenememe veya sessiz geçme başarısızlıktır.

| Devre dışı bırakılan yol | İlk kırılan örnek | Gözlem |
|---|---|---|
| Kaynağı bulma | Zincir 16 | 17 yerine 32 okuma |
| Gövde ağacı | Zincir 16 | 17 yerine 33 ayrıştırma |
| Alıcı kapsamı | Zincir 16 | 136 aktarım |
| Geçişli dalı kesme | Çağrı 16 | 136 aktarım |
| Hazır imza | Yıldız 16 | 17 yerine 33 hazırlık |
| Yıldız ağacı | Yıldız 16 | 18 yerine 19 ayrıştırma |
| LLVM kaynak paylaşımı | Zincir 16 | 17 yerine 33 okuma, aynı IR |
| Adaş kökün ağacı | Adaş | 3 yerine 4 ayrıştırma |
| Tanı geçişinde ağaç | Hatalı dönüş | 5 yerine 6 ayrıştırma |

Son kopyada genişletilmiş kapı 4,95 s sürdü. Ağ ve sanal makine
gerekmedi. Dokuz bozma kısa takımın dışında ayrı olarak çalıştırılır.
