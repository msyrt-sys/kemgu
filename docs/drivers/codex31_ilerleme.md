# Dalga 31 ilerlemesi

## 1. Kullanıcı veritabanı

- `kullanici ekle <ad> <uid> <gid> <ev>`, `kullanici sil <ad>` ve
  `kullanici listele` açılış diskindeki veri bölümünün
  `/sistem/kullanicilar` dosyasını kullanır. Parola ayrı klavye isteminden
  alınır. Liste yalnız ad, uid, gid ve ev dizinini gösterir.
- İki x86 QEMU turu kısa parola, geçersiz kimlik, aynı uid, iki farklı tuz,
  silme ve yeniden açılışta kalıcılığı doğruladı. Python `hashlib` diskten
  okunan özetin tuz ve parola baytlarından hesaplandığını doğruladı.
- Saf sürücü kapısı iki derleyicide UTF-8 ev dizini, bozuk kayıt ve
  geçersiz kimlikleri sınadı. Tuz karma girdisinden çıkarılınca birim
  kapısı rc=1, QEMU kapısı rc=2 verdi. İki QEMU turu da bağımsız
  özet karşılaştırmasında kaldı. Kaynak geri alındı.
- Ortak yol çözümü değiştikten sonra `calistir_kem_os_arm` rc=0.
