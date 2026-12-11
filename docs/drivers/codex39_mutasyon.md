# Dalga 39 mutasyon envanteri

Kâhinler normal kaynakla geçti. Aşağıdaki geçici değişiklikler ilgili kâhinlerde çalışma sırasında yakalandı. Mutasyonlu kaynaklar geçici derleme dizinlerinde kaldı veya denetimden sonra geri yüklendi.

| Bölüm | Kapı | Geçici değişiklik | Gözlenen ayrım |
| --- | --- | --- | --- |
| 1 | `dalga39-gcm` | GCM etiket farkına göre ret kaldırıldı | İlk vektörün negatif denetimi, çıkış 1 |
| 2 | `dalga39-rsa` | RSA PKCS#1 v1.5 karşılaştırması yoksayıldı | İlk v1.5 negatif vektörü, çıkış 24 |
| 3 | `dalga39-sha384-p256` | ECDSA son koordinat eşitliği kaldırıldı | Yanlış özet, çıkış 40 |
| 4 | `dalga39-der-x509` | DER en kısa uzunluk kodlaması zorunluluğu kaldırıldı | `04810142` girdisi, çıkış 11 |
| 5 | `dalga39-zincir` | Ara sertifikada basicConstraints CA koşulu kaldırıldı | CA olmayan ara, çıkış 35 |
| 6 | `dalga39-pem` | PEM bitiş işareti önekle eşlendi | Bozuk bitiş işareti, çıkış 5 |
| 7 | `dalga39-tls-qemu` | Erken HKDF `derived` etiketi değiştirildi | İlk şifreli kayıt reddedildi, çıkış 4 |
| 8 | `dalga39-keyupdate-qemu` | Alım anahtarı KeyUpdate sonrasında yenilenmedi | HTTP kaydı reddedildi, çıkış 6 |
| 9 | `dalga39-tls-negatif-qemu` | Finished karşılaştırması başarılı sayıldı | Hatalı Finished için beklenen hata ve uyarı gelmedi |
| 10 | `dalga39-https-qemu` | x86 HTTPS yönlendirme sınırı dörde çekildi | Altı yerine beş istek |
| 11 | `dalga39-https-qemu` | ALPN çıktı satırı değiştirildi | Beklenen `ALPN http/1.1` satırı bulunamadı |
| 12 | `dalga39-https-qemu` | HTML etiket ayıklaması kapatıldı | İki pencerenin piksel gövdeleri ayrıştı |
| 13 | `dalga39-tls-negatif-qemu` | Kayıt sürümünün ikinci baytı yoksayıldı | Konuk uyarı göndermedi, sunucu zaman aşımıyla çıktı |
| 15 | `dalga39-https-olcum` | Uygulama gövdesinde 8192. ofsetin bir biti döndürüldü | x86 FAT özeti ve ARM bayt karşılaştırması başarısız, ARM çıkış 9 |
| 16 | `dalga39-arm-https-qemu` | ARM HTTPS yönlendirme sınırı dörde çekildi | İki derleyicide de altı yerine beş istek |
| 17 | `tools/codex/dalga27_kilavuz.py` | Aralık komutundan `--devam` çıkarıldı | Denetim, kâhinin girdileri arasında bulunmayan komutu bildirdi |
| 18 | `calistir_chatgpt_kopru` içindeki TLS duman kapısı | Şifreli kaydın iç türünün bir biti değiştirildi | İki derleyicide de ilk AES kayıt vektörü çıkış 6 |
| Ek 1 | `dalga39-psk-qemu` | Yeni biletin saklanması atlandı | İki mimari ve iki derleyicide `session_reused` dizisi `[False, False]` oldu |
| Ek 2 | `dalga39-tls-p256-qemu` | HelloRetryRequest sonrasında P-256 payına geçiş engellendi | OpenSSL iki derleyicide de uyarı 47 ile reddetti |
| Ek 3 | `dalga39-ocsp` | İptal durumu belirsiz olarak döndürüldü | İptal vektörü çıkış 3 |
| Ek 3 | `dalga39-ocsp-qemu` | Ayrıştırılan zımba oturum kaydından çıkarıldı | İki derleyicide tanılama satırı eksik |
| Ek 4 | `calistir_dalga37_p256` | ECDSA doğrulamasına verilen özetin bir biti çevrildi | x86_64 ve ARM64 üzerinde iki derleyicide de SSH değişim imzası reddedildi |

Kök Makefile dışında tanımlanan kapılar `make -f tests/drivers/Makefile.drivers <kapı>` ile çalışır. Bölüm 14 ayrı çalışmaya ayrıldı.
