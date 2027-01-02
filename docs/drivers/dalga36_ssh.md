# SSH anahtar değişimi

`make -f tests/drivers/Makefile.drivers ssh_kex_elf` x86 kullanıcı ELF'ini
`build/ssh-kex/ssh_kex.elf` yoluna yazar. Öz derleyici için
`SSH_KEX_DERLEYICI=build/codegen` seçin. ELF'i KEMGU veri bölümündeki
`bin` dizinine koyun.

`ssh_kex` programı IPv4 adresi, TCP portu ve güvenilen Ed25519 açık
anahtarının ham 32 baytını 64 onaltılık hane olarak alır. SSH-2
sürümünü, `curve25519-sha256` anahtar değişimini ve sunucu imzasını
doğrular. Anahtar argümanı isteğe bağlıdır. Boş bırakıldığında program
`$HOME/.ssh/known_hosts` kaydını kullanır ve yeni anahtar için SHA256 parmak
iziyle onay ister. Başarılı doğrulamada NEWKEYS ve şifreli hizmet
alışverişi tamamlanır.

`known_hosts` satırının ilk alanı virgülle ayrılmış ad listesi olabilir.
Bir ada aynı türde başka bir anahtar kayıtlıysa bağlantı reddedilir.
Başka türdeki satır çelişki sayılmaz. Ada yalnız başka türde anahtar
kayıtlıysa bağlantı yine reddedilir ve ileti bunu söyler. Yalnız ecdsa
anahtarı kayıtlıysa istemci anahtar değişiminde o türü öne alır.

Ad alanında joker (`*`, `?`), olumsuz desen (`!ad`), `[ad]:port` ve
`ssh-keygen -H` karması (`|1|tuz|özet`) OpenSSH'deki gibi okunur.
`@revoked` satırındaki anahtar onay sorulmadan reddedilir.
`@cert-authority` satırı konak anahtarı sayılmaz: uca yalnız o satır
uyuyorsa bağlantı reddedilir. Uca ait olabilecek ama okunamayan satır
varken uç yeni sayılmaz, bağlantı reddedilir. Sunucu anahtarı retlerinin
çıkış kodu 3'tür.

`make -f tests/drivers/Makefile.drivers calistir_dalga36_ssh` paket
sınırlarını ve iki QEMU konuğunu doğrular. Kâhin, seçilen geçici bir
`127.0.0.1` portundan yerel OpenSSH sunucusuna tek bağlantı devreder.
Kâhin iki bağlantı açar. Konuk ilk bağlantıdaki imzayı doğrular ve
ikincide yanlış sabitlenmiş anahtarı reddeder.
