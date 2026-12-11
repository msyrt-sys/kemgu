# SSH istemcisi

`ssh kullanici@ana_makine[:port]` sunucu anahtarını doğrular ve parolayı
ekrana yazmadan okur. `-i özel_anahtar` ile şifrelenmemiş OpenSSH Ed25519
anahtarını kullanır. İlk bağlantıda SHA256 parmak izini sunucunun yöneticisinden
aldığınız değerle karşılaştırıp `evet` girin. Daha sonra anahtar değişirse
istemci bağlantıyı reddeder.

`ssh-anahtar uret [dosya]` bir OpenSSH Ed25519 anahtarı ve yanında bir
`.pub` dosyası oluşturur. Dosya verilmezse `$HOME/.ssh/id_ed25519` kullanılır.
Özel anahtar şifrelenmeden yazıldığı için, çok kullanıcılı KEMGU evinde üretmeden
önce dizini izin denetimli bir dosya sisteminde `kip 700 $HOME/.ssh` ile
koruyun. `.pub` satırını sunucudaki hesabın yetkili anahtarlarına ekleyin.

Hedefin ardından komut verilirse uzak oturum komutu çalıştırır ve çıkış
durumunu yerel kabuğa döndürür. Komut verilmezse istemci bir
`xterm-256color` PTY ister ve etkileşimli kabuk açar. Sunucu kabul ediyorsa
`-e AD=değer` ile bir ortam değeri gönderebilirsiniz. `--dogrula` yalnız
kimlik doğrulamasını sınar.

İstemci uzak uçtan 10 saniye haber almazsa canlılık isteği gönderir. Üç
istek yanıtsız kaldığında oturumu kapatıp nedeni gösterir. TCP erken
kapanırsa kopma, paket okuma süresi dolarsa zaman aşımı bildirilir.

Grafik konsolda etkileşimli SSH oturumu renkleri, UTF-8 karakterleri ve
alternatif ekranı VT ızgarasında işler. Ok tuşları ve Ctrl kısayolları
uzak terminale iletilir.
