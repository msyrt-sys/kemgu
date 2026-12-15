# Dalga 46 ilerleme kaydı

## Ö1 — HP x360 ürün düzeltmelerinin denetimi

`72949f3f` (D-879) Dalga 46'nın tabanında bulunuyor ve istenen dokuz ürün düzeltmesini içeriyor. Bu düzeltmeler için yeniden taşıma gerekmedi. `donanim/tani` dalındaki yerel tanı commit’leri alınmadı.

GPT yedeğinin fiziksel imaj sonundan önce kalması, sıfır paketli eşzamanlı uç, bağlantı beklemesi, bileşik aygıtta uç halkaları ve başka yuvadan gelen olay mevcut birim kapılarında iki derleyicide geçti. `0x21` için hatalı HID tanımlayıcısının CCID arayüzünde atlanıp HID arayüzünde reddedilmesini ve aynı yuvanın `Stopped` (26) olayının komut tamamlanmasından önce tüketilmesini ekledim. Her değişiklik, ilgili koşul kaldırıldığında iki derleyicide de kırmızı verdi. Ham sonuçlar `build/dalga46/o1-*.log` altında.

QEMU xHCI, HP'deki USBLEGSUP üretici yazılımı sahipliğini modellemiyor. Gerçek sahiplik devri bu koşumda ölçülmedi.
