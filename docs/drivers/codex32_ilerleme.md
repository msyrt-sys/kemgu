# Dalga 32 ilerlemesi

## 1. TCP pencere ölçeği ve zaman damgası

- Pencere ilanları sıra ve ACK numarasına göre kabul ediliyor. Ölçekleme
  yalnız iki uç da SYN'de teklif ettiğinde uygulanıyor. Zaman damgası
  anlaşmasında PAWS başlangıç damgasını hemen kullanıyor. Geçersiz ACK
  damgayı değiştiremiyor. Gecikmeli ACK kapsadığı ilk kesitin damgasını
  yankılıyor. Başlık hedefe sığmazsa gönderim durumu korunuyor.
- E1000 ile 64 MiB ölçekli aktarım, C derleyicisi, saniye: önce 4,556 ·
  4,631 · 4,558, sonra 4,716 · 4,781 · 4,720. Medyan 4,558 → 4,720 sn.
  Altı QEMU koşumu, kapatılmış pcap ve eş tarafında aynı SHA-256'yı verdi.
- `calistir_bm_x86_tcp_secenek` C ve öz derleyiciyle geçti. Her turda
  ölçek ve zaman damgası, toplu ACK gerilemesi ve VirtIO ağ üzerinden
  64 MiB aktarım doğrulandı. Üç TCP birim kapısı iki derleyiciyle geçti.
  `calistir_chatgpt_kopru` kart ile 200 testi doğruladı. T045 taraması
  960 dosyada 0 ihlal saydı.
- Son ACK'nin sıra denetimini kaldırınca TCP seçenek birim kapısı C'de
  çıkış 17 verdi. Eski çekirdekte yeni QEMU kâhini de ilk damga 814
  yerine 815 yankısını yakaladı. Kaynak geri alındı ve birim kapısı geçti.
