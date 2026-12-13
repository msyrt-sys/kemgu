# Dalga 41 bulguları

## C41-001 — Dolu hedefin korunması

`kur --onayla` mevcut bölümler veya tanımlanamayan ham veri bulunduğunda yazmayı reddeder. Boş hedef ve aynı USB'den yarım kurulumun yeniden denenmesi desteklenir. Mevcut bölümleri koruyarak boş bir aralığa kurulum için eski GPT girdilerinin ve iki kopyasının ayrı bir işlemsel güncelleme yoluna ihtiyacı var. Kâhin NVMe imajındaki tanık baytların ve imaj SHA-256 değerinin değişmediğini iki derleyicide ölçtü.

## C41-002 — İlk açılışta ayar dizini ve açılış günlüğü

Boş iç diske kurup USB'siz açtıktan sonra `ayarlar` çalıştırılınca iki derleyicide `dizi sinir ihlali (i=-1, boyut=3)` çıktı. İlk açılışta ayar dizini yazımı FAT32'yi kirli bırakıyordu. Açılış günlüğü bunu görünce veri bölümü sırasını `-1` yapıyordu. Dizin yazımı açılış günlüğünden önce kalıcılaştırıldı ve ayar komutu geçersiz bölüm sırasını açık hatayla reddediyor. C ve öz tanılar `build/dalga41/ayar-duzenle-c-tekrar.log` ve `build/dalga41/ayar-duzenle-self-tani.log` altında.

## C41-003 — Bölünmüş tam takımda aralıklı QEMU hataları

Bölüm 10'un ilk denemesinde ağ koşucusunun SNTP kâhini 3.594.974.001 µs ölçtü ve beklenen 3.600.000.000 µs değeri için 5.000.000 µs sınırını 25.999 µs aştı. Yerel koşucuda aynı kapı iki derleyiciyle üç ayrı koşumda geçti. İkinci denemede SNTP yeşildi. Ağ koşucusunda `calistir_kem_os_ayristirici` ilk konuk komutunun `a` tuşu için sekiz saniyelik tüketim sınırına ulaştı. Bu kapı üç yerel tekrarda ve üçüncü bölünmüş koşumda geçti. Üçüncü denemede ağ koşucusundaki `calistir_bm_x86_program15`, `baslat hesapla (2+3)*4` satırında `HATA usb okuma araligi` verdi.

İkinci ve üçüncü denemenin yerel parçaları çıkış 0 verdi. Üç denemenin arşivleri sırasıyla `build/dalga41/ara10-ilk.log`, `build/dalga41/ara10-ikinci.log` ve `build/dalga41/ara10-ucuncu.log` altında. Ağ koşucusunda görülen hataların ortak nedeni doğrulanamadı.

## C41-004 — Bölüm 15 tam takımında tekil klavye zaman aşımı

İlk bölünmüş koşumda yerel kapılar geçti. Ağ koşucusundaki `calistir_bm_x86_kaynak_cocuk_bolum_self_6`, `c` tuşunun tüketildiğini sekiz saniyede gözleyemedi. Aynı hedefin üç yalıtılmış tekrarı ve sonraki bölünmüş tam takım geçti. Başlangıçtaki kırmızı `build/kosucu/run-wp667y9d/kosucu/make.log` içinde, tekrarlar `build/dalga41/ara15-kaynak-tekrar-*.log` altında.

## C41-005 — İş yüklerinin ilk kullanımda ayırıcı sınırını büyütmesi

Bölüm 14’te C derlemesi 200 SSH exec oturumu sırasında sınırı 2.623.952 bayttan 13.510.896 bayta taşıdı. Son artış 110. oturumda ölçüldü. Öz derleyicide SSH sırasında 4.056.544 bayttan 4.712.384 bayta çıktı ve 10. oturumdan sonra sabit kaldı. İki derleyicide de son aralıktaki artış tur başına sıfır bayttı. Boş fiziksel çerçeve sayısı ve etkin süreç yuvaları koşum boyunca değişmedi. Ölçüm ayırıcının üst sınırını gösterir. Canlı nesne boyutları ölçülmediği için artışın nesne düzeyindeki dağılımı belirlenemedi.

## C41-006 — Son tam takımda kapı seçici tablosu

Şifreli veri bölümünün yeni geçişli bağımlılıkları kapı seçici tablosunu eskitti. İlk son tam takımda `calistir_kapi_secici` üretilmiş tablonun kaynak grafiğiyle ayrıştığını bildirdi. `python3 -B tools/kapi/kapi_haritasi.py --yaz` ilgili satırı yeniledi. `make calistir_kapi_secici` yeniden geçti.

## C41-007 — Sabit süreli mantıksal dönüşte IR paritesi

`calistir_baremetal_diff`, ilk son tam takımda x86 kabuk ve blok birimlerinin `stdlib::kripto::sifre` sarmalayıcısından üç farklı dönüş imzası ürettiğini gördü. En küçük örnek `build/dalga41/c41-007.kem` altında. `genel işlev durum(x: tam32) -> sabitsüre<mantıksal> { ver sabitsüre_olustur(x==0); }` işlendiğinde C `define i1 @durum` ve öz derleyici `define i32 @durum` yayımladı. Komutlar `build/kemgu --mimari x86_64-none --llvm build/dalga41/c41-007.kem` ve `build/codegen --mimari x86_64-none build/dalga41/c41-007.kem`.

Sürücü aynı etiketi doğrulayan ve başarıyı `tam32` durum koduyla bildiren bayt çekirdeğini doğrudan çağırıyor. Negatif QEMU senaryosu değiştirilmiş şifreli sektörü aynı doğrulama hatasıyla reddediyor.

Düzeltilen kaynakla `make calistir_baremetal_diff` 42/42 geçti. Ardından şifreli kurulum, kesintiden sonra yeniden deneme ve konakta bağımsız AEAD çözme iki derleyiciyle tekrar geçti. Günlükler `build/dalga41/c41-007-parite.log`, `build/dalga41/ek1-abi-son.log` ve ilk tam takım için `build/dalga41/son-takim-ilk.log` altında.

## C41-008 — Koşucuda kesinti kapısının klavye beklemesi

Son tam takımın 15 dk 20 sn süren bölünmüş denemesinde ağ koşucusundaki `calistir_bm_x86_v1_kesinti`, `calistir` komutunun `c` tuşu için sekiz saniyelik tüketim sınırına ulaştı. Konuk çalışıyordu. Yerel kapılarda make hatası görünmedi. Disk denetimi önceki IR tanısının çalışma dizinini gördüğü için yerel sonuç çıkış 1 verdi. Tanı dosyaları `build/dalga41/tani-c41-007` altında korundu. Tam koşum günlüğü `build/dalga41/son-takim-tus-ilk.log` altında.
