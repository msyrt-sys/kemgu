# G191 · Aynı iddiayı bir taramada bir kez ölçme

`python3 -B tools/kosucu/genis116.py --plan` ortak işleri çalıştırmadan listeler. `python3 -B tools/kosucu/genis120.py` sıralamayı, tek hedef çağrısını ve her eksik önkoşulun yeniden seçilmesini sınar. 318 satırın tamamı korunur. Yalnız aynı çağrıda başarıyla bitmiş ve atlama bildirmemiş önkoşullar paylaşılır. Önceki bir TSV satırı bu yetkiyi vermez. Ortak işin adı tüketici satırında bulunur. Tüketiciye yazılan süre kalan işin süresidir.

| İddia | Önce, adları ayrı ayrı ölçerken | Sonra, aynı çağrıda tümü başarılıysa |
|---|---|---|
| Dalga 43 · ayarlar, oturum, çöp, GOP, tarayıcı, galeri, görev, arama, etkiler, kısayol, bildirim, kilit ve ARM dosyaları | Yaprak, kapılar ve kılavuzda üçer kez | 13 yaprak birer kez. Profil, baskı, çökme ve envanter de birer kez. Dalga 42 kılavuzu paylaşılır. Dalga 28 denetimi ve iki şemsiyenin ek işleri kalır. |
| Dalga 62 · düzen, etkileşim ve belge | Üç yaprakta 5 + 5 + 7 kip, şemsiyede aynı 17 kip | 17 kip birer kez. Elle çağrılan şemsiye ve özel kip seçimi korunur. |
| Dalga 53 ve 56 · ARM tutamaçlar ve LLVM | Aynı korpus iki kez, IR eki ve ilk açılış birer kez | Önce 56'nın `--ir` çağrısı. Başarılıysa 53'ün ilk açılışı kalır. Başarısızsa 53'ün iki bölümü de koşar. |
| RTC · on ayrı açılış | On yaprak ve stres şemsiyesinde 20 açılış | On yaprak birer kez. Program 15’in tam oturumu ayrı kalır. |
| Dalga 59–63 · tarayıcı envanteri, kılavuz ve güvensiz kullanım | Bağımsız çağrılarda 59, 60, 61 üzerinden 60, 62 ve 63 için envanter ile belge beşer, güvensiz denetimi dört kez | 59 envanter ile belgeyi, 60 güvensiz kullanımı birer kez denetler. 61, 62 ve 63’ün kendi birimleri kalır. |

## Süre

- [Servis kaydında](codex120_genis.tsv) Dalga 62'nin üç yaprağı 79,874 + 95,356 + 150,671 = 325,901 sn. Aynı 17 kipi yeniden koşan şemsiye 329,855 sn. Planın kaldırdığı ölçülmüş iş bu ikinci koşu. Şemsiyeyi çözmek için kalan make başlangıcı bu sayıya dahil. Bütün takımın yeni süresi ölçülmedi.
- On RTC yaprağı 109,235 sn, yeniden on açılış yapan `calistir_bm_x86_rtc_stres` 78,479 sn sürdü. Bu ikinci iş ve Dalga 62 birlikte 408,334 sn tutuyor. İki şemsiyede de yeniden çağrı gerekmiyorsa `make -n` kalan konuk sayısını sıfır gösteriyor.
- Tek make sürecinde 61 zaten 60’ı paylaşabiliyordu. Bu durumda eski dört envanter, dört belge ve üç güvensiz kullanım çağrısı 4,82 sn sürdü. Aynı makinede yeni üç komut toplam 1,62 sn sürdü. Kazanç bu örnekte 3,20 sn. İki sırada da dönüş kodu sıfır.
- Dalga 43’te kısmen kırmızı ölçümlerin sürelerini toplayarak kazanç çıkarmadık. ARM ağ kapısı başka bir süreçte farklı imajlar da sınar. Onun ölçümüne, özel RTC stres sayısına ve farklı süreli yük deneylerine dokunulmadı.

Önkoşul grafiğinde dokuz tüketicinin toplam 49 bağı var. Bunların bir kısmı zaten toplu make çağrısında ortaktı. Değişiklik özellikle her satırı ayrı bir süreçte ölçen G191 içindir. [Dalga 116 karşılaştırması](codex116_yinelenen.md) kâhinlerin eşdeğerlik gerekçelerini verir.
