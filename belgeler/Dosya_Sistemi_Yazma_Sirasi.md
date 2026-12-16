# Dosya sistemi yazma sırası

Bir yazma evresi, aygıtın yazma işlemleri ve ardından gelen flush
başarılı olduğunda tamamlanır. Günlük veya dizin güncellemesi, yeni
baytların bağlı dosya olarak görünür hale geldiği noktayı belirler.

## FAT32 ESP

Yedek BPB ve FSInfo konumları doğrulanan FAT32 tanı ESP'si, ayrılmış
8–31 sektörlerindeki mevcut `KGJ1` günlüğünü kullanır. Boş bir günlük
alanı ancak sektörlerin tamamı sıfırsa kullanılabilir. Mevcut günlüğün
bölüm seri numarası ve CRC'si doğrulanır.

1. Kirli durum kalıcılaştırılır. Yeni dosya verisi eski zincirden ayrı
   kümelere yazılır ve flush edilir.
2. Meta veri görüntüleri günlüğe yazılır. Başlık, görüntüler kalıcı
   olduktan sonra etkin olarak yayımlanır.
3. Yeni zincirin FAT sektörleri önce birinci ve sonra ikinci kopyaya
   yazılır. İki kopya flush edildikten sonra dizin girdisi yeni zinciri
   gösterir.
4. Eski zincir serbest bırakılır ve FSInfo sayaçları güncellenir.
   Son flush sonrasında kirli durum ve günlük temizlenir.

Yayımlama sırasında iki FAT kopyası geçici olarak ayrışabilir.
Açılışta etkin başlık varsa önce tüm kayıtların hedefi ve CRC'si
kontrol edilir, sonra meta veri görüntüleri aynı sıra ile yürütülür.
Günlüğün taşması veya doğrulanamayan kirli durum denetim gerektirir.

## ext2 dosya yazımı

Yazma önce dosya içeriğini yeni bloklara aktarır ve flush eder. Yeni
dolaylı adres blokları sonraki evrede flush edilir. Ardından tahsis
bit eşlemi hem eski hem yeni blokları ayrılmış olarak gösterir.
Dosya inode'u yazılır. Yeni bir dizin girdisi varsa inode'dan sonra
ulaşılabilir olur. Son evre eski ayrımları kaldırır ve grup ile
süperblok sayaçlarını günceller.

İşlem sırasında kesinti, ait olduğu dosyadan bağımsız ayrılmış bloklar
ve sayaç farkları bırakabilir. Dalga 49 kâhini dosyanın tamamını konakta
okur, `e2fsck` onarımını imaj kopyasında sınar ve sonrasında aynı dosyayı
yeniden karşılaştırır.

Deney `bash tests/drivers/fs/dalga49_kesinti.sh --dogrula --isci 3` ile
iki derleyicide çalıştırılır. Konuk, bir yazma çağrısı tamamlandığında
durur ve konak QMP `quit` gönderir. Bu model çağrı sınırındaki imajı
ölçer. Sektör içi yırtılma ve fiziksel denetleyici önbelleği için ayrıca
ölçüm gerekir.
