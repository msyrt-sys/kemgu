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
- `calistir_chatgpt_kopru` dil kartı ve 192 testle geçti.

## 2. Giriş ve süreç kimliği

- Kullanıcı dosyası bulunan x86 oturumu giriş isteminde açılır.
  `giris` parolayı ayrı klavye isteminden okur. `cikis` ortamı, takma
  adları, konsol geçmişini ve panoyu sıfırlar. Süreçler uid ve gid
  taşıyan dosya bağlamını ebeveynlerinden alır.
- İki x86 QEMU turu oturum öncesi komut reddini, yanlış parola ile
  bilinmeyen hesabın eşit hata davranışını, çıkış sonrası kilidi ve
  alt sürece kimlik kalıtımını doğruladı. `calistir_u045_tavan`
  943 dosyada sıfır T045 verdi. Bölüm 1 QEMU kapısı yeniden geçti.
- Yarım saniyelik gecikme kaldırılınca iki tur sırasıyla 10,09 ve
  10,28 ms ölçtü. İki kâhin de 400 ms alt sınırını reddetti.
  Kaynak geri alındı.
