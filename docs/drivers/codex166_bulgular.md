# Dalga 166 · Masaüstü yolları

Taban `0f17d52e8`. [52 yolun işlevleri ve durum alanları](codex166_yollar.tsv) düzeltmeler sonrasını gösterir. Kaynak [masaustu.kem](../../test/kullanici/masaustu.kem), pencere hareketlerinde [pencere.kem](../../drivers/ekran/pencere.kem). Yolları karşılaştırırken aynı ilk belgeyi, tercihi, hedefi ve disk sonucunu esas aldım. Örneğin yeni bir pencerede boş belge açmak eski pencerenin kirli tamponunu değiştirmez. Aynı pencereye dosya bırakmak ise onu değiştirir.

## H6.4 · Belge ve ayar farkları

| Kayıt | Tabandaki fark | Hüküm ve gerekçe |
|---|---|---|
| C166-001 | Şablon doğrudan `belge_bos` ile başlıyor. `numara` kapanıyor, `katla` açılıyor. Bırakma yalnız numarayı koruyor. | Kusur. Ctrl+L ve Ctrl+I pencerenin görünüm ve arama tercihleri. C164-002 için `69ceab0b2` ilkini zaten korumuştu. Yeni içerikte yol, tanılar, seçim ve geri alma geçmişi ise sıfırlanmalı. |
| C166-002 | Terminalde `masaustu kapat` dönüşü `masa_kirli_bul` ve `masa_kapanis` adımlarını atlıyor. | Kusur. Hem onay hem `masa.dat` eksik. Menü ve Esc diğer masalardaki küçültülmüş belgeleri bile arıyor. |
| C166-003 | Ctrl+Alt+Boşluk, Ağ sekmesinde ana listenin 3. satırı yerine ağ listesinin 3. satırını çalıştırıyor. | Kusur. `masa_ayar_sec` bu durumda `masa_ayar_ag_yaz` çağırıyor. [Kısayol](../../belgeler/kullanici/kisayollar.md) yalnız klavye düzenini değiştirir. |
| C166-004 | Son dosyalar eksik hedefe “Dosya artık yok”, açma ve bırakma “Belge açılamadı” diyor. | Kusur. Hedefe ulaşılamadığında aynı açıklama kullanılmalı. Panelde kalmak seçimi ve etkin belgeyi korur. |
| C166-005 | Küçük kayıt kip 11 ile önce eski dosyayı kesiyor. Büyük kayıtta yazma akışı tüm içerik hazır olunca yayımlanıyor. | Kusur. İlk yazma reddedildiğinde kirli tampon yerinde kalsa da özgün dosya kaybolabilir. `ksv_dosya_ac` içindeki KSV_KES dalı bunu yazmadan önce yapıyor. |
| C166-006 | Güç menüsündeki yeniden başlatma ve uyku doğrudan çıkabiliyor. Seri kabuk isteği de durumun 8 bitini görünce çıkıyor. | Kusur. Oturum kaydı belge baytlarını içermediğinden kirli belge korunmalı. Fiziksel güç ilkesi ayrı bir ayardır. |

### Sınırlar ve kullanıcıya etkisi

- C166-006 için seri kabuğun `ks_masa_kapat` alanı süreç bitene kadar açık kalıyor. [Kabukta](../../test/ornekler/kem_os_x86_kabuk.kem) ardışık iki isteği ayıran bir sayaç yok. İlk istek onay açar. H sonrasında aynı istek yinelenmez. Kullanıcı çıkışı Esc, menü veya masaüstündeki Terminal ile yeniden başlatır. Çekirdeğe dokunulmadı.
- [Kullanıcı kılavuzu](../../belgeler/kullanici/README.md) dosya panosunu, güncel menü adını ve bu dalganın onay davranışını anlatıyor. Üretilen kısayol tablosundaki eski F5 ve Kapat açıklamalarının kaynağı bu dalganın kapsamı dışında.
- C166-005 için ilk yazıda döndürülen hata ile gerçek FAT alan yetersizliği ayrı sınandı. İkincisinde 32 kümelik özgün dosyanın 33 kümelik yeni içeriğine 16 boş küme yetmedi. İki girişte de özgün baytlar ve henüz kaydedilmemiş düzenleme korundu.

## H6.2 · Ortak durum ve bilinçli ayrımlar

