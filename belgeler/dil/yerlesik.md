# Yerleşik işlevler

[DT-YER-001](KEMGU_Dil_Tanimi_1.0.md#dt-yer-001)

Normal imzalar ve ayrılmış adlar `selfhost/codegen.kem` içinden okunur.
Öteki işlemlerin tip şemaları ve tüm açıklamalar [anlam tablosunda](../../tools/belge/dil_anlam.tsv) bulunur. T öğe, R kaynak, V `vektör<T,N>`,
H hata tipi, M aynı uzunlukta mantıksal maskedir. Dizi işlemleri uygun başvuruları
da alır. Tamsayı indisleri olağan çağrı genişliğinde gösterilmiştir.
Anahtar sözcük biçimindeki kurucular ve tüketiciler için [DT-TIP-007](KEMGU_Dil_Tanimi_1.0.md#dt-tip-007), [DT-BEL-002](KEMGU_Dil_Tanimi_1.0.md#dt-bel-002) ve [DT-BEL-003](KEMGU_Dil_Tanimi_1.0.md#dt-bel-003).

Bu tabloyu `python3 tools/belge/dil_uret.py --yaz` üretir.

| İmza | Ad türü | Anlam |
|---|---|---|
| `alan(kanal<T>) -> alan<T>` | bağlamsal | Kanalın alıcı ucunu seçer. |
| `arg_al(tam32) -> metin` | normal | İndisle komut satırı argümanını okur. |
| `arg_sayi() -> tam32` | normal | Komut satırı argüman sayısını verir. |
| `bariyer_bekle(BariyerTutamacı) -> boş` | normal | Katılımcıların buluşmasını bekler. |
| `bariyer_olustur(tam32) -> BariyerTutamacı` | normal | Katılımcı sayısıyla bariyer kurar. |
| `bariyer_yok(BariyerTutamacı) -> boş` | normal | Bariyer kaynağını kaldırır; bekleyen varsa panik. |
| `bellek_al(tam64) -> metin` | normal | `güvensiz` blokta istenen bayt sayısı kadar ham alan ayırır. |
| `bellek_kopyala(metin, metin, tam64) -> metin` | normal | `güvensiz` blokta kaynaktan hedefe belirtilen bayt sayısını kopyalar. |
| `bellek_serbest(metin) -> boş` | normal | `güvensiz` blokta ayrılmış ham alanı bırakır. |
| `bir() -> T` | ayrılmış | Beklenen sayısal tipin bir değerini verir. |
| `bölge_al(yetki<Bellek>, tam64) -> *T` | ayrılmış | Bölgede belirtilen sayıda öğe için yer ayırır. |
| `bölge_bu() -> *tam8` | normal | Etkin bölgenin adresini verir. |
| `delege(yetki<R>, tam16) -> yetki<R>` | anahtar | Üst izinlerle sınırlı bir alt yetki verir. |
| `değer(T) -> seçimlik<T>` | anahtar | Dolu seçimlik kurar. |
| `dizi_al(Dizi<T>, tam32) -> T` | ayrılmış | İndisteki öğeyi okur. |
| `dizi_boyut(Dizi<T>) -> tam32` | ayrılmış | Öğe sayısını verir. |
| `dizi_ekle(Dizi<T>, T) -> boş` | ayrılmış | Sona bir öğe ekler. |
| `dizi_kapasite(Dizi<T>) -> tam32` | ayrılmış | Ayrılmış öğe kapasitesini verir. |
| `dizi_kapasite_ayarla(Dizi<T>, tam32) -> boş` | ayrılmış | Kapasite ayırır. |
| `dizi_olustur(tam32) -> Dizi<T>` | ayrılmış | Başlangıç kapasitesiyle boş dizi oluşturur. |
| `dizi_yaz(Dizi<T>, tam32, T) -> boş` | ayrılmış | İndisteki öğeyi değiştirir. |
| `dondur(&değişken T) -> &T` | ayrılmış | Okuma başvurusu verir. |
| `dosya_ac(metin, metin) -> DosyaTutamacı` | normal | Yol ve kipten dosya tutamacı alır. Kip `okuma`, `yazma` (varsa içeriği siler) ya da `ekleme`dir; başka kipte ve açılamayan dosyada tutamaç geçersizdir. |
| `dosya_bayt_oku(DosyaTutamacı) -> tam32` | normal | Tutamaçtan bir bayt okur. |
| `dosya_bayt_yaz(DosyaTutamacı, tam32) -> tam32` | normal | Tutamaca bir bayt yazar. |
| `dosya_boyut(metin) -> tam64` | normal | Dosya boyutunu bayt olarak bildirir; okunamazsa -1 döner. |
| `dosya_dizin_listele(metin) -> metin` | normal | Dizin girdilerini metinde listeler. |
| `dosya_dizin_olustur(metin) -> tam32` | normal | Dizin oluşturma sonucunu verir. |
| `dosya_dizin_sil(metin) -> tam32` | normal | Dizin silme sonucunu verir. |
| `dosya_dizin_var_mi(metin) -> mantıksal` | normal | Dizin varlığını sınar. |
| `dosya_gecerli(DosyaTutamacı) -> mantıksal` | normal | Tutamacın açık bir dosyayı gösterdiğini sınar. |
| `dosya_gecersiz() -> DosyaTutamacı` | normal | Geçersiz dosya tutamacı üretir. |
| `dosya_kapat(DosyaTutamacı) -> boş` | normal | Açık dosyayı kapatır. Hiç açılmamış tutamaçta etkisizdir. Kapatılmış tutamaçta panik olur. |
| `dosya_oku(metin) -> metin` | normal | Yoldaki dosyanın tamamını metin olarak okur; okunamazsa sonuç `metin_gecerli` ile geçersizdir. |
| `dosya_parca_oku(DosyaTutamacı, Dizi<dtam8>, tam32, mantıksal) -> tam32` | normal | Tutamaçtan en çok verilen sayıda baytı dizinin sonuna ekler; NUL sıradan bayttır. Son argüman doğruysa ilk satır sonunda (LF dahil) durur. Eklenen sayıyı verir; hiç bayt yoksa dosya sonunda -1, hatada -2. |
| `dosya_parca_yaz(DosyaTutamacı, Dizi<dtam8>, tam32, tam32) -> tam32` | normal | Dizinin baş ve boy ile verilen aralığını yazar. Yazılan bayt sayısını verir; hatada ve dizinin dışına taşan aralıkta -1. |
| `dosya_sil(metin) -> tam32` | normal | Dosyayı silme sonucunu verir. |
| `dosya_var_mi(metin) -> mantıksal` | normal | Yoldaki dosyanın var ve okunabilir olduğunu sınar; okuma izni yoksa yanlıştır. |
| `dosya_yaz(DosyaTutamacı, metin) -> tam32` | normal | Tutamaca metin yazıp bayt sayısını döner; boş metin tamponu boşaltır, önceki yazmalardan biri başarısızsa -1 döner. |
| `dosya_yeniden_adlandir(metin, metin) -> tam32` | normal | Eski yolu yeni ada taşır. |
| `geri_al(yetki<R>) -> boş` | anahtar | Yetkiyi iptal edip tüketir. |
| `gönderen(kanal<T>) -> gönderen<T>` | bağlamsal | Kanalın gönderici ucunu seçer. |
| `görev_başlat(işlev() -> T) -> sonuç<görev<T>, metin>` | ayrılmış | İşi başlatır veya hata verir. |
| `görev_birleştir(görev<T>) -> T` | ayrılmış | Sonucu bekler. |
| `hata(H) -> sonuç<T,H>` | anahtar | Başarısız sonuç kurar. |
| `hiç : seçimlik<T>` | anahtar | Boş seçimlik değeridir. |
| `ifşa(sabitsüre<T>) -> T` | ayrılmış | Etiketi açıkça kaldırır. |
| `kanal_al(kanal<T>) -> T` | ayrılmış | Kuyruğun başından alır. Alıcı ucu da kabul edilir. |
| `kanal_gönder(kanal<T>, T) -> boş` | ayrılmış | Kuyruğa koyar. Gönderici ucu da kabul edilir. |
| `kanal_oluştur(tam32) -> kanal<T>` | ayrılmış | Kapasite ile kanal kurar; 0 ya da eksi kapasite 16 öğe demektir. Dolu kanala gönderen, boş kanaldan alan bekler. |
| `kesirli_metin(kesirli64) -> metin` | normal | Kesirli değeri metne çevirir. |
| `kilit_al(KilitTutamacı) -> boş` | normal | Kilidi edinene dek bekler. |
| `kilit_birak(KilitTutamacı) -> boş` | normal | Tutulan kilidi bırakır. |
| `kilit_olustur() -> KilitTutamacı` | normal | Yeni kilit tutamacı verir. |
| `kilit_yok(KilitTutamacı) -> boş` | normal | Kilit kaynağını kaldırır; tutulan kilitte panik. |
| `kod_gecerli(tam32) -> mantıksal` | normal | Kod noktasının metinde gösterilebilirliğini sınar. |
| `kod_metin(tam32) -> metin` | normal | Kod noktasını UTF-8 metne çevirir. |
| `metin_baslar(metin, metin) -> mantıksal` | normal | Öneki sınar. |
| `metin_bayt(metin, tam32) -> tam8` | normal | Sıfır tabanlı konumdaki işaretli baytı okur. |
| `metin_baytlardan(Dizi<tam8>, tam32, tam32) -> metin` | normal | Dizinin başlangıç ve uzunlukla verilen diliminden metin kurar. |
| `metin_baytlari(metin) -> Dizi<tam8>` | normal | Metni bayt dizisine kopyalar. |
| `metin_birlestir(metin, metin) -> metin` | normal | İkinci metni birincinin sonuna ekleyerek yeni metin üretir. |
| `metin_biter(metin, metin) -> mantıksal` | normal | Soneki sınar. |
| `metin_buyuk(metin) -> metin` | normal | Türkçe harfleri de gözeterek büyük harfe çevirir. |
| `metin_buyuk_ascii(metin) -> metin` | normal | Yalnız ASCII küçük harflerini büyütür. |
| `metin_buyuk_tr(metin) -> metin` | normal | Türkçe büyük harf dönüşümünü açıkça seçer. |
| `metin_esit(metin, metin) -> mantıksal` | normal | İçerikleri karşılaştırır. |
| `metin_gecerli(metin) -> mantıksal` | normal | Okunamayan dosya, dizin ya da soketten gelen metni boş metinden ayırır. |
| `metin_icerir(metin, metin) -> mantıksal` | normal | Alt metin varlığını sınar. |
| `metin_kes(metin, tam32, tam32) -> metin` | normal | Başlangıç ve uzunlukla bir bayt dilimi seçer; eksi başlangıç 0, eksi uzunluk metnin kalanıdır. |
| `metin_kesirli(metin) -> kesirli64` | normal | Metni kesirli sayı olarak ayrıştırır. |
| `metin_kesirli_gecerli(metin) -> mantıksal` | normal | Metnin sonlu bir `kesirli64` olduğunu sınar. |
| `metin_kirp(metin) -> metin` | normal | Baştaki ve sondaki boşlukları kırpar. |
| `metin_kucuk(metin) -> metin` | normal | Türkçe harfleri de gözeterek küçük harfe çevirir. |
| `metin_kucuk_ascii(metin) -> metin` | normal | Yalnız ASCII büyük harflerini küçültür. |
| `metin_kucuk_tr(metin) -> metin` | normal | Türkçe küçük harf dönüşümünü açıkça seçer. |
| `metin_tam(metin) -> tam64` | normal | Metni tamsayı olarak ayrıştırır; geçersiz metinde 0 döner. |
| `metin_tam_gecerli(metin) -> mantıksal` | normal | Metnin `tam64`e sığan bir tamsayı olduğunu sınar. |
| `metin_uzunluk(metin) -> tam32` | normal | İlk NUL öncesindeki bayt sayısını verir. |
| `metin_yer_degistir(metin, metin, metin) -> metin` | normal | Aranan alt metnin yerine verilen metni koyar. |
| `mmio_oku16(yetki<MMIO>, tam64) -> tam16` | ayrılmış | Adresten 16 bit okur. |
| `mmio_oku32(yetki<MMIO>, tam64) -> tam32` | ayrılmış | Adresten 32 bit okur. |
| `mmio_oku64(yetki<MMIO>, tam64) -> tam64` | ayrılmış | Adresten 64 bit okur. |
| `mmio_yaz16(yetki<MMIO>, tam64, tam16) -> boş` | ayrılmış | Adrese 16 bit yazar. |
| `mmio_yaz32(yetki<MMIO>, tam64, tam32) -> boş` | ayrılmış | Adrese 32 bit yazar. |
| `mmio_yaz64(yetki<MMIO>, tam64, tam64) -> boş` | ayrılmış | Adrese 64 bit yazar. |
| `oku_karakter() -> karakter` | normal | Girdiden bir karakter okur. |
| `ondalik_bicimle(metin) -> metin` | normal | Ondalık yazımı biçimlendirir. |
| `os_rastgele() -> dtam64` | normal | Konak rastgelelik kaynağından bir sözcük alır. |
| `otp_anahtar_uret(metin, tam32) -> tam32` | normal | Anahtar dosyası üretme işleminin durumunu verir. |
| `otp_xor_uygula(metin, metin, metin) -> tam32` | normal | Dosya dönüşümünün durumunu verir. |
| `sabitsüre_olustur(T) -> sabitsüre<T>` | ayrılmış | Sabit süre etiketini ekler. |
| `semafor_al(SemaforTutamacı) -> boş` | normal | Bir izin bekler ve alır. |
| `semafor_birak(SemaforTutamacı) -> boş` | normal | Bir izin ekler. |
| `semafor_olustur(tam32) -> SemaforTutamacı` | normal | Başlangıç sayacıyla semafor kurar. |
| `semafor_yok(SemaforTutamacı) -> boş` | normal | Semafor kaynağını kaldırır; bekleyen varsa panik. |
| `soket_al(SoketTutamacı, tam32) -> metin` | normal | Verilen sınır içinde veri okur. |
| `soket_baglan(yetki<Soket>, metin, tam32) -> SoketTutamacı` | ayrılmış | Bağlantı tutamacı verir. |
| `soket_gecerli(SoketTutamacı) -> mantıksal` | normal | Tutamacın açık bir bağlantıyı gösterdiğini sınar. |
| `soket_gonder(SoketTutamacı, metin) -> tam32` | normal | Tutamaç üzerinden metin gönderir. |
| `soket_kapat(SoketTutamacı) -> tam32` | normal | Bağlantıyı kapatır ve sonucu verir. |
| `soket_zaman_asimi(SoketTutamacı, tam32) -> tam32` | normal | Tutamaç için bekleme süresini ayarlar. |
| `soket_zaman_asti() -> mantıksal` | normal | Son işlemin zaman aşımını sınar. |
| `sıfır() -> T` | ayrılmış | Beklenen sayısal tipin sıfır değerini verir. |
| `tam_metin(tam64) -> metin` | normal | Tamsayıyı ondalık metne çevirir. |
| `tamam(T) -> sonuç<T,H>` | anahtar | Başarılı sonuç kurar. |
| `tekkez_olustur(T) -> tekkez<T>` | ayrılmış | Değeri lineer sarıcıya alır. |
| `vektor_alt(vektör<T,N>) -> vektör<T,N/2>` | bağlamsal | Baştaki N/2 şeridi verir. N en az 4 olmalıdır. |
| `vektor_birlestir(V, V) -> vektör<T,2N>` | bağlamsal | Önce birinci, sonra ikinci vektörün şeritlerini sıralar. Sonuç en çok 64 şeritlidir. |
| `vektor_bit_say(M) -> tam32` | bağlamsal | Doğru şeritleri sayar. |
| `vektor_buyuk(V, V) -> M` | ayrılmış | Şeritlerde büyüklüğü sınar. |
| `vektor_doldur(T) -> V` | ayrılmış | Her şeride aynı değeri yazar. Şerit sayısı ve tipi hedeften gelir; yazılı hedef yoksa 4 şerit ve değerin kendi tipidir. |
| `vektor_eleman(V, tam32) -> T` | ayrılmış | Seçilen şeridi verir. |
| `vektor_eleman_yerlestir(V, tam32, T) -> V` | ayrılmış | Seçilen şeridi değiştirilmiş kopyayı verir. |
| `vektor_esit(V, V) -> M` | ayrılmış | Şeritlerde eşitliği sınar. |
| `vektor_karistir(V, i0, …) -> V` | bağlamsal | Şeritleri verilen sırayla dizer. N tane tamsayı literali ister; her biri 0 ile N−1 arasındadır ve yinelenebilir. |
| `vektor_kucuk(V, V) -> M` | ayrılmış | Şeritlerde küçüklüğü sınar. |
| `vektor_maske(M) -> dtam64` | bağlamsal | Doğru şeritleri bit olarak verir; şerit i doğruysa bit i 1 olur. |
| `vektor_max(V) -> T` | ayrılmış | En büyük şeridi verir. |
| `vektor_min(V) -> T` | ayrılmış | En küçük şeridi verir. |
| `vektor_sakla(&değişken Dizi<T>, tam32, V) -> boş` | ayrılmış | Şeritleri verilen indisten başlayarak diziye yazar. İlk argüman olarak yazılabilir `Dizi<T>` de geçer. |
| `vektor_sec(M, V, V) -> V` | ayrılmış | Maskeye göre her şerit için iki seçenekten birini alır. |
| `vektor_tablo(vektör<dtam8,16>, vektör<dtam8,16>) -> vektör<dtam8,16>` | bağlamsal | İkinci vektördeki her indisin birinci vektördeki değerini verir. 15 üstü indiste sonuç 0 olur. |
| `vektor_topla(V) -> T` | ayrılmış | Şeritleri toplar. |
| `vektor_ust(vektör<T,N>) -> vektör<T,N/2>` | bağlamsal | Sondaki N/2 şeridi verir. N en az 4 olmalıdır. |
| `vektor_ve_azalt(M) -> mantıksal` | ayrılmış | Tüm şeritler doğruysa doğru verir. |
| `vektor_veya_azalt(M) -> mantıksal` | ayrılmış | En az bir şerit doğruysa doğru verir. |
| `vektor_yukle(Dizi<T>, tam32) -> V` | ayrılmış | Verilen indisten başlayan elemanları okur; şerit sayısı bağlamdan gelir. |
| `yaz_bayt(tam32) -> boş` | normal | Bir bayt yazar. |
| `yaz_karakter(karakter) -> boş` | normal | Karakteri satır sonu eklemeden yazar. |
| `yaz_onaltilik(dtam64) -> boş` | normal | On altı tabanında satır sonu eklemeden yazar. |
| `yaz_tam(tam32) -> boş` | normal | İşaretli sayıyı satır sonu eklemeden yazar. |
| `yaz_tam64(tam64) -> boş` | normal | Geniş işaretli sayıyı satır sonu eklemeden yazar. |
| `yazdir(metin) -> tam32` | normal | Metni yazıp çağrının sayısal sonucunu verir. |
| `yazdir_hata(metin) -> boş` | normal | Standart hata akışına yazar. |
| `yazdir_isaretsiz_tam(dtam32) -> boş` | normal | İşaretsiz sayıyı satır sonuyla yazar. |
| `yazdir_isaretsiz_tam64(dtam64) -> boş` | normal | Geniş işaretsiz sayıyı satır sonuyla yazar. |
| `yazdir_karakter(karakter) -> boş` | normal | Karakteri satır sonuyla yazar. |
| `yazdir_metin(metin) -> boş` | normal | Metni satır sonuyla yazar. |
| `yazdir_onaltilik(dtam64) -> boş` | normal | On altı tabanında satır sonuyla yazar. |
| `yazdir_satir() -> boş` | normal | Satır sonu yazar. |
| `yazdir_tam(tam32) -> boş` | normal | İşaretli sayıyı satır sonuyla yazar. |
| `yazdir_tam64(tam64) -> boş` | normal | Geniş işaretli sayıyı satır sonuyla yazar. |
| `yetki_olustur(tam16, tam16) -> yetki<R>` | ayrılmış | Kaynak türü ve izin bitleriyle yetki oluşturur. |
