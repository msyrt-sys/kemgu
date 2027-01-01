# Dil sahibinin kararını bekleyenler

Her satır **kural** sınıfında. [Ölçüm tablosundaki](tarama.md) G numaraları
[221 tanıklarına](../../../tests/yama221/ornekler.py) gider. Dil, sahiplik,
tip denetimi ve bellek korumaları için değişiklik uygulanmadı.

| Örnek | Seçenekler | Öneri |
|---|---|---|
| C185/216/226, görevden dönen dizi veya paylaşılan girdi | Kopyala veya son katılmaya kadar takma adları izle | Kopyalamayı koru. Ömür ispatı olmadan bölge serbest bırakma |
| C187/215/237, metne çevrildikten sonra diziye yazma | Kopyala veya kaçmayan depoyu devret | İlk yazma önceki metni değiştirmemeli. Depo devrini sahiplik incelemesine bırak |
| C200/204/217/237/264/265, x[i+1] ve iki ham okuma | Tekil denetimler veya aralık ve ayrıklık kanıtı | İlk panik, önceki yazmalar ve gözlenebilir okumalar korunsun |
| C206, yerel ilk ile genel ilk | G004 için ad arama veya etkin bağ | İşlev değeri yeniden atamasını da sınayarak etkin bağı seç |
| C214/220, x0 ve bilinmeyen bozulan | Arka uca bırak veya hedefte doğrula | Önce kabul edilen yazımlar ve nesne üretimi birlikte kaydedilsin |
| G398/411/417–421, tamam([1, 8589934599]) | İçten çıkarım veya dış bağlam | Alıcı, yük ve argüman genişliklerini birlikte incele. Sessiz daralma kabul edilmesin |
| G412/422, yerinde çağırılan kapanış ve Cift | Kurucuya beklenen tipi taşı veya belirsizliği reddet | Dört kapanış ve iki yapı ön yüzden geçip Clang'da duruyor. İmza ve alan yerleşimi birlikte doğrulansın |
| G415/424/524, doğrusal desen ve sonsuz kapanış | Kapsamı ya da düşen yolları değiştir veya reddi koru | G006 ve L001 karşı örnekleriyle ayrı sahiplik incelemesi yap |
| G423/523, boş dizi veya zıt sonuç kolları | Bağlam iste veya kolları birleştir | İki T014 altın tanısını ve geniş hata yükünü birlikte değerlendir |
| G427, bağlamsız çeşit | T014 ekle veya mevcut kabulü koru | 42 dönen örneği yeni ret kararı olmadan değiştirme |
| G520, *(&bir()) | Açık tip iste veya varsayılan genişlik seç | 520m metin ataması da etkilendiğinden denetim ve üretim aynı kararı vermeli |
| C239, aynı baytlı iki çeşit dosyası | Dosya kimliği veya içerik kimliği | Ayrı dosyayı aynı dosyanın iki yolundan ayır. Son LF tip kimliğini değiştirmesin |
