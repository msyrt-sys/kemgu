# Dalga 192 ilerleme

Taban entegre/paket117 (20d7ae3a3), görev 3a4848a9c. Yerel ARM64, tek QEMU, make -j1 veya -j2. Tam, geniş ve dayanıklılık takımı entegrasyona bırakıldı.

## 1. Elek

306 girdi ve 306 kaynak işlevi eşlendi. 203 doğru, 66 önemsiz, 37 yanlış. Satır numarası tarayıcıya ait. İşlev adıyla kaymış satırlar da denetlendi. Başlangıçta calistir_kem_os_arm geçti. 186 ve 189 farklarında ortak envanter ve üretilen haritalar da var.

23.39 · test_secili TABAN=entegre/paket117 beş kapı seçti. İlk üçü geçti (BELGE15 8 kaynak, 178 komut). Kayıt denetimi izlenmeyen iki yeni dosyayı görmedi. Git dizinine ekledikten sonra calistir_kapi_kayit ve calistir_kapi_secici geçti. Atlama yok.