| İş | Karşılaştırma ve kanıt |
|---|---|
| Açma | Enter ve çift tıklama `dosya_secili` üzerinden aynı yolu döndürür. Fare ayrıca `tik/zaman` tutar. Araçlar `masa_tus_yolla` ile tuş üretir. Arama ve son dosyalar yeni pencerede aynı uzantı sınıflamasını kullanır. [Dalga 48 büyük belge testi](../../tests/qemu/dalga48_duzenle.py) ilk sunum ile tüm dosya yüklemesini ayırır. Bırakmada eski içeriği başarıya kadar saklamak için tam okuma yapılır. |
| Kaydetme | [Kullanıcı kılavuzu](../../belgeler/kullanici/README.md) Kaydet ve Ctrl+S için aynı işlemi, Ctrl+Shift+S için başka adı tarif eder. F4 yalnız hedef dizini değiştirir. Dolu diskte önceki dosyaya bağlı farklı kayıtta yeniden Ctrl+Shift+S önermek gerekir. Ctrl+S eski dosyanın üzerine yazardı. |
| Pencere ve onay | [İlk gün](../../belgeler/kullanici/ilk_gun.md) E ile değişiklikten vazgeçmeyi, H ile dönmeyi ve güç düğmesinin ayrı sorusunu anlatır. Çarpı hedefi öne alır, Alt+F4 zaten odaktakini seçer. İkisi de `kapat_belge` ve `kapat_onay` kurar. |
| Başlangıç ve yeni pencere | [Oturum deneyi](../../tests/qemu/dalga43_masaustu.py) tür, dikdörtgen, masa, küçültme, odak, terminal dizini ve CRC sözleşmesini kaydeder. Açık belge baytları, LLVM çıktısı ve geçmiş taşınmaz. [Başlangıç deneyi](../../tests/qemu/dalga52_baslangic.py) .baslangic betiğinin kullanıcıya özgü olduğunu gösterir. Menü, kısayol, arama ve simge `masa_uygulama_ac` ile yer seçer. Müzik ve Yardım açıkken aynı pencere öne gelir. |
| Taşıma, büyütme, döşeme | [Kısayollar](../../belgeler/kullanici/kisayollar.md) Alt+Ok ile adım, sürüklemede işaretçi, çift tıklamada büyütme, Super+Ok ve kenarda yarım ya da çeyrek döşeme tarif eder. İlk iki girişin ölçüleri farklıdır. Döşeme aynı `pnc_dose_konum` ile biter. Ctrl+Alt+Shift+Ok yalnız sanal masayı değiştirir. |
| Sekme ve arama | Aynı kılavuzda Alt+Tab pencereleri, Ctrl+Tab Okuyucu sekmelerini dolaşır. Ctrl+T boş sekme kurar, Ctrl+W son sekmede boş sayfa bırakır. Super genel arama yapar, Dosyalar Ctrl+F dizine, Düzenle Ctrl+F tampona, Okuyucu Ctrl+F sayfaya bakar. |
| Pano, silme, geri alma, ad | [Kılavuz](../../belgeler/kullanici/README.md) panoda aynı ad, F5 ile başka ad der. F6 yol değiştirir. [Kısayollar](../../belgeler/kullanici/kisayollar.md) seçimsiz terminal Ctrl+C ile durdurmayı tarif eder. Bu nedenle Kopyala, Ctrl+Shift+C üretir. Dosyalar Delete çöp onayına, F8 geri yüklemeye gider. Düzenle Delete ve Backspace seçim yoksa farklı yönlerde siler. Geri al ve Ctrl+Z aynı geçmişi tüketir. |
| Ayarlar | [Kısayollar](../../belgeler/kullanici/kisayollar.md) F3 ile yüksek karşıtlık, F11 ile saatli tema ve Ctrl+Boşluk ile kayıtsız sürücü değişimi tanımlar. Tema satırı tüm temaları dolaşır. Ctrl+Alt+Boşluk kalıcı düzen seçer. |

## C166-007 · Seçili koşumda LSP istemcisinin ileti sırası

**Kapsam dışı test kusuru.** `calistir_x86_surucu_seri` içindeki `calistir_girdi98`, ilk `didSave` adımında durdu. [Oturum testi](../../tests/girdi98/oturum.py#L73) kaydetmenin arkasına `workspace/symbol` ekliyor. 89. satırda ilk okuduğu nesnenin sorgunun yanıtı olduğunu varsayıyor.

Tek başına yeniden üretmek için depo kökünde `PYTHONPATH=tests/girdi98 python3 -B -c 'import oturum; oturum.oturum(80)'` çalıştırıldı. Altıncı adım geçti, yedincide aynı `KeyError: 'id'` oluştu. Aynı girdilerde ilk iki çerçeveyi ayrı okuyunca önce `ana.kem` için boş tanı listeli `textDocument/publishDiagnostics` bildirimi, sonra `{"jsonrpc":"2.0","id":7,"result":[]}` yanıtı geldi. [Sunucu](../../selfhost/codegen.kem#L43325) kaydedilen belgeyi yeniden inceliyor. [Dalga 159 istemcisi](../../tests/lsp159/komsu.py#L40) yanıt gelene dek yayınları ayrı doğruluyor. Bu istemcinin altı sınaması aynı ikiliyle geçti.

İlgili test ve sunucu dosyaları tabanla aynı. Düzeltme alanı `tests/girdi98/oturum.py`. Sorgu yanıtına kadar bildirimlerin hedefini ve içeriğini denetlemek gerekiyor. Dalga 166 bu dosyayı veya derleyiciyi değiştirmiyor.
