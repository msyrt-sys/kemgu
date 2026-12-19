# Dalga 66 bulguları

- **C66-001** · Ön denemede tek uzun ömürlü bölgeyle 1 MiB aktarım
  sürerken geçici ayırmalar birikti. ARM'da PSK için bellek tükendi.
  Çıktı önceden ayrılıp her parçanın geçici bölgesi TLS kayıtlarındaki
  gibi geri alındı. Bölge yerleşimine bağımlı bu yol, çekirdek
  yerleşimi değiştiğinde tekrar denetlenmelidir. Her iki derleyiciyle
  iki gerçek konukta veri ve imleç denetimi geçti.
- **C66-002** · PSK yanıtının iki ayrı UDP paketinde gönderildiği
  ön denemede x86 ikinci paketi kaçırabildi. Yanıt ve doğrulama alanı
  tek 85 baytlık pakette birleştirildi. Akış yankısı teslim güvencesi
  vermiyor. Yeniden iletim yapılmıyor.
- **C66-003** · OTP'de geçersiz etiket, yarım aktarım veya belirsiz
  yazma sonucu iki uç ayrışabilir. Geri sarma ve PSK'ya geçiş yok.
  Yeni çift gerekir. Kesinti testi QEMU işleminin kapanmasını modelledi.
  FAT sektörlerinin fiziksel kalıcılığı, flash üzerinde güvenli silme
  ve geri alınmış görüntüler bu sınamanın dışındadır.
- **C66-004** · 13. bölümdeki gizli içeriği elde etme gösterimi ve
  testi eklenmedi. Eğitim belgesinde tasarımın sınırları ve kimliği
  doğrulanmış paylaşım gereği anlatıldı.
- **C66-005** · Üretim x86'nın etkin USB veri bölümündedir. ARM
  hazır B kopyasını veya PSK dosyasını okur. 64 KiB üzerindeki
  çıktı önceden aynı boyda ayrılmalıdır. Fiziksel G6, Spark ağı
  ve kullanıcının aygıtları üzerinde koşum yapılmadı.
- **C66-006** · Ek havuzdaki hibrit deney Linux konağı ve JDK 25 ile
  sınırlı. Sağlayıcının X25519MLKEM768 grubu kullanıldı. Depoda veya
  kurulu araçlarda resmî FIPS 203 vektörleri bulunamadı. İndirme yapılmadı.
  KEMGU içinde hibrit anahtar kuruluşu ve resmî vektör doğrulaması açık.
