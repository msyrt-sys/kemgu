# xHCI olayları

Enumerasyon ve denetim aktarımları için bir bekleyen işlem vardır. Sürücü DMA döngü bitini doğrular, TRB’yi tekrar okur ve aşağıdaki kararı verir. Devam eden her yolda ERDP yeni tüketici konumunu gösterir.

| Tür | xHCI 1.2 | KEMGU davranışı |
|---:|---|---|
| 32 | §6.4.2.1 Transfer | Beklenen TRB adresi, yuva ve uç eşleşirse aktarımı tamamlar. Başka yuva ve Stop Endpoint’in 26/27 kodları yabancı olay sayacını artırır. Diğer kimlik uyuşmazlıkları hatadır. |
| 33 | §6.4.2.2 Command Completion | Komut halkasındaki beklenen adresle eşleşmesi gerekir. Beklenmeyen komut tamamlaması kimlik hatası üretir. |
| 34 | §6.4.2.3 Port Status Change | Port numarası ve başarı kodu doğrulanır. Olay tüketilir, bekleyen işlem sürer. |
| 35 | §6.4.2.4 Bandwidth Request | KEMGU bant genişliği müzakeresi başlatmaz. Başarılı bildirim sayılır. |
| 36 | §6.4.2.5 Doorbell | Sanallaştırılmış aygıtın doorbell bildirimi sayılır. |
| 37 | §6.4.2.6 Host Controller | Denetleyici hata yolu tür, yuva, uç ve kodu bildirir. Kod 21 olay halkasının dolduğunu gösterir. |
| 38 | §6.4.2.7 Device Notification | Eşzamansız aygıt bildirimi sayılır. |
| 39 | §6.4.2.8 MFINDEX Wrap | Mikroçerçeve sayacının sarması sayılır. |

Bildirimlerin beklenmeyen tamamlanma kodları hata üretir. Tür 32 ve 33’ün olumlu örnekleri QEMU’nun kaydından gelir. HP Pavilion x360 kaydında tür 32, yuva 2, uç 1 ve kod 27 görüldü. Diğer zamanlamalar enjeksiyonla sınanır. [Intel xHCI belirtimi, §6.4.2](https://www.intel.com/content/dam/www/public/us/en/documents/technical-specifications/extensible-host-controler-interface-usb-xhci.pdf#page=472)

### Uç halkaları ve bağımsız ölçümler

Aynı USB yuvasında birden fazla IN ucu bulunabilir. DCBAA üzerinden okunan Slot Context ve her DCI için Endpoint Context, aktarım halkasının fiziksel adresini verir. `calistir_x86_usb_cok_uc` QMP ile bu adresleri ölçer. Klavyeyi ve depoyu aynı hub arkasında kullanırken CCID'nin bulk-IN ve interrupt-IN uçlarının ayrı halka kullandığını sınar.

`calistir_x86_usb_matris` iki xHCI modeli, USB sınıfları ve hub derinlikleriyle on topoloji çalıştırır. `calistir_x86_usb_cikar_tak` çalışan konuktan USB aygıtlarını çıkarır. Çıkarılan disk nesli eski bağın başka bir diske yazmasını engeller. Sabotajların somut sonuçları [envanterde](KEMGU_OS_Sabotaj_Envanteri.md) yer alır.
