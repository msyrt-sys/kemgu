# Tanı kodları dizini

`tools/belge/tani_nedenleri.tsv` ve derleyicinin iletilerinden `tools/belge/tani_dizini.py` ile üretilir.
Bir kod birden fazla denetimde kullanılabilir. `%s` gibi alanları derleyici doldurur.
Son sütundaki çizgi, kodun henüz bir derste geçmediğini gösterir.

| Kod | Nedenler | Kitapta geçtiği yer |
|---|---|---|
| AS001 | <code>Satır içi komutun mimarisi hedefle uyuşmuyor. Mimari etiketini veya --mimari seçimini düzeltin.</code> | — |
| AS002 | <code>Girdi veya çıktı bir yetki ya da tekkez değeri içeriyor. Komutta yalnız kopyalanabilen bir tip kullanın.</code><br><code>Komut bu tipte bir değer alamaz. Kopyalanabilen basit bir değer kullanın.</code><br><code>Satır içi komut lineer değer taşıyamaz. Kopyalanabilen bir değer kullanın.</code> | — |
| BL001 | <code>Bölgeden alınacak öğenin tipi belirsiz. Hedefi *tam32 gibi bir işaretçi tipiyle bildirin.</code> | — |
| BL002 | <code>Bölge için argüman sayısı yanlış. bölge_al çağrısına bellek yetkisi ve öğe sayısı verin.</code><br><code>Bölge için bellek yetkisi eksik. İlk argümana yetki&lt;Bellek&gt; verin.</code><br><code>Bölgedeki öğe sayısı tamsayı değil. İkinci argümana tamsayı verin.</code> | — |
| CP004 | <code>Devir eldeki izinleri aşıyor. Yalnız sahip olduğunuz izinleri devredin.</code><br><code>Devredilecek değer yetki değil. İlk argümana yetki&lt;R&gt; verin.</code><br><code>Geri alma işleminde argüman sayısı yanlış. Tek bir yetki verin.</code><br><code>Geri alınacak değer yetki değil. geri_al çağrısına yetki&lt;R&gt; verin.</code><br><code>Kaynak türü eksik veya tanınmıyor. Dosya, Soket, Bellek, Donanim, MMIO veya OTP_Anahtar adını denetleyin.</code><br><code>Kaynak türü sabit bir sayı değil. Tür numarasını doğrudan yazın.</code><br><code>Kaynak türü tanınmıyor. 1 ile 6 arasında geçerli bir tür numarası yazın.</code><br><code>Yetki devrinde argüman sayısı yanlış. 'delege' çağrısına yetki ve izin verin.</code><br><code>Yetki için argüman sayısı yanlış. Kaynak ve izin değerlerini birlikte verin.</code><br><code>İzin değeri 16 bite sığmıyor. En çok 65535 olan bir değer verin.</code><br><code>İzin değeri tamsayı değil. İzinler için tamsayı kullanın.</code> | [08-yetki](08-yetki.md) |
| CP005 | <code>Desen varyantın lineer yükünü atıyor. Yükü parantez içinde bir ada bağlayıp tüketin.</code><br><code>Dosya kapatılmış. İşlemi dosyayı kapatmadan önce yapın.</code><br><code>Kilit yok edilmiş. Kilidi yok etmeden önce kullanın.</code><br><code>Soket kapatılmış. İşlemi soketi kapatmadan önce yapın.</code><br><code>Tüketilmiş yetki ödünç alınamaz. İşlemi yetkiyi tüketmeden önce yapın.</code><br><code>Yetki daha önce tüketildi. Taşımadan önce kullanın ve yalnız bir kez tüketin.</code><br><code>Yetki kapsam sonunda tüketilmedi. Yetkiyi devredin veya bırakın.</code><br><code>Yetki kullanılmadan atılıyor. Yetkiyi bir ada bağlayıp tüketin.</code><br><code>Yetkiye başvuru alınamaz. Yetkiyi doğrudan ödünç alan bir işlem kullanın.</code> | [05-tekkez](05-tekkez.md), [08-yetki](08-yetki.md), [15-hatalar](15-hatalar.md) |
| CP006 | <code>Ödünç yetki burada saklanabilir veya tüketilebilir. Yetkiyi yalnız ödünç alan bir işleme verin.</code> | — |
| CT001 | <code>Döngü sayısı gizli bir değere bağlı. Açık bir yineleme sınırı kullanın.</code><br><code>Eşleşme kolu gizli bir değere bağlı. Kol seçimini açık bir değerle yapın.</code><br><code>Gizli değer bir işlemin çalışıp çalışmayacağını belirliyor. Yan etkili işlemi koşuldan çıkarın.</code><br><code>Gizli değer sabit bir desenle sınanamaz. Gizli değerden bağımsız bir desen kullanın.</code><br><code>Koşul gizli bir değere bağlı. Dallanmayı açık bir değere dayandırın.</code> | [08-yetki](08-yetki.md) |
| CT002 | <code>İndis gizli bir değere bağlı. Belleğe erişirken gizli veriden bağımsız bir indis kullanın.</code> | — |
| CT003 | <code>Gizli değer açık tipe geçemez. Hedefin tipinde sabitsüre etiketini koruyun.</code> | [15-hatalar](15-hatalar.md) |
| CT004 | <code>Gizli değerle bölme veya kalan işlemi süreyi değiştirebilir. Sabit süreli bir işlem seçin.</code> | — |
| CT005 | <code>sabitsüre_olustur için argüman sayısı yanlış. Tek bir değer verin.</code> | — |
| CT006 | <code>Bu tip sabit süreli işleme uygun değil. İç tip olarak bir tamsayı seçin.</code><br><code>Oluşturucu bu tipi saramıyor. Metin, kesirli sayı veya yapı yerine sabit süreye uygun tip kullanın.</code><br><code>İç içe sabitsüre kullanılamaz. Tek bir sabitsüre katmanı bırakın.</code> | — |
| CT007 | <code>'ifşa' gizli bir değer bekliyor. Yalnız açıklanmasına izin verilen sabitsüre değerini verin.</code><br><code>'ifşa' için argüman sayısı yanlış. Tek bir gizli değer verin.</code> | — |
| CT008 | <code>Kaydırma miktarı gizli bir değere bağlı. Açık bir kaydırma miktarı kullanın.</code> | — |
| DRF001 | <code>Görev başlatmada argüman sayısı yanlış. Yalnız bir işlev verin.</code><br><code>Görev için işlev bekleniyor. Parametresiz bir işlev veya kapanış verin.</code><br><code>Görev kapanışı parametre alıyor. Parametresiz bir kapanış kullanın.</code><br><code>Görevin sonucu bu tipte taşınamaz. Tamsayı gibi taşınabilir bir değer döndürün.</code> | — |
| DRF002 | <code>Birleştirilecek değer görev değil. görev_birleştir çağrısına görev&lt;T&gt; verin.</code><br><code>Birleştirmede argüman sayısı yanlış. Tek bir görev verin.</code> | — |
| DRF003 | <code>Gönderilen değer kanalın tipine uymuyor. Kanalın öğe tipinde bir değer verin.</code><br><code>Gönderme hedefi kanal değil. Bir kanal veya gönderen ucu kullanın.</code><br><code>Gönderme işleminde argüman sayısı yanlış. Kanalı ve gönderilecek değeri verin.</code> | — |
| DRF004 | <code>Alma işleminde argüman sayısı yanlış. Tek bir kanal veya alan ucu verin.</code><br><code>Alma kaynağı kanal değil. Bir kanal veya alan ucu kullanın.</code> | — |
| DRF005 | <code>Dondurma işleminde argüman sayısı yanlış. Tek bir değiştirilebilir başvuru verin.</code><br><code>Dondurulacak değer değiştirilebilir başvuru değil. 'dondur' çağrısına &amp;değişken T verin.</code> | — |
| DRF006 | <code>Bu öğe tipi kanalla taşınamaz. Kanal için tam32 gibi bir tip seçin.</code><br><code>Kanal kapasitesi tamsayı değil. Kapasiteyi tam32 olarak verin.</code><br><code>Kanal oluşturmada argüman sayısı yanlış. Yalnız kapasiteyi verin.</code><br><code>Kanalın öğe tipi belirsiz. Değişkeni kanal&lt;tam32&gt; gibi bir tiple bildirin.</code> | — |
| DRF007 | <code>Alan ucundan gönderim yapılamaz. Gönderen ucunu veya kanalı kullanın.</code><br><code>Gönderen ucundan veri alınamaz. Alan ucunu veya kanalı kullanın.</code> | [07-gorev](07-gorev.md) |
| DRF008 | <code>Göreve veya kanala başvuru aktarılamaz. Başvuru yerine değeri taşıyın.</code><br><code>Kanal öğesi başvuru taşıyor. Başvurunun gösterdiği değeri kanala aktarın.</code> | [07-gorev](07-gorev.md) |
| E001 | <code>Dönüşüm tekkez&lt;T&gt; üretemez. Değeri tekkez_olustur ile sarın.</code> | — |
| E002 | <code>Dönüşüm bu tipler arasında tanımsız. 'olarak' ile sayı veya karakter tipleri kullanın.</code> | [08-yetki](08-yetki.md) |
| E003 | <code>Dönüşüm tekkez&lt;T&gt; içindeki değeri çıkaramaz. Önce 'kullan' ile değeri alın.</code> | — |
| E004 | <code>Kesirli değeri daraltmak hassasiyet kaybına yol açabilir. kesirli64 tipini koruyun.</code><br><code>Tamsayıyı daraltmak hassasiyet kaybına yol açabilir. Daha geniş bir hedef tip seçin.</code> | [01-baslangic](01-baslangic.md), [08-yetki](08-yetki.md) |
| E010 | <code>Küresel değişkene doğrudan erişilemez. Erişimi denetlenmiş bir güvensiz blokla sınırlayın.</code> | — |
| E011 | <code>Küresel değişkenin tipi uygun değil. Basit bir değer veya ham işaretçi kullanın.</code> | — |
| E012 | <code>Küresel değişkenin ilk değeri sabit değil. Değeri doğrudan yazın.</code><br><code>Sabit kendi değerine bağlı. Tanımlar arasındaki döngüyü kaldırın.</code><br><code>Sabitin değeri hesaplanamadı. İşlev çağrısını veya döngüsel bağımlılığı kaldırın.</code><br><code>Sabitin değerinde işlev çağrısı var. Çağrı yerine sabit bir ifade yazın.</code> | — |
| E013 | <code>Çıplak işlev bu işlevi çağıramaz. Yalnız çıplak veya dışarıda tanımlı işlevleri çağırın.</code> | — |
| G001 | <code>Ham bellek işlemi güvenli kapsamda kullanılamaz. Bellek erişimini denetlenmiş bir güvensiz blokla sınırlayın.</code><br><code>İşaretçiden okuma veya indisle erişim güvenli kapsamda yapılamaz. İşaretçinin geçerliliğini denetleyin.</code> | [04-bellek](04-bellek.md) |
| G002 | <code>Satır içi komut güvenli kapsamda kullanılamaz. Komutu denetlenmiş bir güvensiz blokla sınırlayın.</code> | — |
| G003 | <code>Yığındaki dizi Dizi&lt;T&gt; olarak geçirilemez. Diziyi açık bir Dizi&lt;T&gt; tip belirtimiyle tanımlayın.</code> | [04-bellek](04-bellek.md) |
| G004 | <code>İşlev veya kapanış değişkenine yeniden değer atanamaz. Yeni değer için ayrı bir değişken tanımlayın.</code> | [02-akis](02-akis.md) |
| G005 | <code>İşaretçi yakalayan kapanış kapsam dışına çıkamaz. İşaret edilen değeri parametre olarak verin.</code> | — |
| G006 | <code>Başvuru dönüş değeri ya da saklanan veri içinde kalıyor. Yaşam süresi yeterli bir değer seçin.</code><br><code>Yerel değişkenin adresi kapsam dışına çıkamaz. Adres yerine değeri kopyalayın.</code><br><code>Çağrılan işlev kendi yerelinin adresini '%s' kabına koyabilir. Başvuru saklamayan bir tip kullanın.</code> | [04-bellek](04-bellek.md), [11-generic](11-generic.md), [15-hatalar](15-hatalar.md) |
| G42 | <code>Tip parametreli uygulamada yöntem kendi tip parametresini alamaz. Tip parametresini uygulamada tanımlayın.</code> | — |
| L001 | <code>Devralınan yöntem lineer 'kendin' değerini bir kez tüketmiyor. Yöntemi bu uygulamada yazın.</code><br><code>Kapsam sonunda kaynak açık kaldı. Çıkmadan önce kaynağı kapatın.</code><br><code>Kapsam sonunda kilit tutuluyor. Çıkmadan önce kilidi bırakın.</code><br><code>Lineer değer kapsam sonunda tüketilmedi. Kapsamdan çıkmadan değeri bir kez tüketin.</code><br><code>Lineer yapının alanı tüketildi, yapı tüketilmedi. Yapıyı desenle açın ya da 'imha' edin.</code><br><code>Üretilen değer tüketilmeden atılıyor. Sonucu bir ada bağlayın veya eşleşme ile tüketin.</code> | [05-tekkez](05-tekkez.md), [15-hatalar](15-hatalar.md) |
| L002 | <code>Alan veya ait olduğu yapı zaten tüketildi. Alanı taşımadan önce kullanın.</code><br><code>Kaynak zaten kapalı. İkinci kapatma çağrısını kaldırın.</code><br><code>Kilit tutulmuyor. Yalnız aldığınız kilidi bırakın.</code><br><code>Kilit zaten tutuluyor. Yeniden almadan önce bırakın.</code><br><code>Taşınmış değer yeniden kullanıldı. Son kullanımdan sonra taşıyın.</code><br><code>Yapının bir alanı taşınmış. Yapının tamamını yeniden kullanmayın.</code> | [05-tekkez](05-tekkez.md), [07-gorev](07-gorev.md), [15-hatalar](15-hatalar.md) |
| L004 | <code>Lineer değerden değiştirilebilir başvuru alınamaz. Sahipliği doğrudan taşıyın.</code><br><code>Lineer değere başvuru alınamaz. Değeri doğrudan taşıyın.</code> | — |
| L005 | <code>Döngü dışındaki değer birden çok kez tüketilebilir. Her tur için ayrı bir değer kullanın.</code><br><code>Eşleşmenin kolları farklı değerler tüketiyor. Bütün kollarda aynı lineer değerleri tüketin.</code><br><code>Lineer değer her dalda aynı biçimde tüketilmiyor. Her çıkış yolunda tam bir kez tüketin.</code> | [05-tekkez](05-tekkez.md) |
| L007 | <code>'imha' lineer değer gerektiriyor. Sıradan bir değer için çağrıyı kaldırın.</code><br><code>'kullan' lineer yapıyı açamaz. Yapının lineer alanlarını ayrı ayrı tüketin.</code><br><code>İşlem lineer bir değer bekliyor. Tüketme işlemini sıradan değerden kaldırın.</code> | [05-tekkez](05-tekkez.md) |
| L008 | <code>tekkez_olustur için argüman sayısı yanlış. Tek bir değer verin.</code> | — |
| L009 | <code>Karakter boş. Tek tırnakların arasına bir karakter yazın.</code> | — |
| L010 | <code>Tek tırnak içinde birden çok karakter var. Metin için çift tırnak kullanın.</code> | — |
| L011 | <code>Ham metnin başlangıcı geçersiz. r ve varsa # işaretlerinden sonra çift tırnak koyun.</code> | — |
| L012 | <code>Blok yorumu kapanmadı. Yorumun sonuna '*/' koyun.</code> | — |
| L013 | <code>Beklenmeyen karakter. Bu işareti kaldırın veya değiştirin.</code><br><code>Kaynakta geçersiz bayt var. NUL karakterini kaldırın ve dosyayı UTF-8 olarak kaydedin.</code> | [02-akis](02-akis.md) |
| L014 | <code>Metin kapanmadı. Satır bitmeden çift tırnak koyun.</code> | — |
| L015 | <code>Ham metin kapanmadı. Çift tırnaktan sonra baştaki kadar # koyun.</code> | — |
| LC001 | <code>Kapanış lineer bir değer tüketiyor. Kapanışı yalnız bir kez çağrılacağı yerde kullanın.</code> | — |
| LR002 | <code>Bu alana lineer değer yerleştirilemez. Değeri ayrı bir değişkende tutun.</code><br><code>Dizi öğesi lineer olamaz. Her değeri ayrı bir adla yönetin.</code><br><code>Geçici yapının lineer alanına erişilemiyor. Önce yapıyı bir ada bağlayın.</code><br><code>Lineer değer burada saklanamaz. Değeri ayrı bir ada bağlayıp bir kez tüketin.</code><br><code>Tip argümanı lineer değer içeriyor. Değeri ayrı tutup doğrudan tüketin.</code> | [05-tekkez](05-tekkez.md) |
| M001 | <code>Eşleşme her sayıyı karşılamıyor. Sona '_' kolu ekleyin.</code><br><code>Eşleşmede eksik varyant var. Kalan varyantlar için kol ekleyin.</code> | [02-akis](02-akis.md) |
| M002 | <code>Varyant bu çeşitte yok. Çeşit tanımındaki bir varyant adını kullanın.</code> | — |
| M003 | <code>Desendeki öğe sayısı varyant yüküne uymuyor. Her öğe için bir desen yazın.</code><br><code>Varyant yükündeki değer sayısı yanlış. Her yük tipi için bir değer yazın.</code><br><code>Yapıcı deseni tek bir öğe bekliyor. Paranteze bir desen yazın.</code> | [03-veri](03-veri.md) |
| M004 | <code>Varyant yükünün tipi yanlış. Çeşitte belirtilen tipte bir değer verin.</code> | — |
| MM001 | <code>Aygıt çağrısında argüman sayısı yanlış. Okuma için yetki ve adres, yazma için ayrıca değer verin.</code><br><code>Soket çağrısında argüman sayısı yanlış. Yetki, adres ve bağlantı noktası verin.</code><br><code>mmio_oku16, mmio_oku32 ve mmio_oku64 iki değer bekler. Yetki ve adres verin.</code><br><code>mmio_yaz16, mmio_yaz32 ve mmio_yaz64 üç değer bekler. Yetki, adres ve değer verin.</code> | — |
| MM002 | <code>Aygıt belleği yetkisi eksik. İlk argümana yetki&lt;MMIO&gt; verin.</code><br><code>Soket yetkisi eksik. İlk argümana yetki&lt;Soket&gt; verin.</code> | — |
| MM003 | <code>Aygıt adresi tamsayı değil. İkinci argümana tamsayı verin.</code><br><code>Bağlantı noktası tamsayı değil. Üçüncü argümana tamsayı verin.</code><br><code>Soket adresi metin değil. Adresi çift tırnak içinde yazın.</code><br><code>Yazılacak değer aygıta uymuyor. Yazma genişliğine uygun bir tamsayı verin.</code> | — |
| P000 | <code>Sözdizimi geçersiz. Deyimin yazımını ve ayraçlarını denetleyin.</code> | — |
| P001 | <code>Burada bir tanım bekleniyor. Deyimleri bir işlevin içine taşıyın.</code> | — |
| P010 | <code>Burada bir ifade bekleniyor. Eksik değeri veya işleci denetleyin.</code><br><code>Tip yazımı değer yerine kullanılmış. Yapı değerini adı ve süslü ayraçlarla kurun.</code> | — |
| P011 | <code>Tip eksik. Buraya tam32 gibi bir tip yazın.</code> | — |
| P012 | <code>Parametre yerine ayrılmış sözcük kullanılmış. Başka bir ad seçin.</code><br><code>Parametrenin adı eksik. Tipten önce bir ad yazın.</code> | — |
| P013 | <code>Parametrenin tipi ayrılmamış. Ad ile tip arasına ':' koyun.</code> | — |
| P014 | <code>İşlevin adı eksik. 'işlev' sözcüğünden sonra bir ad yazın.</code> | — |
| P015 | <code>İşlevin parametre listesi başlamadı. İşlev adından sonra '(' koyun.</code> | — |
| P016 | <code>İşlevin parametre listesi kapanmadı. Son parametreden sonra ')' koyun.</code> | — |
| P017 | <code>İşlevin gövdesi başlamadı. İmzadan sonra '{' koyun.</code> | — |
| P018 | <code>Niteleyiciden sonra işlev eksik. 'gerçekzamanlı' veya 'çıplak' sonrasına 'işlev' yazın.</code><br><code>Yapı alanının adı eksik. Tipten önce alan adını yazın.</code> | — |
| P019 | <code>Alanın tipi ayrılmamış. Alan adı ile tip arasına ':' koyun.</code> | — |
| P020 | <code>Alan bildirimi bitmedi. Alan tipinden sonra ';' koyun.</code> | — |
| P021 | <code>Yapının adı eksik. 'yapı' sözcüğünden sonra bir ad yazın.</code> | — |
| P022 | <code>Yapı gövdesi başlamadı. Başına '{' koyun.</code> | — |
| P023 | <code>Yapı gövdesi kapanmadı. Sonuna '}' koyun.</code> | — |
| P024 | <code>Tip parametre listesi boş. '&lt;&gt;' işaretini kaldırın ya da içine T gibi bir ad yazın.</code><br><code>Tip parametresinin adı eksik. Listeye T gibi bir ad yazın.</code> | — |
| P025 | <code>Tip parametreleri kapanmadı. Listeyi '&gt;' ile bitirin.</code> | — |
| P030 | <code>Sabitin adı eksik. 'sabit' sözcüğünden sonra bir ad yazın.</code> | — |
| P031 | <code>Sabitin tipi ayrılmamış. Ad ile tip arasına ':' koyun.</code> | — |
| P032 | <code>Sabitin değeri ayrılmamış. Değerden önce '=' koyun.</code> | — |
| P033 | <code>Sabit bildirimi bitmedi. Sonuna ';' koyun.</code> | — |
| P034 | <code>Küresel bildirim eksik. 'küresel' sözcüğünden sonra 'değişken' yazın.</code> | — |
| P035 | <code>Küresel değişkenin adı eksik. 'değişken' sözcüğünden sonra bir ad yazın.</code> | — |
| P036 | <code>Küresel değişkenin tipi ayrılmamış. Ad ile tip arasına ':' koyun.</code> | — |
| P037 | <code>Küresel değişkenin ilk değeri ayrılmamış. Değerden önce '=' koyun.</code> | — |
| P038 | <code>Küresel değişken bildirimi bitmedi. Sonuna ';' koyun.</code> | — |
| P039 | <code>'çıplak' iki kez yazılmış. Birini kaldırın.</code> | — |
| P040 | <code>İçe aktarma yolu eksik. 'kullan' sözcüğünden sonra modül adını yazın.</code> | — |
| P041 | <code>İçe aktarma yolu yarım kaldı. '::' işaretinden sonra bir ad yazın.</code> | — |
| P042 | <code>İçe aktarma bitmedi. Sonuna ';' koyun.</code> | — |
| P043 | <code>İçe aktarılacak ad eksik. Listeye modülden bir ad yazın.</code> | — |
| P044 | <code>İçe aktarma listesi kapanmadı. Son addan sonra '}' koyun.</code> | — |
| P045 | <code>Modülün yeni adı eksik. 'olarak' sözcüğünden sonra bir ad yazın.</code> | — |
| P046 | <code>Bu sözcük ayrılmıştır. Başka bir ad seçin.</code> | [01-baslangic](01-baslangic.md) |
| P050 | <code>'dışa' sonrasında tanım eksik. Bir işlev, yapı veya sabit bildirin.</code> | — |
| P051 | <code>'genel' sonrası geçersiz. İşlev, yapı, çeşit, sabit veya seçili ya da yıldızlı 'kullan' yazın.</code><br><code>Özellik bildiriminin önüne 'genel' yazılamaz. 'genel' sözcüğünü kaldırın.</code> | [04-bellek](04-bellek.md) |
| P060 | <code>Modülün adı eksik. 'modül' sözcüğünden sonra bir ad yazın.</code> | — |
| P061 | <code>Modül gövdesi başlamadı. Başına '{' koyun.</code> | — |
| P062 | <code>Modül gövdesi kapanmadı. Sonuna '}' koyun.</code> | — |
| P070 | <code>Blok başlamadı. Başına '{' koyun.</code> | — |
| P071 | <code>Blok kapanmadı. Sonuna '}' koyun.</code> | — |
| P072 | <code>İç içe yazım sınırı aşıldı. Blok, tip, desen ve modülleri en çok 128 kat iç içe yazın.</code> | — |
| P073 | <code>İfade ya da 'değilse eğer' zinciri çok derin. En çok 1000 kat olacak biçimde bölün.</code> | — |
| P080 | <code>Değişkenin adı eksik. 'değişken' sözcüğünden sonra bir ad yazın.</code> | — |
| P081 | <code>Değişkenin ilk değeri ayrılmamış. Değerden önce '=' koyun.</code> | — |
| P082 | <code>Yerel değişken bildirimi bitmedi. Sonuna ';' koyun.</code> | — |
| P090 | <code>Dönüş deyimi bitmedi. Sonuna ';' koyun.</code> | — |
| P100 | <code>Atama bitmedi. Sonuna ';' koyun.</code> | — |
| P101 | <code>İfade deyimi bitmedi. Sonuna ';' koyun.</code> | — |
| P110 | <code>Parantez içindeki ifade bitmedi. İfadeden sonra ')' koyun.</code> | — |
| P120 | <code>Alan adı eksik. Noktadan sonra bir alan adı yazın.</code> | — |
| P121 | <code>Dizi indisi kapanmadı. İndisten sonra ']' koyun.</code> | — |
| P122 | <code>Çağrı kapanmadı. Argüman listesinden sonra ')' koyun.</code> | — |
| P123 | <code>Ad yolu yarım kaldı. '::' işaretinden sonra bir ad yazın.</code> | — |
| P124 | <code>Modüldeki tipin adı eksik. Yolu modül::Tip biçiminde yazın.</code> | — |
| P125 | <code>Tip argümanlarından sonra çağrı eksik. '::&lt;T&gt;' sonrasına '(' koyun.</code> | — |
| P130 | <code>'kullan' çağrısı başlamadı. Değerden önce '(' koyun.</code><br><code>Yapı değerinde alan adı eksik. Değeri alan: değer biçiminde yazın.</code> | — |
| P131 | <code>'kullan' çağrısı kapanmadı. Değerden sonra ')' koyun.</code><br><code>Yapı alanının değeri ayrılmamış. Alan adı ile değer arasına ':' koyun.</code> | — |
| P132 | <code>'imha' çağrısı başlamadı. Değerden önce '(' koyun.</code><br><code>Yapı değeri kapanmadı. Son alandan sonra '}' koyun.</code> | — |
| P133 | <code>'imha' çağrısı kapanmadı. Değerden sonra ')' koyun.</code> | — |
| P140 | <code>Kapanışın parametre listesi bitmedi. Listeyi '&#124;' ile kapatın.</code> | — |
| P150 | <code>Dizi kapanmadı. Son öğeden sonra ']' koyun.</code><br><code>Yetki çağrısı başlamadı. Argümanlardan önce '(' koyun.</code> | — |
| P151 | <code>Yetki çağrısı kapanmadı. Argümanlardan sonra ')' koyun.</code> | — |
| P200 | <code>Döngü değişkeni eksik. 'için' sonrasına bir ad yazın.</code><br><code>Özelliğin adı eksik. 'özellik' sözcüğünden sonra bir ad yazın.</code> | — |
| P201 | <code>Döngü değişkeni ayrılmamış. Ad ile dizi arasına ':' koyun.</code><br><code>Özellik gövdesi başlamadı. Başına '{' koyun.</code> | — |
| P202 | <code>Özellik içinde yöntem bekleniyor. Bildirime 'işlev' ile başlayın.</code> | — |
| P203 | <code>Özellik gövdesi kapanmadı. Sonuna '}' koyun.</code> | — |
| P210 | <code>Uygulama gövdesi başlamadı. Başına '{' koyun.</code><br><code>Yapıcı deseni kapanmadı. Desenin sonuna ')' koyun.</code> | — |
| P211 | <code>Eşleşme deseni eksik. '=&gt;' öncesine bir desen yazın.</code><br><code>Uygulama içinde yöntem bekleniyor. Tanıma 'işlev' ile başlayın.</code> | — |
| P212 | <code>Desende varyant adı eksik. '::' işaretinden sonra varyantı yazın.</code><br><code>Uygulama gövdesi kapanmadı. Sonuna '}' koyun.</code><br><code>Yerleşik kurucunun ardından '::' gelemez. '::' ile sonrasını kaldırın.</code> | — |
| P213 | <code>Varyant deseni kapanmadı. Yükten sonra ')' koyun.</code> | — |
| P214 | <code>Yapı deseninde alan adı eksik. Desene bir alan adı yazın.</code> | — |
| P215 | <code>Yapı deseni kapanmadı. Son alanın ardına '}' koyun.</code> | — |
| P220 | <code>Desenden sonra '=&gt;' bekleniyor. Koşulu kolun içinde 'eğer' ile sınayın.</code><br><code>Eşleşme kolunda ok eksik. Desenden sonra '=&gt;' yazın.</code> | [03-veri](03-veri.md) |
| P221 | <code>Eşleşme kolu bitmedi. Sonuna ';' koyun.</code> | — |
| P230 | <code>Eşleşme gövdesi başlamadı. Başına '{' koyun.</code> | — |
| P231 | <code>Eşleşme gövdesi kapanmadı. Sonuna '}' koyun.</code> | — |
| P240 | <code>Güvensiz işlem açıklamasının adı eksik. Köşeli paranteze bir ad yazın.</code> | — |
| P241 | <code>Güvensiz işlem açıklamasında ayraç eksik. Addan sonra ':' koyun.</code> | — |
| P242 | <code>Güvensiz işlem açıklamasının metni eksik. Gerekçeyi çift tırnak içinde yazın.</code> | — |
| P243 | <code>Güvensiz işlem açıklaması kapanmadı. Metinden sonra ']' koyun.</code> | — |
| P260 | <code>Satır içi komut bloğu başlamadı. Başına '{' koyun.</code><br><code>Satır içi komut bloğu kapanmadı. Sonuna '}' koyun.</code> | — |
| P261 | <code>Mimari adı eksik. 'mimari:' sonrasına arm64 veya x86_64 yazın.</code><br><code>Satır içi komutta bilinmeyen bölüm var. Mimari, şablon, girdi, çıktı, bozulan veya çevrim adını denetleyin.</code> | — |
| P262 | <code>Satır içi komut bölümünde ayraç eksik. Bölüm adından sonra ':' koyun.</code><br><code>Çevrim sayısı ayrılmamış. 'çevrim' sonrasına ':' koyun.</code><br><code>Şablon ayrılmamış. 'şablon' sonrasına ':' koyun.</code> | — |
| P263 | <code>Bozulan yazmaç eksik. Yazmaç adını çift tırnak içinde yazın.</code><br><code>Girdi kısıtı eksik. Kısıtı çift tırnak içinde yazın.</code><br><code>Komut şablonu metin değil. Şablonu çift tırnak içine alın.</code><br><code>Satır içi komutta metin eksik. Metni çift tırnak içine alın.</code><br><code>Çıktı kısıtı eksik. Kısıtı çift tırnak içinde yazın.</code> | — |
| P264 | <code>Bozulan yazmaç bölümü başlamadı. 'bozulan' sonrasına '(' koyun.</code><br><code>Bozulan yazmaç bölümü kapanmadı. Yazmaçtan sonra ')' koyun.</code><br><code>Girdi bölümü başlamadı. 'girdi' sonrasına '(' koyun.</code><br><code>Girdi bölümü kapanmadı. Değerden sonra ')' koyun.</code><br><code>Girdi değeri ayrılmamış. Kısıttan sonra ',' koyun.</code><br><code>Satır içi komutta parantez eksik. Bölüm adından sonra '(' koyun.</code><br><code>Çıktı bölümü kapanmadı. Hedeften sonra ')' koyun.</code><br><code>Çıktı hedefi ayrılmamış. Kısıttan sonra ',' koyun.</code> | — |
| P266 | <code>Satır içi komutun mimarisi eksik. 'mimari:' ile hedefi belirtin.</code> | — |
| P267 | <code>Satır içi komutun şablonu eksik. 'şablon:' ile komut metnini belirtin.</code> | — |
| P268 | <code>Çevrim sayısı geçersiz. 'çevrim:' sonrasına negatif olmayan bir tamsayı yazın.</code> | — |
| P269 | <code>Çıktı alanının adı eksik. Noktadan sonra alan adını yazın.</code><br><code>Çıktı değişkeni eksik. '&amp;' işaretinden sonra bir ad yazın.</code><br><code>Çıktının hedefi eksik. Değişken adından önce '&amp;' koyun.</code> | — |
| P310 | <code>'seçimlik' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code> | — |
| P311 | <code>'seçimlik' tipi kapanmadı. Sonuna '&gt;' koyun.</code> | — |
| P312 | <code>'sonuç' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code> | — |
| P313 | <code>Sonuç tipinin ayracı eksik. Değer ve hata tipleri arasına ',' koyun.</code> | — |
| P314 | <code>'sonuç' tipi kapanmadı. Sonuna '&gt;' koyun.</code> | — |
| P315 | <code>İşlev tipinin parametre listesi başlamadı. 'işlev' sonrasına '(' koyun.</code> | — |
| P316 | <code>İşlev tipinin parametre listesi kapanmadı. Tiplerden sonra ')' koyun.</code> | — |
| P317 | <code>İşlev tipinin dönüş oku eksik. Dönüş tipinden önce '-&gt;' yazın.</code> | — |
| P318 | <code>Tip argümanı listesi boş. Açılı ayraçlara en az bir tip yazın.</code> | — |
| P318b | <code>Dizi için tip sayısı yanlış. Dizi&lt;T&gt; içinde tek bir tip belirtin.</code> | — |
| P319 | <code>'&gt;=' tek işleçtir. Tipi kapatan '&gt;' ile '=' arasına boşluk koyun.</code><br><code>Tip argümanları kapanmadı. Listeyi '&gt;' ile bitirin.</code> | — |
| P330 | <code>'tekkez' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code> | — |
| P331 | <code>'tekkez' tipi kapanmadı. Sonuna '&gt;' koyun.</code> | — |
| P340 | <code>'sabitsüre' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code> | — |
| P341 | <code>'sabitsüre' tipi kapanmadı. Sonuna '&gt;' koyun.</code> | — |
| P350 | <code>'yetki' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code><br><code>Çeşidin adı eksik. 'çeşit' sözcüğünden sonra bir ad yazın.</code> | — |
| P351 | <code>'yetki' tipi kapanmadı. Sonuna '&gt;' koyun.</code><br><code>Çeşit gövdesi başlamadı. Adın ardından '{' koyun.</code> | — |
| P352 | <code>'vektör' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code><br><code>Varyantın adı eksik. Çeşidin gövdesine bir ad yazın.</code> | — |
| P353 | <code>Varyantlar ayrılmamış. İki varyantın arasına ',' koyun.</code><br><code>Vektörün şerit sayısı ayrılmamış. Tip ile sayı arasına ',' koyun.</code> | — |
| P354 | <code>Varyant yükü kapanmadı. Tiplerden sonra ')' koyun.</code><br><code>Vektörün şerit sayısı geçersiz. İkinci argümana doğrudan bir tamsayı yazın.</code> | — |
| P355 | <code>'vektör' tipi kapanmadı. Sonuna '&gt;' koyun.</code><br><code>Çeşit gövdesi kapanmadı. Sonuna '}' koyun.</code> | — |
| P360 | <code>'görev' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code> | — |
| P361 | <code>'görev' tipi kapanmadı. Sonuna '&gt;' koyun.</code> | — |
| P362 | <code>'kanal' tipinde açılı ayraç eksik. Tip adından sonra '&lt;' koyun.</code> | — |
| P363 | <code>'kanal' tipi kapanmadı. Sonuna '&gt;' koyun.</code> | — |
| RT001 | <code>Gerçek zamanlı işlev bellek ayırıyor. Belleği önceden ayırıp işleve verin.</code><br><code>Kapanış bellek ayırıyor. Gerekli veriyi çağrıdan önce hazırlayın.</code> | — |
| RT002 | <code>'iken' veya 'için' döngüsünün süresi belirsiz. Yineleme sınırını belirtin.</code><br><code>Gerçek zamanlı döngünün sınırı belirsiz. Yineleme sayısına sabit bir üst sınır koyun.</code> | — |
| RT003 | <code>Gerçek zamanlı çağrı kendine dönüyor. Özyinelemeyi sınırlı bir döngüyle değiştirin.</code><br><code>Çağrı zinciri aynı işleve dönüyor. Dolaylı özyinelemeyi kaldırın.</code> | — |
| RT004 | <code>Çağrılan işlev gerçek zamanlı değil. Süresi sınırlı bir gerçek zamanlı işlev çağırın.</code><br><code>İşlevin süresi metin karşılaştırmasına bağlı. Karşılaştırmayı gerçek zamanlı işlevin dışında yapın.</code> | [08-yetki](08-yetki.md) |
| RT005 | <code>Dolaylı çağrının hedefi bilinmiyor. Süresi bilinen bir işlevi doğrudan çağırın.</code><br><code>Çağrı zinciri çok derin. İç içe çağrıları azaltın.</code><br><code>Çağrının süresi hesaplanamıyor. Çağrı hedefini ve süre sınırlarını denetleyin.</code> | — |
| RT006 | <code>'gerçekzamanlı' iki kez yazılmış. Birini kaldırın.</code> | — |
| RT007 | <code>Satır içi komutun süresi eksik. 'çevrim:' ile üst sınırı belirtin.</code> | — |
| T001 | <code>Ad ile ilk değer veya atamanın iki tarafı uyuşmuyor. Tip belirtimini ve değeri karşılaştırın.</code><br><code>Desenin tipi değerle uyuşmuyor. Eşleşen tipin alanlarını denetleyin.</code><br><code>Dizi işleminin ilk argümanı uygun değil. Dizi&lt;T&gt; tipinde bir değer verin.</code><br><code>Eklenen veya yazılan öğenin tipi yanlış. Dizinin öğe tipini kullanın.</code><br><code>Parametre ile argüman farklı tiplerde. İşlev ya da yöntem imzasına uygun bir değer verin.</code><br><code>Tipler uyuşmuyor. Değerin tipini denetleyin.</code><br><code>Vektör şeridi ile değer uyuşmuyor. Şerit tipiyle aynı tipte bir değer verin.</code><br><code>Yıldız işlemi bu değere uygulanamaz. İşaretçi veya başvuru kullanın.</code><br><code>İndis veya kapasite farklı genişlikte. tam32 tipinde değer verin.</code><br><code>İşlecin iki tarafında farklı tipler var. Aynı tipte değerler kullanın.</code> | [01-baslangic](01-baslangic.md), [02-akis](02-akis.md), [03-veri](03-veri.md), [06-moduller](06-moduller.md), [13-araclar](13-araclar.md), [15-hatalar](15-hatalar.md) |
| T002 | <code>Ad bu kapsamda tanımlı değil. Yazımı denetleyin veya adı içe aktarın.</code><br><code>Bu ad içe aktarılan modülde yok. Modülün üyelerini denetleyin.</code><br><code>Bu değerden kanal ucu alınamaz. Kanal tipinde bir değer verin.</code><br><code>Kanal ucu için argüman sayısı yanlış. Yalnız bir kanal verin.</code><br><code>Kanal ucu için değer eksik. Çağrıya bir kanal değeri verin.</code><br><code>Komutun çıktı hedefi tanımsız. Tanımlı bir değişken kullanın.</code><br><code>Modül veya tip adı değer yerine kullanılmış. Bir değer yazın.</code><br><code>Yapı tanımı bulunamadı. Yapının adını ve görünürlüğünü denetleyin.</code><br><code>Yapıcı tek bir değer bekliyor. Paranteze yalnız bir değer yazın.</code> | [06-moduller](06-moduller.md), [11-generic](11-generic.md), [15-hatalar](15-hatalar.md) |
| T003 | <code>'bir' veya 'sıfır' sayısal tip bekliyor. Beklenen tipi belirtin.</code><br><code>İşlecin bir tarafı sayı değil. İşaret değiştirme, aritmetik veya sıralama için sayı kullanın.</code><br><code>İşlem sayı gerektiriyor. Tamsayı veya kesirli bir değer kullanın.</code> | [09-metin](09-metin.md), [15-hatalar](15-hatalar.md) |
| T004 | <code>Mantıksal değer bekleniyor. Doğru ya da yanlış üreten bir ifade yazın.</code><br><code>Mantıksal işlecin girdisi geçersiz. 'değil', 've' ve 'veya' için mantıksal değer kullanın.</code> | — |
| T005 | <code>Dizi indisi tamsayı değil. İndis olarak bir tamsayı kullanın.</code> | — |
| T006 | <code>Bu değer çağrılamıyor. Parantezden önce bir işlev adı veya kapanış kullanın.</code> | [02-akis](02-akis.md), [06-moduller](06-moduller.md) |
| T007 | <code>Bu alıcıda alana erişilemiyor. Alıcının tipini denetleyin.</code><br><code>Yöntem bulunamadı. Alıcının özellik sınırını denetleyin.</code> | [04-bellek](04-bellek.md), [11-generic](11-generic.md) |
| T008 | <code>Bu değerin indisi yok. Köşeli parantezin soluna bir dizi yazın.</code> | — |
| T009 | <code>Alan bulunamadı. Alan adını ve yapının tanımını denetleyin.</code><br><code>Yapı desenindeki alan tanımsız. Yapının alanlarından birini kullanın.</code> | — |
| T010 | <code>'bir' ve 'sıfır' argüman almaz. Parantezlerin içini boş bırakın.</code><br><code>Argüman sayısı yanlış. Çağrıdaki değerleri parametrelerle eşleştirin.</code><br><code>Dizi boyutu veya kapasite çağrısı eksik. dizi_boyut, dizi_kapasite ve dizi_olustur için bir, dizi_kapasite_ayarla için iki değer verin.</code><br><code>Dizi çağrısında değer sayısı yanlış. dizi_al ve dizi_ekle için iki, dizi_yaz için üç değer verin.</code> | — |
| T011 | <code>Tip bulunamadı. Tipin adını ve içe aktarma yolunu denetleyin.</code><br><code>Yazılan ad bir tip belirtmiyor. Tanımlı bir tip seçin.</code> | [15-hatalar](15-hatalar.md) |
| T012 | <code>Yapı deseninin bir alanı eksik. Desende bütün alanları listeleyin.</code><br><code>Yapıda eksik alan var. Her alana bir değer verin.</code> | — |
| T013 | <code>Dizide farklı tipte öğeler var. Bütün öğeler için aynı tipi kullanın.</code><br><code>Öğe bildirilen tipe uymuyor. Dizinin tip belirtimini denetleyin.</code> | [15-hatalar](15-hatalar.md) |
| T014 | <code>Desendeki yükün tipi belirlenemedi. Sınanan değeri tipi yazılı bir değişkene koyun.</code><br><code>Tip belirlenemedi. Değişken adından sonra iki nokta ve tip yazın.</code> | [03-veri](03-veri.md), [11-generic](11-generic.md), [15-hatalar](15-hatalar.md) |
| T015 | <code>Kapanış parametresinin tipi eksik. Parametreyi x: tam32 gibi yazın.</code> | — |
| T016 | <code>Modül bulunamadı. Modülün adını ve dosya yolunu denetleyin.</code><br><code>Tip yolundaki modül çözülemedi. Modül adını ve içe aktarma yolunu denetleyin.</code> | [06-moduller](06-moduller.md) |
| T017 | <code>Bu alan yapıda tanımlı değil. Yapı tanımındaki bir alan adını kullanın.</code> | — |
| T020 | <code>Döndürülen değer işlevin dönüş tipine uymuyor. 'ver' ile bildirilen tipte bir değer döndürün.</code><br><code>Dönüş değeri eksik. 'ver' sonrasına bildirilen tipte bir değer yazın.</code><br><code>Kapanışın dönüş tipi uyuşmuyor. Kapanıştan beklenen tipte bir değer döndürün.</code> | [11-generic](11-generic.md), [15-hatalar](15-hatalar.md) |
| T021 | <code>'eğer' veya 'iken' koşulu mantıksal değil. Bir karşılaştırma kullanın.</code><br><code>Koşul mantıksal değil. Doğru ya da yanlış üreten bir karşılaştırma yazın.</code> | — |
| T022 | <code>Atama hedefi yazılabilir değil. Bir değişken, değiştirilebilir alan veya dizi öğesi seçin.</code><br><code>Başvuru yolu salt okunur. Yazılabilir bir değişkene başvurun.</code><br><code>Bu yoldan değiştirilebilir başvuru alınamaz. Öğeyi yerel değişkende değiştirip dizi_yaz ile geri yazın.</code><br><code>Kapanışa kopyalanan ada yazılıyor, dışarıda değişmez. Yeni değeri 'ver' ile döndürün.</code><br><code>Sabit bir değere yazılamaz. Değer değişecekse değişken tanımlayın.</code><br><code>Satır içi komut hedefe yazamıyor. Çıktı için değiştirilebilir bir değişken seçin.</code> | [02-akis](02-akis.md), [04-bellek](04-bellek.md), [15-hatalar](15-hatalar.md) |
| T023 | <code>Dönüş deyimi işlev dışında. 'ver' deyimini işlevin içine taşıyın.</code> | — |
| T024 | <code>Ad bir yerleşik işlev için ayrılmış. Farklı bir ad seçin.</code><br><code>Bu ad zaten kullanılıyor. Bildirimlerden birinin adını değiştirin.</code><br><code>Desendeki ad bir sabitin adı, değeri sınanmaz. Değerini yazın ya da adı değiştirin.</code><br><code>Parametre, değişken veya alan çakışıyor. Aynı kapsamdaki adları ayırın.</code><br><code>İçe aktarılan ad yerel tanımla çakışıyor. Üyeyi modül adıyla birlikte kullanın.</code> | [03-veri](03-veri.md), [06-moduller](06-moduller.md), [11-generic](11-generic.md), [14-proje](14-proje.md), [15-hatalar](15-hatalar.md) |
| T026 | <code>Bu tip adı daha önce tanımlanmış. Tipe başka bir ad verin.</code><br><code>Yapı ya da çeşit daha önce tanımlanmış. Tek bir tanım bırakın.</code> | — |
| T027 | <code>Döngünün kaynağı dizi değil. 'için' döngüsüne Dizi&lt;T&gt; tipinde bir değer verin.</code> | — |
| T028 | <code>Bit işlemi tamsayı gerektiriyor. İşlecin yanında tamsayı kullanın.</code><br><code>Dizi indisi tamsayı değil. Çağrının ikinci argümanına tam32 verin.</code><br><code>Dizi kapasitesi tamsayı değil. Kapasiteyi tam32 olarak verin.</code><br><code>Kaydırma miktarı veya bit işleminin girdisi geçersiz. Tamsayı kullanın.</code> | — |
| T030 | <code>Tip gereken özelliği sağlamıyor. Tip için özelliği 'uygula' ile tanımlayın.</code><br><code>İşlevin tip parametresi bir özellik istiyor. Özelliği sağlayan bir tip verin.</code> | [11-generic](11-generic.md), [13-araclar](13-araclar.md) |
| T031 | <code>Özellik bulunamadı. Sınırdaki adı ve kapsamını denetleyin.</code> | — |
| T040 | <code>Modül ayrıştırılamadı. Önce modüldeki sözdizimi hatasını düzeltin.</code><br><code>Modül dosyası bulunamadı. Dosya yolunu denetleyin.</code><br><code>Modül yüklenemedi. İçe aktarma yolunu ve dosyayı denetleyin.</code> | — |
| T041 | <code>Bu ad modül dışına kapalı. Modülün 'genel' olarak sunduğu bir ad kullanın.</code><br><code>İçe aktarılan üye dışarıya kapalı. Genel bir üyeyi içe aktarın.</code> | [06-moduller](06-moduller.md), [14-proje](14-proje.md) |
| T042 | <code>Aynı ad birden çok modülden geliyor. Modülü modül::ad biçiminde belirtin.</code> | — |
| T043 | <code>Sayı hedef tipe sığmıyor. Daha geniş bir tip veya daha küçük bir sayı kullanın.</code> | [03-veri](03-veri.md), [15-hatalar](15-hatalar.md) |
| T044 | <code>Çağrıdaki tip sayısı yanlış. '::&lt;T&gt;' içindeki tipleri işlevin tip parametreleriyle eşleştirin.</code> | [11-generic](11-generic.md) |
| T045 | <code>Alan dışarıya kapalı. Yapının sunduğu bir yöntem veya genel alan kullanın.</code> | [06-moduller](06-moduller.md) |
| T046 | <code>Aynı modül yolu iki dosyayı gösteriyor. Dosyalardan birinin adını değiştirin.</code> | [06-moduller](06-moduller.md) |
| T047 | <code>İşlev değer döndürmeden bitebiliyor. Her çıkış yoluna 'ver' ekleyin.</code> | — |
| T048 | <code>Tip argümanı sayısı yanlış. Bildirimdeki her tip parametresi için bir tip yazın.</code> | — |
| T049 | <code>Yöntem özelliğin imzasına uymuyor. Alıcıyı, parametreleri ve dönüş tipini denetleyin.</code><br><code>Özelliğin zorunlu bir yöntemi eksik. Uygulamaya eksik yöntemi ekleyin.</code> | [11-generic](11-generic.md) |
| T050 | <code>Tip her adımda yeni bir tip gerektiriyor. Yinelenen tanımda tip argümanlarını büyütmeyin.</code><br><code>Tip kendi içinde sınırsız büyüyor. Araya Dizi&lt;T&gt; veya başvuru koyun.</code> | [03-veri](03-veri.md) |
| T051 | <code>İçe aktarma giriş dosyasına dönüyor. Ortak tanımları ayrı bir modüle taşıyın.</code> | — |
| T052 | <code>Çeşitte 256'dan fazla varyant var. Varyantları birden çok çeşide ayırın.</code> | — |
| T053 | <code>Bu tipte eşitlik karşılaştırması yapılamıyor. Karşılaştırılabilir bir öğe seçin.</code> | [11-generic](11-generic.md) |
| T054 | <code>Aynı yere iki başvuru veriliyor ve biri değiştirilebilir. Birini kaldırın ya da ayrı bir değer verin.</code> | [04-bellek](04-bellek.md) |
| V001 | <code>Vektör şeridinin tipi geçersiz. Sayısal veya mantıksal bir tip seçin.</code><br><code>vektor_doldur için şerit tipi geçersiz. Sayısal veya mantıksal bir değer verin.</code> | — |
| V002 | <code>Vektörün şerit sayısı geçersiz. 2, 4, 8, 16, 32 veya 64 şerit seçin.</code> | — |
| V003 | <code>Vektör karşılaştırmasında tip veya şerit sayısı farklı. Aynı tipte iki vektör verin.</code><br><code>Vektörler uyuşmuyor. Şerit tiplerini ve sayılarını eşitleyin.</code> | — |
| V004 | <code>Tek bir değer vektörle birlikte kullanılamaz. Değeri vektor_doldur ile şeritlere yayın.</code> | — |
| V005 | <code>Kesirli vektörlerde kalan işlemi tanımsız. '%' için tamsayı şeritler kullanın.</code> | — |
| V006 | <code>Kesirli vektörlerde bit işlemi tanımsız. Tamsayı şeritler kullanın.</code> | — |
| V009 | <code>İndirgeme işlemi vektör bekliyor. Çağrıya tek bir vektör verin.</code><br><code>İndirgeme mantıksal şerit bekliyor. Mantıksal bir vektör verin.</code><br><code>İndirgeme sayı bekliyor. Sayısal şeritli bir vektör verin.</code><br><code>İndirgeme çağrısının argüman sayısı yanlış. Tek bir vektör verin.</code> | — |
| V010 | <code>Maske ve vektörlerin boyu farklı. Şerit sayılarını eşitleyin.</code><br><code>Seçilecek vektörler uyuşmuyor. Aynı tipte iki vektör verin.</code><br><code>Seçim maskesi geçersiz. İlk argümana mantıksal şeritli bir vektör verin.</code><br><code>vektor_sec üç değer bekliyor. Maske ve aynı tipte iki vektör verin.</code> | — |
| V011 | <code>Yüklenecek şerit sayısı belirsiz. Hedef değişkenin tipini vektör&lt;T, N&gt; biçiminde yazın.</code> | — |
| V020 | <code>Saklanacak değer vektör değil. Üçüncü argümana bir vektör verin.</code><br><code>Vektör aktarımı için dizi eksik. İlk argümana bir dizi verin.</code><br><code>Vektör aktarımında tip belirsiz. Dizinin veya vektörün tipini yazın.</code><br><code>Vektör indisi tamsayı değil. İndis için tam32 kullanın.</code><br><code>Vektör çağrısında değer sayısı yanlış. Doldurma için bir, yükleme için iki, saklama için üç değer verin.</code><br><code>Şerit erişimi için argüman eksik. Vektör ve indis, yerleştirmede ayrıca değer verin.</code><br><code>Şerit işlemi vektör bekliyor. İlk argümana bir vektör verin.</code> | — |
