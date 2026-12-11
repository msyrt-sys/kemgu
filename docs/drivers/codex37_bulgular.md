# Dalga 37 — Bulgular

## C37-001. Poly1305 son toplamasında işaretsiz sözcük genişletme

C derleyicisinin ürettiği IR, `sabitsüre<dtam32>` sözcüklerini `sabitsüre<dtam64>` türüne genişletirken işaret genişletmesi kullandı. Tam genişlikte değerde hatalı taşıma RFC 8439 etiketinin on altı baytından ikisini değiştirdi. Örneğin beklenen `1ae10b594f09e26a7e902ecbd0600691`, ölçülen `1ae10b594e09e26a7d902ecbd0600691` idi. Son toplamada iki terim 32 bit maskesiyle sıfır genişletiliyor. Küçük örnekte `a: Dizi<sabitsüre<dtam32>>` dizisinin ilk öğesi
`0x80000000` iken `b: sabitsüre<dtam64>=a[0] olarak sabitsüre<dtam64>`
dönüşümünden sonra `ifşa(b>>32)` iki derleyicide de sıfırdan farklıydı.
C ve öz, RFC vektörlerinde ve 1.000 tohumlu AEAD girdisinde aynı sonuçları verdi.

## C37-002. Öz derleyicide mpint uzunluğu kaydırma genişliği

`ssh_mpint_kodla` içinde `g: tam32` ve `k: [24,16,8,0]` için `dizi_ekle(sonuc,sabitsüre_olustur(((g>>k)&255) olarak dtam8))` ifadesi C ile tamamlandı ve özde `PANIK: kaydirma miktari gecersiz`, çıkış 134 üretti. Öz IR dalında `ashr i8` ve 8'e karşı kaydırma sınırı görüldü. X25519 mpint uzunluğu en çok 33 olduğundan ilk üç uzunluk baytı doğrudan sıfır yazılıyor. Düzeltilen biçimle iki derleyicide KDF kapısı ve Paramiko QEMU el sıkışması geçti. Küçültülmüş iki dosyalı örnek, ayrı modüldeki `genel işlev kaydir` içinde
`g=n-bas` değişkeniyle aynı döngüyü çalıştırdı. C çıkış kodu 0 verdi. Öz,
aynı tanıyla 134 döndürdü.

## C37-003. Öz derleyicide AES sayacı taşıması

Paramiko, öz derleyicinin ürettiği QEMU konuğunun ilk AES-CTR hizmet paketini `Mismatched MAC` ile reddetti. Kâhin ve konuk E anahtarının SHA-256 özeti ve konuktaki açık paket için bağımsız Python HMAC aynıydı. Sayaç artışında her bayttan 32 bite genişletilen değer `255` ile maskelenince şifreli paket kabul edildi. Yüksek biti bir olan sayaç baytı ve `ff` devri, iki derleyicide çalışan vektöre eklendi.

OpenSSH 9.6 kimlik doğrulamadan önce istemciden gelen yeni KEXINIT'e `UNIMPLEMENTED` verdi. İkinci anahtar alışverişi testi bu nedenle ön doğrulama evresinde yeniden anahtarlamayı destekleyen Paramiko ile koşuldu.

## C37-004. ARM SSH için üretim komut yüzeyi

ARM `kap_dosya_syscall` ve `afd_dagit` UDP FD işlemlerini ve çoklu beklemeyi sunuyor. x86 SSH'nin kullandığı TCP bağlantı, alım, gönderim ve soket seçenekleriyle eşleşen ARM EL0 çağrıları yok. ARM kabuğunun `calistir` yolu betik yürütüyor. QEMU aktarım kapısı ortak SSH kodunu doğrudan ARM TCP motoruna bağladığı için iki kâhinle aynı taşıma şifrelerini ve pin reddini kanıtlıyor. SSH komutu, terminal ve kullanıcıya ait kalıcı dosyalar için önce ARM süreç yükleyicisi ve TCP FD işlemleri gerekiyor. Test imajındaki tohumlar konaktan üretildi ve geçici dizinle silindi.

## C37-005. SFTP parça başına geçici bellek ve aktarım maliyeti

İlk 8 MiB yükleme her iki x86_64 derleyicisinde MAC hatası verdi. C konuğu
141. alım paketinde doğrusal yığının sonuna kadar 59.280 bayt kaldığını
bildirdi. Bu, sıradaki 64 KiB bölge bloğuna yetmiyordu. Kalıcı SFTP alım
tamponu yerinde güncellenip başarılı her READ/WRITE sonrasında geçici
bölge alanı geri alınınca 8 MiB yüklemenin SHA-256'sı dört koşumda eşleşti.
Yeniden anahtarlama görülen parçada bölge geri alınmaz. Parçalı 49.157
bayt sınaması bunu iki yönde ve iki derleyicide zorladı.

| QEMU konuğu | Derleyici | Süre (sn) | MiB/sn | Ağ (sn) | Şifre ve MAC (sn) | Açık tampon kopyası (sn) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| x86_64, TCG | C | 58,86 | 0,136 | 42,38 | 16,46 | 0,00 |
| x86_64, TCG | Öz | 108,42 | 0,074 | 54,45 | 45,18 | 0,83 |
| ARM64, KVM | C | 5,59 | 1,431 | 3,44 | 1,97 | 0,00 |
| ARM64, KVM | Öz | 8,50 | 0,941 | 3,26 | 4,19 | 0,13 |

Ölçüm SFTP oturum açılışından kapanışına kadar 10 ms çözünürlüklü
konuk saatiyle yapıldı. Ağ süresi soket G/Ç beklemesini içeriyor.
Şifre süresi şifreleme ve MAC işlemlerini kapsıyor. Sıfır görünen
kopya süresi saat çözünürlüğünün altında kaldı. x86_64'te ağ
beklemesi, ARM64 öz derleyicide şifre ve MAC en büyük ölçülen
bileşen. x86_64 kaynak dosyası FAT32'de, ARM64 test kaynağı bellekte
üretildi. QEMU hızlandırması ve dosya kaynağı farklı olduğu için
hızlar donanım kıyası olarak kullanılmamalı.

## C37-006. Öz derleyicide SFTP bölge sayacının 32 bit okunması

Tam x86 SSH derleme biriminde `sftp_bolge_isaretle` içindeki
`değişken sayac: *tam32=(bolge+8) olarak *tam32; adet=*sayac;`
ifadesi C ile `load volatile i32`, öz ile `load volatile %SshTerminal`
üretti. Öz çıktısında sonraki `store i32` bu SSA değerini kullandı ve
Clang reddetti. Yalnız iki yapıyı ve bu işlevi içeren kısa probe'da
iki derleyici de `i32` üretti. Tekrar için ilk 32 bit okuma biçimini
SSH ELF birimine geri koyup `tests/qemu/surec_elf.py` ile
`test/kullanici/ssh.kem` kaynağını iki derleyicide derleyin.
Çözüm süreç ABI'sinin var olan 64 bit `sis_alan` erişimiyle sayaç
sözcüğünü olduğu gibi kaydedip geri yazıyor.
