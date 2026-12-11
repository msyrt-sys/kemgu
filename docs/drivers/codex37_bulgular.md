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
