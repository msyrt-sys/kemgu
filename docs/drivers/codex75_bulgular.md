# Dalga 75 · H5 bulguları

## Derleyici

C75 numarası gerektiren C/self farkı bulunmadı. İki derleyici aynı
Türkçe Q karakterlerini ve aynı PXE işaretlerini üretti. Geçici
tablo değişikliğini de aynı biçimde gösterdi.

## Deneyin sınırları

- İlk PXE denemesinde disk olmadığı için konuk hata bildirdi. Boş bir
  NVMe imajı eklenince kesme yolu görüldü, hata kayboldu. Yazma,
  doğrulama ve silme deneyi ağdan gelen RAM diskinde kaldı.
- Türkçe Q denemesinde tırnak içindeki dikey çizgi bile kabuğun boru
  yolunu etkinleştirdi. Ekran aynasında girdi doğruydu. Ham satırı
  `oku x` ile alıp `echo $x` ile göstermek klavye denetimini komut
  ayrıştırıcısından ayırdı.
- QEMU kısa koşusu fiziksel G6'da 24 saatin kanıtı değildir. Seri
  sayaçların yanı sıra bağımsız TCP istemci sonucu da gereklidir.
  Kullanıcı heap sayacı canlı süreçlerin eşlenmiş alanını ölçer.
  Çekirdeğin tam blok kaybı için ham eğim ve tepe sınırı geçerlidir.

## 1.0 sonrası

Tırnak içinde boru işlecinin komut ayrıştırmasına etkisi ve süreç
içindeki tahsislerin ayrı ölçülmesi ayrıca incelenebilir.

## Önerilen LOOP güncellemesi

H5 için QEMU'da imzalı PXE açılışından sonra eşzamanlı TCP yankısı,
süreç ve RAM disk deneyi ile Türkçe Q seri ve piksel denetimi var.
G6 kabulü için tek açılış kaydını ve 24 saatlik DAYANIM kaydını
ayrı değerlendirin. Başlangıç ve bitiş TCP sayaçlarının farkını
istemcinin doğruladığı bağlantı sayısıyla karşılaştırın.
