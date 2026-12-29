# Dalga 167 · Geniş takımın 60 kırmızı hedefi

## Koşum ve sınıflandırma

Taban `5d9cdc6d0`. Hedef adları ve ilk belirtiler salt okunur `~/k116g_kirmizi.txt` dosyasından, ilk dönüş kodları ve süreler `~/k116g_ara.log` sonundaki tarif tablosundan geldi. Her hedef için yerel komut `make -j1 -f Makefile -f tests/drivers/Makefile.drivers HEDEF`. Süre derleme ve önyüklemeyi de içerir. Yerel konak aarch64, x86_64 konukları TCG ile çalışıyor. İki makinenin duvar süreleri hız kıyaslaması için kullanılamaz.

Önce ve sonra sütunlarında sırasıyla dış koşucunun ve son yerel denemenin **dönüş kodu / saniye** değeri var. Sınıf, ilk başarısız denetimin açıklaması. Ekran sınıfı renk, odak ve diyalog sırasını da kapsıyor. İlk belirtiyi aşan her senaryoda kalan adımlar da izlenmiştir.

## Ekran denetimleri

[Bağımsız model](../../tests/qemu/gorunum139.py) ortak pencerelerde başlığı, metin alanını, durum satırını ve kapatma düğmesini ayrı hesaplıyor. Örneğin 1280×800 ekranda ilk terminal hücresi (104, 128), ikinci pencerenin ilk hücresi (120, 160). İkinci pencerenin durum satırı 608, onun hemen üzerindeki EFI açıklaması 592. Sınama, glifleri PSF yazı tipinden çiziyor. Konuk karesi karşılaştırma girdisi, beklenen konumların kaynağı hesap modeli. Sabit konum istisnaları yalnız kaldırılan çağrılar kadar azaltıldı.

Yazılan komutta ilk iki istem hücresinden sonra tek fiziksel satır çizgi var. Düzenle satır numarası ayracı, metnin altıncı hücresinden yalnız ilk piksel sütununu örter. Boşluk dışındaki karakterlerin kalan pikselleri de sınanır. Görünür ayar satırları hesaplanırken 3, 8 ve 13 öncesindeki grup aralıkları hesaba katılır.

## Araçlar ve kalıcı denetim

- [Senaryo kapısı](../../tests/drivers/senaryo167/denetle.py) disk güncelleme ve ses betiklerini ayrı, yalıtılmış Python süreçlerinde yükler. Diğer girişleri koşum yollarıyla yükler. Üst düzeyde konuk açan eski betiklerde tam dosyayı derleyip üst düzey içe aktarmaları yürütür. Make tariflerindeki adları kabuk dalları, dosya adları ve argparse seçenekleriyle eşleştirir. Dinamik ve keyfî kabuk kodu için genel amaçlı bir Make çözümleyicisi değildir.
- [Konak önkoşulları](../../tests/qemu/konak167.py) Java araçlarını PATH, JAVA_HOME ve JDK dizinlerinde, ARM aygıt yazılımını alternatif EFI dizinlerinde arar. Eksiklikte adı ve ATLANDI iletisi yazılır. Koşucu önkoşul yüzünden atlanan satırların sayısını ve her satırı özetler. Korpus içindeki koşullu RAM deneyi bu sayıya girmez. Beş birim sınamasından biri Java, keytool, xorriso ve iki EFI eksikliğini gerçek betik girişlerinde deniyor. Bu beş durumda da sıfır çıkışı, hedef adı ve tek ATLANDI kaydı doğrulandı.
- [Yerleşim karması](../../tools/kosucu/yerlesim167.py) yaş kaydının ayrıştırıcısını kullanır. Son ölçümün commit’indeki gorunum139.py, masaustu.kem ve pencere.kem ile çalışma ağacındaki aynı üç dosyayı SHA-256 ile karşılaştırır. İşlevlerin kullandığı sabit ve yardımcıları kaçırmamak için dosyalar bütün olarak alınır. Bunun bedeli yerleşim dışı değişikliklerde de uyarı olabilmesidir.
- [Make bağlantısı](../../tests/drivers/mk/167-senaryo.mk) yaş denetimiyle birlikte uyarır. Birleştirme öncesi zorunlu kontrol için `make yerlesim167_teslim` çalıştırılmalı. Kayıt yoksa, son sonuç başarısızsa, kayıtlı kaynak okunamazsa veya karma farklıysa bu hedef reddeder. Mevcut kayıt yalnız başlık içerdiğinden zorunlu kipte betik 1 döndü. Yaş kaydına geniş takım çalışmış gibi satır eklenmedi. Bu yerel hedefin zorunlu birleştirme kuralına bağlanması entegrasyona aittir.
- [Bozma deneyleri](../../tests/drivers/senaryo167/bozma.py) ayrı alt süreçlerin dönüş kodu ve iletisini birlikte doğrular. Eksik modül 1 ve “Senaryo yüklenemedi”, geçersiz ad 2 ve “Bilinmeyen QEMU senaryosu”, eski (72, 92) istemi 1 ve “modelle çelişen sabit konum”, başarılı dönüşü koruyup iletiyi susturma 1 ve “Sessiz atlama” verdi.

## C167-001 · Kural sabotajında eski ölçüm tablosu

[Önceki bulgu C164-001](codex164_bulgular.md) sürüyor. `KURAL_IS=1 make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_kural_sabotaj` ile 22.056 tanı/bağımlılık ve 2.519 IR bayt eşitliği geçti. 672 noktanın 652’sinden iz geldi. 142.445 tekil deneyde 538 yakalanan, 63 gizli, 20 izsiz, 17 aynı ve 34 değişen nokta ölçüldü. Ardından ilk tablo eşitliği hem dışarıda hem yerelde 475 farklı satır bildirdi.

En küçük denetim için [işaretleyicinin](../../tools/kural/isaretle.py) `isaretle(KAYNAK.read_text(encoding="utf-8"))` sonucunun ikinci öğesindeki kimliklerle [sabit nokta tablosunun](../../tests/kural/noktalar.tsv) ilk sütununu karşılaştır. Beklenti aynı küme ve aynı sayılar. Tabloda 641 kimlik, ölçümde 672 kimlik, kesişimde 594 kimlik var. Yalnız tabloda 47, yalnız ölçümde 78 kimlik bulunuyor. Örneğin 4902395, g003_deger içindeki yeni G003 noktası. Ortak 1011179658 için de sayı 354’ten 408’e çıktı. Beklenti dosyası bu görevin dışında. Derleyici davranışını veya referans çıktısını değiştirerek eşitlik sağlanmadı.
