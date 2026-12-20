# G6 ve Spark üzerinde KGH1 deneme planı

Bu belge fiziksel deneyi yürütecek ekip içindir. Yerel doğrulama QEMU
ile sınırlıdır. Gerçek kullanıcı verisi veya kalıcı anahtar kullanılmaz.

1. Sürümü, ağ aygıtlarını ve saat kaynağını kaydedin. Yalnız iki test
   ucunun bulunduğu kapalı bir ağ kullanın. G6 için 192.0.2.1 ve Spark
   için 192.0.2.2 ayırın. Ağ dışına yönlendirmeyi kapalı tutun.
2. İki bağımsız geçici imaj hazırlayın. Her birine ayrı test kimliği,
   eşin ham açık anahtarı ve 1048576 baytlık boş alıcı dosyası koyun.
   Göndericide aynı boydaki test dosyasının SHA-256 değerini kaydedin.
   Gizli tohumları günlüğe almayın.
3. İki uçta `gizli rastgele rapor` ile kaynak varlığını kontrol edin.
   Eksikse durun. `belgeler/Gizli_Hat.md` içindeki adımlarla güven
   kaydını kurun ve iki izi bağımsız karşılaştırın.
4. B dinlerken A'dan önce Merhaba, yeniden dinledikten sonra 1 MiB
   dosya gönderin. İki tarafta `gizli durum` ile sırasıyla 2 ve
   1025 çerçeve ve sıfır ret arayın. Alıcı imajındaki mesajı ve dosya
   karmasını konakta karşılaştırın. Rolleri değiştirip tekrarlayın.
5. Boş çıktı imajıyla yalnız güven kaydını yanlış bir test anahtarıyla
   değiştirin. Eski dosya değişmemeli, aktarım başarı bildirmemeli.
   Doğru kaydı geri kurun ve yeni aktarımı doğrulayın.
6. Yön, mimari, derleyici, süre, sıra, ret sayısı, dosya boyu ve
   karşılaştırma sonucunu kaydedin. Deneyden sonra geçici imajları
   kullanım dışı bırakın. Fiziksel silme garantisi varsaymayın.
