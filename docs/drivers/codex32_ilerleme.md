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

## 2. TCP seçici onayı

- x86 TCP uçları SYN'de SACK izni sunuyor. Eş de izin verirse alıcı
  bellekte tuttuğu bir bitişik sıra dışı aralığı ilan ediyor. Gönderici
  en çok dört bloklu seçeneği okuyup hızlı yeniden iletimi geçerli ilk
  deliğe sınırlıyor. Birikimli onay gelene kadar veri halkada tutuluyor.
- Yerel Python eş 64 MiB aktarımın ilk 300 baytını bir defa attı.
  Kapanmış pcap, her iki derleyicide SACK'siz ve SACK'li birer yeniden
  iletim saydı. Yeniden yollanan yük 1.448 bayttan 300 bayta düştü.
  Dört akışın tamamı aynı SHA-256'yı verdi.
- `calistir_tcp_sack` ve `calistir_bm_x86_tcp_secenek` geçti. İkinci
  kapı telde SACK aralığının oluşmasını ve boşluk kapanınca silinmesini
  doğruladı. Birim kapısı bozuk seçeneği ve uçuş dışındaki aralığı
  sınadı. ChatGPT köprüsü 201 testle geçti.
- Hızlı yeniden iletimin SACK sınırı kaldırılınca birim kapısı C'de
  çıkış 5 verdi. Kaynak geri alındı ve iki derleyicide kapı geçti.

## 3. Reno ve bağlantı telemetrisi

- `ag tcp liste` ve `ag tcp <yuva>` portları, tıkanıklık penceresini,
  eşiği, uçuşu ve yeniden iletim sayısını gösteriyor. Yardım ve kullanıcı
  kılavuzu iki çağrıyı açıklıyor.
- Üç kopya ACK hızlı yeniden iletimi planlıyor. Pencere ve eşik,
  yeniden iletim gerçekten hazırlanırken değişiyor. Aynı gruptaki
  birikimli ACK planı iptal ederse yavaş başlangıç devam ediyor.
  Aynı kesitin sonraki zaman aşımlarında ilk eşik korunuyor.
- `calistir_bm_x86_tcp_secenek` iki derleyicide `cwnd` değerini
  14.600 → 16.060, eşiği 65.535 ve tekrar sayısını 0 ölçtü.
  Önceki davranışla iki konukta pencere ve eşik hatalı olarak 2.920
  bayta düşüyordu. Boş yuva hata verdi.
- Birim kapısı yavaş başlangıcı, 256 → 384 bayt toplamsal artışı,
  hızlı yeniden iletimi ve zaman aşımını doğruladı. Eşiği dördüncü
  kopya ACK'ye kaydıran sabotaj birim kapısını çıkış 5 ile durdurdu.
  Kaynak geri alındı. SACK pcap kapısı iki derleyicide yeniden geçti.
