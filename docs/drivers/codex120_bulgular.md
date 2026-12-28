# Dalga 120 bulguları

İmzalı kabul imajında altı uygulamanın 21 çizim adımı dört QEMU çözünürlüğünde bağımsız kâhinle eşleşti. Geniş taramanın son 105 hedefindeki sekiz kırmızının yedisi yerel tekrarda geçti, biri kapsam dışındaki kural tablosunda durdu. Fiziksel G6 kabulü henüz ölçülmedi.

## H6 · Ölçüm sınırları

İlk denemede Ayarlar menüsünde aşağı ok ilk satırı seçti. İkinci satırın seçili olduğu varsayımı yanlıştı. Son deneyde F1 ile Ağ sekmesini açıp seçili sekme başlığını doğruluyoruz. Dosyalar üzerinden dört renkli PNG açılıyor. Terminal komut çıktısı, Düzenle içeriği ve görev yöneticisinin F2 ile değiştirdiği bellek aralığı ayrıca ölçülüyor. Dört çözünürlük ve iki renk düzenindeki dolgulu örnekler konukta RAM üzerindeki GOP okuyucu deneyidir. Dört boyutta gerçek QEMU GOP üzerinden de tam oturum denendi.

On dakikalık imajda 54 kez aynı sıra çalıştı. 601.021 ms sonunda 1.134 bölge eşleşti, boş sayfa sayısı değişmedi. Konuk ve QMP yazma sayaçları sıfırdı. [İmaj ve günlük komutları](codex120_g6_kosu.md).

## H1 · Geniş tarama

[Hizmetin 318 hedeflik ham tablosu](codex120_genis.tsv) 304 yeşil, 14 kırmızı ve sıfır atlama içeriyor. İlk 213 kayıt önceki tabloyla bayt bayt aynı. Son 105 kayıtta 97 yeşil, sekiz kırmızı var. Yerel tekrarlar aşağıda ayrı verildi.

- İlk 213 hedefin altı kırmızısı [Dalga 116](codex116_bulgular.md) kaydındadır. Ölçümün işlem kodlarını yeniden yazmıyoruz.
- 217. hedef `dalga56-oz` için ortam ve süre kalibrasyonu. [Dalga 108](codex108_bulgular.md) ilk aşamayı 218,58 vCPU saniyesinde gözlemişti. İlk aşama 88,5 vCPU saniyesiyle kendi hızını ölçemiyordu. İlk bütçe artık 6 sn/KiB, ikinci bütçenin katsayısı konukta ölçülüyor ve 10 ile sınırlı. İki duvar tavanı da etkin bütçenin dört katı. Yerel sonuç 315,43 ve 1.274,00 vCPU saniyesi. Beklenen T002, tahsis reddi, 42 dönüşü, IR konumu ve FAT dosyaları değişmeden doğrulandı. Bu çalışma doğruluğu sınar. Eski 32,71 saniyelik ölçüme göre yavaşlama ayrıca izlenmeli.
- 222. hedef `dalga57-derle` için bayat beklenti. Serviste `tests/kural/noktalar.tsv` ile simetrik fark 56, bu dalda 40 satır. Ayrı raporda 639 noktanın kimliklerini ve yedi diğer sütununu karşılaştırdık. Yalnız 20 noktada altıncı sütun (dosya sayısı) değişiyor. İlk tanıklar ve sınıflar aynı. Örneğin DIZI_AL için dizi_islem_ad 350 ve 351. 97dbe635 sonrasında derleyici ve korpus değişti. İzinli alan dışında kalan tabloyu güncellemedik ve denetimi atlamadık. Boru kapısı aynı `dalga57_derle.py` deneyini ayrıca çalıştırdı ve 42 dönüşüyle beş ret geçti. Kural tablosu kontrolü hâlâ kırmızı.
- 226, 229, 235, 247, 259 ve 268. hedefler sırasıyla `dalga58-yuzey`, `dalga59-envanter`, `dalga60-envanter`, `dalga61-envanter`, `dalga62-konak`, `dalga63-konak`. Altısı da aynı iki üretilmiş dosya yüzünden durmuş. Bunlar `tools/kapi/surucu_kapilari.tsv` ve `belgeler/KAPI_YUZEY_HARITASI.md`. Ortam sınıfındaki altı hedef, güncel haritalarla tek make çağrısında 51 saniyede geçti.
- Seçili koşuda ARM64 ön uç imajı 64 KiB IR alanını kaynak için de ayırınca salt okunur bölüm 0x540f4927'ye uzandı. Kâhindeki ayrı 2.599 baytlık kaynak alanıyla son bölüm 0x540e6050'de bitiyor. 0x540f0000 üst sınırı, W^X ve 65.536 baytlık IR kapasitesi değişmedi. Dört hedef, 15 biçim reddi ve 123 program hem tekil hem seçili koşuda geçti. Bu bir deney yerleşimi hatasıydı. Yeni bir derleyici kusuru doğrulanmadı.
- [Tekrarlar ve ölçülen süre](codex120_yinelenen.md). Atlamalı veya başarısız bir önkoşulun süresini kazanım olarak saymıyoruz.

## H2, H5, H7 ve H8 · Kullanıcıya yansıyan sınırlar

- C110-001 programı bugün 8 yazıp sıfırla çıkıyor. D-1242 sonrasında ASCII geçici çözümünü kaldırdık. C81-003 için `'ç' olarak tam32` sonucu 195. Çok baytlı sabitlerin taşınabilirliği hâlâ vaat edilmiyor. C81-005'te `işlev f(x: Dizi<tam32, tam32>) {}` boş ileti yerine P318b ve konum veriyor. C81-006'da tek öğeli dizinin ikinci öğesi panik üretiyor. Otomasyonda sınıf ve kodu kullanma önerisi geçerli.
- C92-001 için küçük USB imajında `wc` yardımda görünmüyor. Doğrudan çağrı ve yardım isteği aynı eksik program yanıtını veriyor. Temiz kurulumda ayrıca yerleşik `cat` çalışırken `yardim cat` sorgusunun kedi.elf aradığı görüldü. Yardım ve tamamlama için yerleşik komut her imajda görünür hale getirildi. Süreç olarak başlatma ve `kedi` sorgusu için ELF koşulu değişmedi. Kurulum, yedi adım ve PXE hizmeti farklı imajlara ait. [Komut dökümü](codex120_komutlar.md) bu ayrımı gösterir.
- Dört dinleyici ve 16 açık TCP akışı denenen yüktür. Uygulamanın mutlak sınırı olarak verilmedi. ARM konukta yerel SSH sunucusu için kanıt yok. [Sekiz saatlik eski ölçüm](codex107_bulgular.md) iki sanal mimaride 1.921'er turdu. Yeni fiziksel kabul yerine kullanılamaz.
- `calistir_pi_kuyruk` iki imaj arasında yalnız 24 DC/DSB çiftinin kaldırıldığını doğruladı. Ürün de deney de QEMU'da 32 turda sıfır kayıp, yineleme ve sıra hatası verdi. H7'nin fiziksel kartta kırmızı sabotaj gereği açık.
- Kitabın tanı sıklığı testinde 20. sıradaki kodun sayısı 28, LR002'nin sayısı 25, T003'ünki 57. LR002 örneği ve düzeltmesi tek kullanımlık değerler dersine taşındı. Sık hatalar dersindeki yeni çarpma örneği sayıyla metni ayırıyor. Test eşiği değişmedi.

## 1.0 sonrası

Ek öneri yok.
