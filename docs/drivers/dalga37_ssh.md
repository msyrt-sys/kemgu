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

Bu aşamada `ssh`, doğrulama sonucunu bildirip kapanır.
