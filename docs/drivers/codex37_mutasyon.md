# Dalga 37 mutasyon envanteri

Her deneyde değiştirilen kaynak ayrı derlendi. Kırmızı sütunu derleme
hatası yerine çalışırken gözlenen doğrulama hatasını gösterir.
`build/dalga37/` altındaki kayıtlar iki derleyicinin koşumlarını içerir.

| Bölüm | Mutasyon | Kırmızı ölçüm |
| --- | --- | --- |
| 0 | Poly1305 taşıma katsayısı 5 yerine 4 | Bağımsız kâhinde üç RFC vektörü farklı |
| 1 | Bilinmeyen SSH ileti türünü kabul etme | İki birim ikilisi çıkış 16 |
| 2 | Paramiko Ed25519 sunucu imzasının bir bitini değiştirme | İki QEMU konuğu imzayı reddetti |
| 3 | ChaCha20 gövdesini sayaç 1 yerine 0 ile başlatma | İki şifre vektörü çıkış 1 |
| 4 | Çelişen `known_hosts` kaydını eşleşme sayma | İki birim ikilisi çıkış 2 |
| 5 | OpenSSH V1 ikinci kontrol sözcüğünü değiştirme | İki birim ikilisi çıkış 2 |
| 6 | Alım penceresine bir bayt fazla izin verme | İki kanal ikilisi çıkış 6 |
| 7 | `keepalive@openssh.com` adını değiştirme | İki kanal ikilisi çıkış 9 |
| 8 | VT girdisinin düşük bitini değiştirme | İki QMP renkli satır karşılaştırması farklı |
| 9 | Masaüstü boyut bildirimini kaldırma | İki OpenSSH kâhininde `SIGWINCH` eksik |
| 10 | SFTP'nin en kısa paket boyunu bir bayt düşürme | İki SFTP ikilisi çıkış 3 |
| 12 | Giden şifre durumunun kapanışta silinmesini kaldırma | İki QMP koşumunda AES-CTR'de 3, ChaCha20'de 2 tampon sıfırlanmadı |
| 13 | Uyuşmayan SSH sürümünde 5 yerine 1 döndürme | İki x86 konukta doğru tanı, yanlış çıkış kodu |
| 14 | Üretilen `.pub` dosyasındaki anahtarın bir bitini değiştirme | İki x86 konukta anahtar ekleme sonrasında OpenSSH reddi |
| 15 | Şifreli hizmet isteğinin adını değiştirme | İki ARM konukta Paramiko ve OpenSSH bağlantıyı kapattı |
| 16 | Her SFTP gönderim parçasının ilk bitini değiştirme | Dört mimari/derleyici birleşiminde 8 MiB aktarım bitti, SHA-256 uyuşmadı |
| 17 | Kılavuzda indirilen dosyayı `degisik.bin` yapma | Kılavuz denetçisi kâhin girdisinde örneği bulamadı |
| 18 | Ölçüm dizininde QEMU çalışma dizini bırakma | Disk denetimi 1 döndürdü, dizin kaldırılınca 0 |

11. bölüm ayrı yürütülüyor. 0–10. bölümün koşum ayrıntıları
[ilerleme kaydında](codex37_ilerleme.md) yer alıyor.

| Ek | Mutasyon | Kırmızı ölçüm |
| --- | --- | --- |
| 1 | Bellekteki anahtar varken dosyayı tekrar açma | İki x86 konukta bir yerine iki okuma |
| 4 | Kopma sonrasında yeniden bağlanma yolunu atlama | İki x86 konukta ikinci oturum açılmadı, çıkış 1 |
| 2 | direct-tcpip hedef portunu bir artırma | İki x86 konukta sunucu yanlış portu gördü ve kanalı reddetti |
| 3 | P-256 skaler seçim bitini tersleme | İki vektör koşumunda ilk açık nokta uyuşmadı |
| 3 | ECDSA değişim özeti bitini değiştirme | İki OpenSSH x86 konukta imza reddi |
| 3 ARM | P-256 şifreli hizmet isteği adını değiştirme | İki ARM konukta hizmet doğrulanamadı |
| 15 ARM PTY | PTY sütun sayısını bir artırma | İki OpenSSH ARM konukta terminal boyu uyuşmadı |
