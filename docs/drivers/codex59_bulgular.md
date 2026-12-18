# Dalga 59 bulguları

Görev metni 10 ana madde içeriyor. Bölüm eşlemesi ilerleme notunda.
Teslim dalı kullanıcı talimatındaki codex/dalga59. Başlangıçta
build/tarayici_serisi_plani.md yoktu. T1 kapsamı için görev metni esas alındı.

## İlk ara koşudaki bağlantı eksikleri

Bağımsız alt make hedefi kök kapı grafiğine girmiyor. test/kullanici
altında eklenen her kaynak için sıfır olsa da envanter kaydı gerekiyor.
Testler tests/drivers/uygulama jokerine taşındı, yüzey haritası üretildi
ve sıfır kayıtlar eklendi. İkinci koşu geçti.

Toplu test-drivers ayrıca görevde yasaklanan dalga44-e1000e, dalga44-igb,
dalga44-rtl8139, dalga45-bellek-kisa ve dalga46-kabuk-yuk hedeflerini
çağırıyor. Bunlar tetiklenmedi. Dalga 59 alt takımı ayrı çalıştırıldı.
