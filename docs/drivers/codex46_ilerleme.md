# Dalga 46 ilerleme kaydı

## Ö1 — HP x360 ürün düzeltmelerinin denetimi

`72949f3f` (D-879) Dalga 46'nın tabanında bulunuyor ve istenen dokuz ürün düzeltmesini içeriyor. Bu düzeltmeler için yeniden taşıma gerekmedi. `donanim/tani` dalındaki yerel tanı commit’leri alınmadı.

GPT yedeğinin fiziksel imaj sonundan önce kalması, sıfır paketli eşzamanlı uç, bağlantı beklemesi, bileşik aygıtta uç halkaları ve başka yuvadan gelen olay mevcut birim kapılarında iki derleyicide geçti. `0x21` için hatalı HID tanımlayıcısının CCID arayüzünde atlanıp HID arayüzünde reddedilmesini ve aynı yuvanın `Stopped` (26) olayının komut tamamlanmasından önce tüketilmesini ekledim. Her değişiklik, ilgili koşul kaldırıldığında iki derleyicide de kırmızı verdi. Ham sonuçlar `build/dalga46/o1-*.log` altında.

QEMU xHCI, HP'deki USBLEGSUP üretici yazılımı sahipliğini modellemiyor. Gerçek sahiplik devri bu koşumda ölçülmedi.

`make -j3 --output-sync=target calistir_x86_usb_matris calistir_kem_os_pc_matris` geçti. QEMU matrisleri iki xHCI denetleyicisini, CCID ve eşzamanlı ses aygıtlarını, GPT/MBR imajlarını ve COM1 olan/olmayan konukları kapsadı. Ham çıktı `build/dalga46/o1-qemu.log`.

## Ö2 — M900 Tiny kimliği ve PCI raporu

Rapor, SMBIOS üreticisi `LENOVO` ve makine tipi `10FL` olan sistemi M900 Tiny olarak tanıyor. PCI kimliklerine ürün adı eklendi. Intel SATA, AHCI ve RAID sınıflarıyla raporlanıyor. RAID kipindeki denetleyici için AHCI bağlamama nedeni yazılıyor.

`make -f tests/drivers/Makefile.drivers dalga46-m900` iki derleyicide geçti. QEMU testinde `LENOVO` ve `QEMU` üreticilerine aynı `10FL0001US` değeri verildi ve tüm PCI işlevlerinin bağlanma satırları denetlendi. Birim testinde üretici koşulu kaldırılınca iki derleyici de çıkış 7 verdi. Ham QEMU çıktısı `build/dalga46/o2-qemu.log`.
