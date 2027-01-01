# İlk günün sonunda bir program yaz

Linux için ilk saat arşivin varsa [paket kılavuzuyla](../tools/kurulum/Kurulum.md) başla.
Kurulumdan sonra aynı terminalde iki dosyalı projeyi çalıştırabilirsin.
Kendi aracını yazmak için [ilk projeni kur, sına ve paylaş](Ilk_Proje.md).

Sabah [ilk programı](../README.md#ilk-program) çalıştır. Sonucu 42'den 21'e
indiren satırı bul. Sonra [akış dersinde](kitap/02-akis.md) döngüyle
sayıları toplamayı öğren. Öğleden sonra [bir paket başlığı oku](kitap/20-c.md).
Kısa bir paket verdiğinde programın çökmeden hatayı bildirdiğini kontrol et.

Akşam aynı programı biraz değiştir. İlk iki baytın verdiği uzunluğa
göre eksik ve fazla baytları say. [Çözümle](kitap/cozumler.md#ders-20-3)
karşılaştır. Yolunda gitmeyen bir şey varsa [hata sözlüğünde](Hata_Sozlugu.md)
ilk tanıyı ara.

Kitapta 22 bölüm ve 66 alıştırma var. [Sözcük listesinde](dil/anahtar.md)
46 anahtar sözcük, sözlükte 235 tanı kodu bulacaksın.
[Çağrı rehberinde](stdlib/Cagrilar.md) 462 genel işlev ve 13 şablon işlevi yer alıyor.

## İlk kez gördüğün terimler

- **Konak** derleyiciyi çalıştırdığın bilgisayardır. **QEMU** başka bir bilgisayarı yazılımla canlandırır.
- **Tohum** ilk derleyiciyi kurmak için depoya konan hazır ara koddur.
- **LLVM** derleyicinin kullandığı araç takımıdır. **IR** kaynak ile makine kodu arasındaki gösterimdir.
- **Clang** bu ara kodu makine koduna dönüştürüp çalışma zamanı ile bağlar.
- **Çalışma zamanı** program çalışırken yazdırma ve bellek ayırma gibi işleri yapan kodu içerir.
- **LSP** düzenleyiciyle dil sunucusunun konuşma biçimidir.
- **VS** Code bir kod düzenleyicisidir. Adındaki iki harf Visual Studio anlamına gelir.
- **US** Amerikan klavye düzenini gösterir. **TR** Türkçe klavyeyi belirtir. Q veya F ilk harf tuşudur.
- **UTF-8** harfleri bir veya daha çok baytla saklar. **ASCII** ilk 128 karakteri numaralandırır.
- **LF** satır sonu için kullanılan 10 numaralı bayttır. **JSON** adlar ve değerlerle veri taşır.
- **CPU** komutları çalıştıran işlemcidir. **ARM64** ve **x86_64** iki farklı işlemci mimarisidir.
- **USB** çevre aygıtları için bir bağlantı standardıdır. **UEFI** bilgisayar açılırken sistemi başlatan yazılıma arayüz sağlar.
- **OK** görev çubuğunda klavye oklarıyla yürütülen işaretçiyi gösterir.
- **DHCP** ağ ayarlarını otomatik dağıtır. **UTC** saat dilimlerinin esas aldığı ortak zamandır.
- **HTML** web sayfasının yapısını belirtir. **HTTP** tarayıcı ile sunucu arasındaki istek ve yanıtları tanımlar.
- **GET** içeriği ister. **HEAD** yalnız başlıkları ister. **PORT** bağlantı noktası numarasını temsil eder.
- **FEN** satranç konumunu metinle gösterir. **LZ** yinelenen parçaları işaretleyerek veriyi sıkıştıran yöntemlerin ortak adıdır.
- **MSYS2** Windows'ta komut satırı araçlarını sağlar. **UCRT64** bu araçlarla derleme yapacağın ortamlardan biridir.
- **Panik** programı durduran hatadır. **Tanı** derleyicinin kaynak hakkında verdiği iletidir.
- **Şerit** bir vektördeki tek değerdir. **Görev** bir işin ayrı yürütülebilen parçasıdır.

## Eski programını gözden geçir

Her bağlantı 29 Aralık'ta onaylanan kararın dil tanımındaki açıklamasına gider.
[Geçiş örnekleri](Surum_Notlari_1.0.md) eski ve yeni yazımları karşılaştırır.

1. [Sayıya atama](dil/KEMGU_Dil_Tanimi_1.0.md#atama-etkisi) · Döngüde sayının kopyasını değiştirirsin. Diziyi güncellemek için indisi kullan.
2. [Genel tip](dil/KEMGU_Dil_Tanimi_1.0.md#alan-ve-islem) · Sınırı olmayan bir tipin alanı veya toplama işleci olduğunu varsayma.
3. [Karakter](dil/KEMGU_Dil_Tanimi_1.0.md#alan-ve-islem) · Küçüklük sınamasından önce karakterleri sayılara çevir.
4. [Kapanış](dil/KEMGU_Dil_Tanimi_1.0.md#kapanis-atama) · Yakalanan ada atama yapmak yerine yeni değeri döndür.
5. [Tamsayı deseni](dil/KEMGU_Dil_Tanimi_1.0.md#tamsayi-kolu) · Kalan değerleri bir adla veya alt çizgiyle karşıla.
6. [Sabit deseni](dil/KEMGU_Dil_Tanimi_1.0.md#desen-sabiti) · Sabitin yalın adı yerine desenin içine değerini yaz.
7. [İki yazıcı](dil/KEMGU_Dil_Tanimi_1.0.md#cift-basvuru) · Değiştirilebilir verdiğin yeri aynı çağrıda ikinci kez verme.
8. [Taşınan bellek](dil/KEMGU_Dil_Tanimi_1.0.md#tahliye-adresi) · Tahliye sonrasında eski ham adresi kullanma.
9. [Tek kullanımlık yapı](dil/KEMGU_Dil_Tanimi_1.0.md#yapi-tuketimi) · Bir alanı tükettikten sonra yapının kendisini de tüket.
10. [Dosya tamponu](dil/KEMGU_Dil_Tanimi_1.0.md#panik-dosya) · Panikten önce başarılı bir boşaltma yap. Fiziksel kalıcılığı ayrıca doğrula.
11. [Tip listesi](dil/KEMGU_Dil_Tanimi_1.0.md#tip-parametre-listesi) · Tip parametresi yoksa boş açılı ayraçları kaldır.
12. [Varyantlar](dil/KEMGU_Dil_Tanimi_1.0.md#varyant-virgulu) · İki varyant arasına virgül koy.
13. [Kurucu](dil/KEMGU_Dil_Tanimi_1.0.md#kurucu-yolu) · Yerleşik seçenek kurucusuna modül yolu ekleme.
14. [Ad seçimi](dil/KEMGU_Dil_Tanimi_1.0.md#ayrilmis-adlar) · Ayrılmış sözcükleri değişken adı olarak kullanma.
15. [Çift başvuru](dil/KEMGU_Dil_Tanimi_1.0.md#cift-alici) · Yöntemi çağırmadan önce dıştaki başvuruyu aç.
16. [Yerel adres](dil/KEMGU_Dil_Tanimi_1.0.md#saklama-olasiligi) · Bir yöntem adresi saklayabiliyorsa yerel adrese bağlı kalma. Değeri geçir.
17. [Büyüyen tip](dil/KEMGU_Dil_Tanimi_1.0.md#buyuyen-tip) · Her adımda kendini yeni bir tipe saran özyinelemeden kaçın.
18. [Hata yükü](dil/KEMGU_Dil_Tanimi_1.0.md#yuk-tipi) · Hata koluna ad verirken sonuç tipinin iki tarafını da belirt.
19. [İzinler](dil/KEMGU_Dil_Tanimi_1.0.md#izin-araligi) · Sabit izin değerini 0 ile 65535 arasında tut.
20. [Gizli değer](dil/KEMGU_Dil_Tanimi_1.0.md#gizli-secim) · Gizli yükü sabitle karşılaştıran desen kullanma.
